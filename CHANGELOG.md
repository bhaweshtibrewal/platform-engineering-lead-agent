# Changelog

All notable changes to Platform Engineering Lead are listed here. Versions follow semantic versioning.

## v0.5.4

Fixes to `migration_risk.py`. Run it again on migrations that use `CREATE TABLE IF NOT EXISTS`.

- Fixed: a table made with `IF NOT EXISTS` counted as new and empty, so a risky `ALTER TABLE`, `UPDATE` or `DELETE` on it was not reported. Such a table may be there already with rows. The finding is shown now and names the line that creates the table.
- An index on such a table is the usual first migration. It is said in one line per file and does not change the exit code.
- A table that the same run drops or renames before still counts as new.

## v0.5.3

- An UPDATE or DELETE whose only WHERE sits inside a subquery now counts as touching every row. So does `WHERE true`. Before, both passed without a finding.
- `DROP TABLE a, b` and `TRUNCATE a, b` now name every table. Before, only the first one was named.
- A comment that is never closed now stops the check. Before, everything after it was skipped without a word.
- A CHECK on a new column is now a finding, because PostgreSQL reads every row for it. Checked on a real PostgreSQL.
- DROP INDEX CONCURRENTLY and REINDEX CONCURRENTLY inside a transaction are now marked WILL FAIL.
- A column called `type` and a default with a cast such as `0::numeric(10,2)` no longer give a false finding.
- Words in a comment no longer change the answer: a backtick made the script refuse the file as MySQL. The word CONCURRENTLY took the single transaction out of the command on the apply sheet.
- The apply sheet now lists the tables of changes without a finding. Before, it said that no existing table was touched.
- The command on the apply sheet now works for a path with a space.

## v0.5.2

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.5.1

- The page has a new title: "Platform Engineering Lead: see what a backend change breaks before you run it". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.5.0

- New: `scripts/migration_risk.py` reads a PostgreSQL migration and names each statement that stops reads or writes, loses rows, fails
  on a filled table or breaks running code, with the way round it. `--sheet` prints the apply sheet.
- New: a test checks its rules about rewritten tables against a real Postgres.
- New: the worked example takes one risky migration apart and shows the safe version.
- Changed: a founder with a coding agent is the default. Lanes and briefs are for more than one builder.
- `SKILL.md` is shorter and gives a first result before it asks anything.

## v0.4.0

- The worked example is corrected: what it says now follows from its own numbers and sources.
- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.3.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.1

- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `platform-engineering-lead-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
- Upgraded after the crew review: new workflow steps, references, a worked example and named hand-offs.
