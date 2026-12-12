# Context — Spec-Driven Development artifacts

Artifacts produced by the `/sdd-*` skills live here, in a flat layout:

    context/
    ├── foundation/         # cross-change living docs
    │   └── <project-slug>/ # shape-notes.md, prd.md, roadmap.md per project/feature
    ├── changes/            # in-flight changes (<change-id>/: change.md, plan.md, …)
    └── archive/            # completed changes, moved here on archive

A repo may contain several `context/` roots — one at the repo root and/or one
under any team directory (`/sdd-init frontend/posting` creates
`frontend/posting/context/`). Each root is self-contained and flat, and is
marked by its own `.sdd.yml` (`layout: flat`). The `/sdd-*` entry skills
discover every root in the repo and ask which one to use before writing
anything, so teams can keep their artifacts next to their own code instead of
sharing one root. Legacy workspace-partitioned roots created by older versions
of this skill (a per-workspace subfolder under `context/`, no `layout:` key)
remain readable — the entry skills still resolve the workspace subfolder and
operate on them as before.

## The three kinds

- **foundation/** — cross-change living documents (product requirements, roadmap,
  tech-stack, glossary, lessons). Edit-in-place; when a doc is fully superseded, move it to
  `foundation/archive/YYYY-MM-DD-<doc>.md`. Shape/PRD/roadmap outputs are grouped per
  project/feature in a `<project-slug>/` subfolder.
- **changes/** — in-flight changes, one folder per change at `changes/<change-id>/`,
  identified by a `change.md` identity file. Holds research, frame, plan, reviews. Created
  via `/sdd-plan` (or `/sdd-new`).
- **archive/** — completed changes, moved here from `changes/` when archived. Read-only by
  convention; skills refuse to write here.
