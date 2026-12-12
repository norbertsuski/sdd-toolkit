---
name: sdd-cli
description: >
  Run the specbound command-line tool that ships with this skill family: list the
  repo's context/ roots with their layout and apps, and print the CLI version (later
  versions also validate context/ folders and report change state). Read-only,
  offline, no telemetry. Use when the user asks to "run the specbound cli",
  "specbound cli", "sdd cli", "run the specbound command", "list context roots",
  "which context roots are there", "uruchom specbound cli", "pokaż katalogi context",
  or when another sdd-* skill needs the CLI. A helper any skill may call, not a step
  in the idea -> PRD -> roadmap -> plan -> implement chain.
---

# sdd-cli — the `specbound` command-line tool

`specbound` is a small command-line tool for the files the `sdd-*` skills read and write. It is one JavaScript file, `scripts/specbound.mjs` in this skill's folder, and needs only Node.js 22 or later. It works offline, sends nothing anywhere, and never writes a file.

The file is generated from `cli/src` in the Specbound repo. Never edit it by hand.

## Running it

From any skill, run the bundle by its path relative to this skill's folder:

```bash
node <path-to-this-skill>/scripts/specbound.mjs --version
```

## Commands

| Command | What it does | Exit codes |
|---|---|---|
| `specbound --version [--json]` | Prints the CLI version | 0 |
| `specbound --help` | Prints usage | 0 |

Exit codes for every command: `0` ok, `1` a check found problems, `2` the command did not run (usage or environment error). With `--json`, stdout holds exactly one JSON document, errors included.
