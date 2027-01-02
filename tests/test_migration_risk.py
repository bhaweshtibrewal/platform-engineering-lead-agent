import contextlib
import importlib.util
import io
import os
import pathlib
import shutil
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1] / "skills/platform-engineering-lead-agent"
spec = importlib.util.spec_from_file_location("migration_risk", ROOT / "scripts/migration_risk.py")
mr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mr)


def run(sql, *more):
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t, "m.sql")
        p.write_bytes(sql if isinstance(sql, bytes) else sql.encode())
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = mr.main([str(p), *more])
        return code, buf.getvalue()


BAD = {
    "alter table a add column x uuid default gen_random_uuid()": mr.STOP_ALL,
    "alter table a add x bigserial": mr.STOP_ALL,
    "alter table a add column x int generated always as (y * 2) stored": mr.STOP_ALL,
    "alter table a add column x text default my_own()": mr.STOP_ALL,
    "alter table a add column x text not null": mr.FAILS,
    "alter table a add column x text unique": mr.STOP_ALL,
    'ALTER TABLE "public"."a" ALTER COLUMN x TYPE bigint': mr.STOP_ALL,
    "alter table a alter column x set not null": mr.STOP_ALL,
    "alter table a add constraint c check (x > 0)": mr.STOP_ALL,
    "alter table a add constraint c foreign key (x) references b (id)": mr.STOP_WRITES,
    "alter table a add primary key (id)": mr.STOP_ALL,
    "alter table a drop column x": mr.GONE,
    "alter table a rename to b": mr.BREAKS,
    "alter table a rename x to y": mr.BREAKS,
    "create unique index i on a (x)": mr.STOP_WRITES,
    "begin; create index concurrently i on a (x); commit": mr.FAILS,
    "drop table a": mr.GONE,
    "truncate a": mr.GONE,
    "delete from a": mr.GONE,
    "update a set x = 1": mr.STOP_WRITES,
    "vacuum full a": mr.STOP_ALL,
    "alter table a add constraint c check (x > 0) not valid; alter table a validate constraint c": mr.STOP_ALL,
    "alter table a add column y int, drop column x": mr.GONE,
}
GOOD = [
    "alter table a add column x timestamptz default now()", "alter table a add column x text not null default 'random()'", "alter table a add column x int",
    "create index concurrently i on a (x)", "create table n (id int); create index i on n (id); alter table n add column y serial",
    "alter table a add constraint c check (x > 0) not valid", "alter table a validate constraint c", "alter table a add constraint c unique using index i",
    "update a set x = 1 where id < 10", "-- drop table a;\nselect 1", "/* drop /* table */ a; */ select 1", "insert into a values ('drop table a; it''s')",
    "create function f() returns int language sql as $x$ delete from a; $x$",
]


def test_each_bad_statement_is_found():
    for sql, want in BAD.items():
        code, out = run(sql + ";")
        assert code == 1 and want in out, (sql, out)


def test_harmless_statements_are_left_alone():
    for sql in GOOD:
        code, out = run(sql + ";")
        assert code == 0 and "0 findings" in out, (sql, out)


def test_what_it_does_not_know_is_said():
    code, out = run("do $$ begin drop table a; end $$;")
    assert code == 1 and "NOT JUDGED line 1" in out


def test_nothing_checked_is_never_ok():
    for sql in ("", "-- only a comment\n", "create table `a` (id int auto_increment)", "select 'open", "create function f() as $$ select 1"):
        code, out = run(sql)
        assert code == 2 and "NOTHING CHECKED" in out, (sql, out)
    assert mr.main(["/no/such.sql"]) == 2


def test_lines_and_utf16():
    out = run("select 1;\n\n-- x\ndrop table\n  a;".encode("utf-16"))[1]
    assert "line 4: CANNOT BE UNDONE" in out


def test_sheet_has_no_way_back_for_lost_rows():
    assert "NONE for the lost rows" in run("drop table a;", "--sheet")[1]


def test_worked_example_shows_what_the_script_prints():
    buf = io.StringIO()
    old = os.getcwd()
    os.chdir(ROOT)
    try:
        with contextlib.redirect_stdout(buf):
            assert mr.main(["scripts/sample/031_orders.sql"]) == 1
            assert mr.main(["scripts/sample/031_orders_safe.sql"]) == 0
    finally:
        os.chdir(old)
    text = (ROOT / "references/worked-example.md").read_text()
    assert buf.getvalue().split("scripts/sample/031_orders_safe.sql")[0].strip() in text


def test_a_real_postgres_agrees_on_what_is_written_again():
    """An empty Postgres made for this test and removed after it. A table that is written again gets a new file number."""
    found = [shutil.which("initdb"), *map(str, sorted(pathlib.Path("/usr/lib/postgresql").glob("*/bin/initdb"), reverse=True))]
    initdb = next((f for f in found if f), None)
    if not initdb or (hasattr(os, "geteuid") and os.geteuid() == 0):
        print("NOT RUN: the check against a real Postgres (no initdb here)")
        return
    b = pathlib.Path(initdb).resolve().parent
    env = {k: v for k, v in os.environ.items() if not k.startswith("PG")}
    with tempfile.TemporaryDirectory(dir=None if len(tempfile.gettempdir()) < 60 else "/tmp") as t:  # a socket path has to be short
        quiet = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "env": env}
        p = subprocess.run([str(b / "initdb"), "-D", f"{t}/d", "-U", "t", "-A", "trust", "-E", "UTF8", "--locale=C"], capture_output=True, text=True, env=env)
        if "shared memory segment: Operation not permitted" in p.stderr:
            print("NOT RUN: the check against a real Postgres (a sandbox refuses it shared memory)")
            return
        assert p.returncode == 0, p.stderr[-600:]
        subprocess.run([str(b / "pg_ctl"), "-D", f"{t}/d", "-w", "-l", f"{t}/log", "-o", f"-k {t} -c listen_addresses=''", "start"], check=True, **quiet)
        try:
            def sql(q):
                p = subprocess.run([str(b / "psql"), "-X", "-q", "-A", "-t", "-v", "ON_ERROR_STOP=1", "-h", t, "-U", "t", "-d", "postgres", "-c", q],
                                   capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL)
                return p.returncode, p.stdout.strip()
            for change, again in (("add column n uuid default gen_random_uuid()", True), ("add column n timestamptz default now()", False), ("add column n bigserial", True),
                                  ("add column n text not null default 'EUR'", False), ("alter column x type bigint", True), ("add column n int generated always as (x * 2) stored", True)):
                sql("drop table if exists a; create table a (id int, x int); insert into a select g, g from generate_series(1, 50) g")
                before = sql("select pg_relation_filenode('a')")[1]
                assert sql(f"alter table a {change}")[0] == 0, change
                assert (sql("select pg_relation_filenode('a')")[1] != before) is again, change
                assert ("written again" in run(f"alter table a {change};")[1]) is again, change
            assert sql("alter table a add column z text not null")[0] != 0
        finally:
            subprocess.run([str(b / "pg_ctl"), "-D", f"{t}/d", "-m", "immediate", "stop"], **quiet)


def test_every_table_in_a_list_is_named():
    for sql in ("drop table if exists a, public.b cascade", "truncate only a, public.b restart identity", "drop schema a, public.b"):
        code, out = run(sql + ";")
        assert code == 1 and out.count("    a and its rows") + out.count("every row of a is") == 1 and out.count("public.b and its rows") + out.count("every row of public.b is") == 1, (sql, out)


def test_a_where_inside_brackets_does_not_limit_the_rows():
    for sql, want in (("update a set x = (select sum(y) from b where b.id = a.id)", mr.STOP_WRITES), ("delete from a using (select id from b where x = 1) q", mr.GONE),
                      ("update a set x = 1 where true", mr.STOP_WRITES), ("delete from a where 1 = 1", mr.GONE)):
        code, out = run(sql + ";")
        assert code == 1 and want in out, (sql, out)
    for sql in ("update a set x = (select sum(y) from b) where a.id in (select id from c)", "delete from a where true and id < 5", "update a set x = ')' where id = 1", 'update a set "(" = 1 where id = 1'):
        code, out = run(sql + ";")
        assert code == 0 and "0 findings" in out, (sql, out)


def test_a_check_on_a_new_column_reads_every_row():
    for sql in ("alter table a add column x int check (x > 0)", "alter table a add column x int not null default 0 constraint c check (x >= 0)"):
        code, out = run(sql + ";")
        assert code == 1 and "1 findings" in out and "reads every row" in out and "written again" not in out, (sql, out)


def test_a_plain_default_is_not_called_a_function():
    for sql in ("alter table a add column x numeric(10,2) default 0::numeric(10,2)", "alter table a add column x varchar(9) not null default 'b'::character varying(9)",
                "alter table a add column check_in date default null"):
        code, out = run(sql + ";")
        assert code == 0 and "0 findings" in out, (sql, out)
    for sql in ("alter table a add column x int default my_own(1)::numeric(10,2)", "alter table a add column x text default my_own() not null"):
        assert "does not know" in run(sql + ";")[1], sql


def test_a_column_called_type():
    for sql in ("alter table a alter column type set default 'x'", "alter table a alter type drop not null"):
        code, out = run(sql + ";")
        assert code == 0 and "0 findings" in out, (sql, out)
    assert "reads every row" in run("alter table a alter column type set not null;")[1]
    for sql in ("alter column type type text", "alter x set data type text", 'alter column "My Col" type text'):
        assert "usually written again" in run(f"alter table a {sql};")[1], sql


def test_a_comment_that_is_never_closed_stops_the_check():
    for sql in ("select 1;\n/* look\ndrop table a;", "/* a /* b */ drop table a;"):
        code, out = run(sql)
        assert code == 2 and "comment" in out and "never closed" in out, (sql, out)


def test_words_in_a_comment_do_not_change_the_answer():
    code, out = run("-- fills `total`, was AUTO_INCREMENT, ENGINE=InnoDB before; don't use CONCURRENTLY\nalter table a add column x int;", "--sheet")
    assert code == 0 and "1 statements read" in out and "ON_ERROR_STOP=1 -1 -c" in out, out
    assert run("create table a (id int) engine = InnoDB;")[0] == 2


def test_the_sheet_names_a_table_without_a_finding():
    code, out = run("alter table orders add column x int; create index concurrently i on items (x); update stock set x = 1 where id = 1;", "--sheet")
    assert code == 0 and "no table that exists" not in out, out
    assert all(f"pg_total_relation_size('{t}')" in out for t in ("orders", "items", "stock")), out
    assert "no table that exists" in run("create table n (id int); alter table n add x int;", "--sheet")[1]


def test_the_command_on_the_sheet_takes_a_path_with_a_space():
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t, "add x; $(y).sql")
        p.write_text("alter table a add column x int;")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mr.main([str(p), "--sheet"])
    assert f"-f '{p}'" in buf.getvalue(), buf.getvalue()


def test_no_form_of_concurrently_runs_in_a_transaction():
    for sql in ("drop index concurrently i", "reindex index concurrently i", "reindex table concurrently a"):
        assert mr.FAILS in run(f"begin; {sql}; commit;")[1], sql
        code, out = run(sql + ";")
        assert code == 0 and "0 findings" in out, (sql, out)


def test_a_table_made_only_if_not_exists_may_be_there_already():
    made = "set lock_timeout = '3s'; create table if not exists public.t (id int);\n"
    for sql, want in (("alter table t add column x text not null", mr.FAILS), ("alter table only public.t add x bigserial", mr.STOP_ALL), ('alter table "t" drop column id', mr.GONE),
                      ("delete from t", mr.GONE), ("update t set id = 1", mr.STOP_WRITES)):
        code, out = run(made + sql)
        assert code == 1 and f"line 2: {want}" in out and "Line 1 creates" in out and "may be there already" in out, out
    for sql in ("alter table t add column x int", "alter table t enable row level security", "update t set id = 1 where id = 2"):
        code, out = run(made + sql)
        assert code == 0 and "0 findings" in out, out


def test_a_table_of_an_earlier_file_may_be_there_too():
    with tempfile.TemporaryDirectory() as t:
        for n, sql in (("1.sql", "create table if not exists t (id int);"), ("2.sql", "create index i on t (id);\nalter table t drop column a;")):
            pathlib.Path(t, n).write_text(sql)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = mr.main([str(pathlib.Path(t, n)) for n in ("1.sql", "2.sql")])
    out = buf.getvalue()
    assert code == 1 and "1 findings" in out and "1.sql line 1 creates t only IF NOT EXISTS" in out and "Not counted: if t is there" in out, out


def test_indexes_of_such_a_table_are_said_once_and_not_counted():
    code, out = run("create table if not exists t (id int); create index i on t (id); create index if not exists j on t (id);", "--sheet")
    assert code == 0 and "0 findings" in out and out.count("Not counted: if t is there already") == 1 and "building 2 indexes" in out, out
    assert "to_regclass('t')" in out and "'t'::regclass" not in out, out  # a table that is not there must not stop the sheet
    code, out = run("create table if not exists t (id int); begin; create index concurrently i on t (id); commit")
    assert code == 1 and "may be there already" not in out and "Not counted" not in out, out


def test_a_table_that_was_surely_not_there_is_new():
    later = "create table if not exists t (id int);\nalter table t add column x bigserial"
    assert run("create table t (a int);\n" + later)[0] == 0
    assert "STOPS READS" not in run("drop table if exists public.t;\n" + later)[1]
    assert "STOPS READS" not in run("alter table t rename to t_old;\n" + later)[1]
    for other in ("drop table if exists u;\n", "drop schema t;\n"):
        assert "STOPS READS" in run(other + later)[1]
    assert "Not counted" not in run("create table if not exists t (a int); drop table t; create table t (a int); create index i on t (a)")[1]
