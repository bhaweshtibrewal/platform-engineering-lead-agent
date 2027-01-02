<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Platform Engineering Lead Agent: Find the line in a database migration that would stop your app, before you run it. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Platform Engineering Lead: see what a backend change breaks before you run it

AI agent skill for any AI assistant or agent.

<h3>Find the line in a database migration that would stop your app, before you run it.</h3>

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.5.4" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/platform-engineering-lead-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="A captured run of migration_risk.py on an invented migration: the first three of five findings, each with what it stops and what to do instead." width="100%"></picture></p>

</div>

**Platform Engineering Lead Agent** is a free, open-source AI agent skill. It reads a PostgreSQL migration and names each line that would stop your app, lose rows or break running code, with the way round it. It also splits API, database and job work into task briefs, reviews diffs against a strict checklist and gates schema changes behind a proof and a rollback. It works in any AI assistant or agent that loads the open Agent Skills format, local agents included (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

**All tests are green. Will this migration stop your app?** Your test database has twelve rows. Your live one does not:

```text
$ python3 scripts/migration_risk.py scripts/sample/031_orders.sql
  line 2: STOPS READS AND WRITES
    every row of orders is written again, because public_id gets its own value per row.
    Instead: Add the column without a default, set the default for new rows, fill the old rows in batches.
  line 8: BREAKS RUNNING CODE
    code that is running now still asks for the old name in customers.
```

Shortened. With `--sheet` it prints the apply sheet: what to look at first, the command with a timeout, what to check after and the way
back. It reads files only and never connects to a database. PostgreSQL only. It does not see table sizes or what is inside functions.
Run it inside `skills/platform-engineering-lead-agent/`.

## What it does

<h3>The same goal, the safe way</h3>

<img align="right" src="assets/row-1.svg" alt="The same goal, the safe way: a captured run" width="470">

The worked example splits the risky file in three. This is the check on the first one.

<br clear="all">

<h3>What is true today, with the line</h3>

<img align="right" src="assets/row-2.svg" alt="What is true today, with the line: quoted from the worked example" width="470">

The plan starts from facts in the code and names what it does not know yet.

<br clear="all">

<h3>A change you can undo</h3>

<img align="right" src="assets/row-3.svg" alt="A change you can undo: quoted from the worked example" width="470">

The merge note gives the risk and the rollback and the order of production steps.

<br clear="all">

**What it won't do:** screens (use the [Frontend Lead Agent](https://github.com/bhaweshtibrewal/frontend-lead-agent)) or MCP and client integrations (use the [Integrations Lead Agent](https://github.com/bhaweshtibrewal/integrations-lead-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

The Platform Engineering Lead agent looks after what people do not see: the database, the API and the jobs.

1. **Migration check.** A script names what stops reads or writes, what is lost for good and what breaks running code.
2. **Apply sheet.** Look first, back up, run with a timeout, check after, way back.
3. **The same goal in safe steps.** Add now, fill in batches, tighten later.
4. **Diff review.** Access, data, failure, jobs and secrets, by file and line.
5. **A feature in five steps.** Schema, route, job, test and switch, with what is true today.
6. **API changes that break nobody.** The new field beside the old one and a date for the old one.
7. **Speed work with numbers.** One metric, before and after, made the same way.
8. **Database moves and monthly upgrades.** With gates and a way back.

It prepares each production step and never runs it.

</details>

<details>
<summary><b>Repeat the runs on this page</b></summary>

Every terminal on this page is a captured run of the files in this repo. Nothing in it was edited, long lines are only
wrapped. To repeat them:

```bash
git clone https://github.com/bhaweshtibrewal/platform-engineering-lead-agent
cd platform-engineering-lead-agent/skills/platform-engineering-lead-agent
python3 scripts/migration_risk.py scripts/sample/031_orders.sql | head -10
python3 scripts/migration_risk.py scripts/sample/031_orders_safe.sql
```

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/platform-engineering-lead-agent
```

It works in any AI assistant or agent that loads the open Agent Skills format. The routes are under [Use it with](#use-it-with). Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any AI assistant or agent that speaks MCP with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
npx -y bhaweshtibrewal-crew --only platform-engineering-lead-agent
# the whole crew
npx -y bhaweshtibrewal-crew
```

Add the line as an MCP server in your assistant's settings. Setup lines for each kind of client are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run, how it works and the rules it follows</b></summary>

## First run

You get a first result from what you paste, before any question. Then the skill reads `.crew/profile.md` (shared by
every crew member) and `.crew/platform-engineering-lead-agent.md` if they exist, asks at most 3 short questions with
defaults and offers to save the answers. They are how large the biggest tables are, when the fewest people use the app
and who runs production steps. Skip any question, or say "reconfigure" later. No secrets are stored, only environment
variable names.

## How it works

1. The skill is one folder: `skills/platform-engineering-lead-agent/SKILL.md` plus 6 reference files that load only when a step needs them.
2. The agent loads it when a request matches the skill's description, or when it is asked for by name.
3. It follows the written workflow step by step and asks only for what is missing.
4. The skill is Markdown and one small Python script (standard library, no network): no binary, no background process and no account.

## Rules it follows

From `SKILL.md`, word for word:

- Every claim about the code has a file and a line.
- A migration without a way back that somebody ran once is not ready, whatever the deadline.
- Dropped or overwritten rows have no way back except a backup that was restored once.
- The id of the customer comes from the session, never from the request.
- When a permission lookup fails, the answer is no.
- A job may run twice. It must charge, send or create once.
- Never apply a migration, read live data, change a setting or push. Give the exact command to the owner.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- "Break this feature into tasks for backend, database and jobs."
- "Review this diff before we merge it."
- "Is this migration ready for someone to apply?"
- "Plan a database move to a new region or provider."
- "Run the weekly review of what merged on the platform."
- "The dashboard is slow. Plan the work to cut round trips."

## Example prompts

```text
Plan "members can export their workspace data as a zip". Split it into briefs for backend, database and jobs.
Review the attached diff for the new billing route. Use your checklist and give findings as file:line, severity, issue, fix.
We need to rename a field in our public orders API. Plan it so no client breaks.
The reports page is slow. Plan the work with a metric, a before number and a budget.
```

</details>

<details>
<summary><b>Use it with any AI assistant or agent</b></summary>

## Use it with

Platform Engineering Lead Agent is one folder in the open Agent Skills format (`skills/platform-engineering-lead-agent/SKILL.md`), so any AI assistant or agent that loads that format can use it as a skill. This repo's CI checks the format with the Agent Skills validator.

| Where you work | How to add it |
| --- | --- |
| A coding agent that loads skills | Copy `skills/platform-engineering-lead-agent/` into `.agents/skills/` in the project or `~/.agents/skills/` for every project, or into the skills folder your agent's docs name |
| An assistant with a plugin marketplace | `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install platform-engineering-lead-agent@bhaweshtibrewal` |
| A chat assistant that takes skill uploads | Upload the folder, a `.zip` of it (ready on the [latest release](https://github.com/bhaweshtibrewal/platform-engineering-lead-agent/releases/latest)) or `SKILL.md` as a skill, with code execution on where it asks |
| A chat assistant without skills | Add `SKILL.md` to a project and ask it to follow the file |
| Any assistant that speaks MCP | Add `npx -y bhaweshtibrewal-crew --only platform-engineering-lead-agent` as an MCP server |
| A local agent on a local model | Copy the folder into the agent's skills folder, the same way as a coding agent |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions |

One copy into the shared `.agents/skills/` folder serves every agent that reads it:

```bash
git clone https://github.com/bhaweshtibrewal/platform-engineering-lead-agent
mkdir -p ~/.agents/skills && cp -R platform-engineering-lead-agent/skills/platform-engineering-lead-agent ~/.agents/skills/
```

Helper scripts run only where the agent can run code. Some hosted assistants give them no internet access.

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### What is Platform Engineering Lead Agent?

Platform Engineering Lead Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It reads a PostgreSQL migration and names each line that would stop your app, lose rows or break running code, with the way round it. It also splits API, database and job work into task briefs, reviews diffs against a strict checklist and gates schema changes behind a proof and a rollback.

### Does Platform Engineering Lead Agent work with my AI assistant?

Yes. Platform Engineering Lead Agent is a skill in the open Agent Skills format, so any AI assistant or agent that loads `SKILL.md` folders can use it: coding agents, chat assistants that take skill uploads and local agents. One that does not load skills can follow `AGENTS.md`. Every route is under [Use it with](#use-it-with).

### Can Platform Engineering Lead Agent run with a local model?

Yes, through any local agent that loads skills. Copy the folder into `~/.agents/skills/` (or the folder that agent's docs name), then start the agent on a local model.

### How is Platform Engineering Lead Agent installed?

Run `npx skills add bhaweshtibrewal/platform-engineering-lead-agent`. The other routes are under [Install](#install): a plugin marketplace, a manual copy or `AGENTS.md`.

### Is Platform Engineering Lead Agent free?

Yes. It is licensed under Apache-2.0, so it can be used, changed and shared, in commercial work too.

</details>

<details>
<summary><b>Every install route</b></summary>

## Install

### 1. From the crew marketplace (all agents)

```text
/plugin marketplace add bhaweshtibrewal/ai-agents
/plugin install platform-engineering-lead-agent@bhaweshtibrewal
```

### 2. From this repo alone

```text
/plugin marketplace add bhaweshtibrewal/platform-engineering-lead-agent
/plugin install platform-engineering-lead-agent@platform-engineering-lead-agent
```

### 3. `npx skills add`

```bash
npx skills add bhaweshtibrewal/platform-engineering-lead-agent
```

### 4. Manual copy

```bash
git clone https://github.com/bhaweshtibrewal/platform-engineering-lead-agent
cp -R platform-engineering-lead-agent/skills/platform-engineering-lead-agent ~/.agents/skills/
```

For one project only, copy into `<project>/.agents/skills/` instead. An agent that reads skills from another folder names it in its docs.

### 5. Any other AI assistant or agent

Copy `skills/platform-engineering-lead-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The routes are
under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/platform-engineering-lead-agent/SKILL.md          the workflow (Agent Skills format)
skills/platform-engineering-lead-agent/references/diff-review-checklist.md   reference
skills/platform-engineering-lead-agent/scripts/   the script the skill runs, with sample data beside it
skills/platform-engineering-lead-agent/references/migration-gate.md   reference
skills/platform-engineering-lead-agent/references/task-brief-template.md   reference
skills/platform-engineering-lead-agent/references/ports-and-renames.md   reference
AGENTS.md                         the same workflow for other agents
tests/                            plain-assert tests (python3 tests/run_all.py)
tools/check_repo.py               lint: leaks, ids, contact details, house style
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
.github/workflows/check.yml       CI: lint, skill format check, gitleaks
CHANGELOG.md                      release notes
assets/                           header, demo and social preview images
llms.txt                          a short map of this repo for coding agents
CITATION.cff                      how to cite this repo
.github/repo-meta.json            GitHub description and topics
```

## Checking the repo

```bash
export CHECK_BANNED_WORDS=path/to/banned-words.txt   # your own private list, one word per line, never committed
python3 tools/check_repo.py --generic   # --generic: the video-study checks (post ids, view counts, captions) are off
python3 tests/run_all.py   # the tests: standard library only, no network
gitleaks detect --source .
pip install skills-ref && agentskills validate skills/platform-engineering-lead-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

## Make this agent better

Did it get something wrong? You can help from your browser. No terminal and no setup.

- **Tell us what went wrong:** [open the form](https://github.com/bhaweshtibrewal/platform-engineering-lead-agent/issues/new?template=agent-got-it-wrong.yml&agent=Platform%20Engineering%20Lead%20Agent). It asks three things: what you asked, what came back and what you expected.
- **Fix the words yourself:** [open this agent's text](https://github.com/bhaweshtibrewal/platform-engineering-lead-agent/edit/main/skills/platform-engineering-lead-agent/SKILL.md), change it and press the green button. GitHub makes
  your own copy and the pull request.
- **Suggest an agent we do not have:** [open the form](https://github.com/bhaweshtibrewal/ai-agents/issues/new?template=request-an-agent.yml).

Every report gets an answer or a fix within 15 days. [How it works, in one page](https://github.com/bhaweshtibrewal/ai-agents/blob/main/CONTRIBUTING.md).

## About the maker

Built by **Bhawesh Tibrewal**, an AI entrepreneur helping the world adapt to AI. His ventures:

- **[Xtarvrse](https://xtarvrse.com)**: starts and runs AI companies, one for each problem people face with AI.
- **[Quayutec](https://quayutec.com)**: one room where AI agents, tools and people work together.
- **[Xtarwall](https://xtarwall.com)**: agentic security for everything you ship.

Want help getting more from this skill, or a version tuned to your team? Connect with Bhawesh on
[LinkedIn](https://www.linkedin.com/in/bhaweshtibrewal), [GitHub](https://github.com/bhaweshtibrewal) or
[bhaweshtibrewal.com](https://bhaweshtibrewal.com).

## Licence

Apache License 2.0. See `LICENSE` and `NOTICE`. To cite this repo, use `CITATION.cff`.

Platform Engineering Lead Agent, Copyright 2026 Bhawesh Tibrewal.

> **See every agent in Bhawesh Tibrewal's AI Crew:** [the crew hub](https://github.com/bhaweshtibrewal/ai-agents) · [the website with every agent](https://bhaweshtibrewal.com/ai-agents/)
