# grok-bot-workbench

A multi-bot workbench pattern for **Grok Bot**, plus an exporter that turns a
private workbench into a shareable, redacted template.

Grok Bot gives you agents, skills and workflows. The interesting part starts once
you run more than two of them: who receives a new task, who is allowed to
delegate, and where the standing rules live. This repo is the answer I converged
on after a few months of daily use, published as a template you can copy.

## The pattern

**One front door, many specialists.**

- A single *front-door* agent receives every new task. The user talks to it, not
  to the specialists.
- Specialists exist per lane — content, research, media production, GPU work,
  machine ops. They are reachable only by dispatch, never as parallel entrances.
- Standing rules (quota policy, dispatch order, machine map, read-only scraping
  rules) live in a **skill** that every agent loads, so a rule is written once
  and applies everywhere.
- Multi-step jobs become **workflows**: a `SKILL.md` with front matter
  (`name`, `description`) that the agent can find and follow again next week.

The roster is the deliverable. In this workbench it grew to 28 agents and 57
installed skills, most of them narrow (`video pipeline`, `news monitor`,
`gpu node`, `file wrangler`) and a couple of them broad coordinators. The
redacted roster lives in [`examples/workbench/AGENTS.md`](examples/workbench/AGENTS.md).

## The exporter

`export_workbench.py` reads a Grok Bot data directory (a live one or a backup)
and writes a template containing only what is portable:

```
agents/<uuid>/profile.json   ->  workbench.json  (stable ids, redacted text)
managed-skills/*/SKILL.md    ->  counted; names opt-in with --include-skills
workflows/*/SKILL.md         ->  workbench.json + skills/*.md
conversations/, configs/     ->  never exported
```

```bash
python3 export_workbench.py ~/grokbot-backup --out ./out

# keep the user-authored workflow bodies too
python3 export_workbench.py ~/grokbot-backup --out ./out --include-skill-bodies

# redact words that are not detectable by pattern (hostnames, personal names)
python3 export_workbench.py ~/grokbot-backup --out ./out \
  --redact-term my-laptop --redact-term my-name

# CI guard: non-zero exit if the output still contains e-mails, UUIDs, home paths
python3 export_workbench.py --check --out ./out
```

What gets redacted by default: e-mails, `@handles`, UUIDs (replaced by stable
short ids), absolute `/Users/...` paths, token-shaped strings, and any config
file at all. `--check` re-scans the output and fails closed.

Redaction is best effort, not a guarantee. Read `git diff` before pushing — that
is the real control.

Installed skills are counted but not copied by default: on a normal install most
of them ship with the product, not with the user.

## Tests

```bash
python3 -m unittest discover -s tests
```

## Status

Personal tooling, published because it was useful to me and might be useful to
someone wiring up their own fleet. Issues and patches welcome.

## License

MIT — see [LICENSE](LICENSE).
