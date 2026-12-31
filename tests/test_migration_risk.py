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
