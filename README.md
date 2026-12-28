# 3h-7dof

A reusable Microsoft Copilot skill for writing **Three Horizons / Seven Degrees of Freedom** strategy documents in a shared Copilot Workspace.

**Humans author the strategy. Copilot makes sure nothing discussed is lost.**

A small named group of authors (default three) writes the strategy documents. Everyone in the workspace can contribute ideas, evidence and questions. Copilot acts as *Strategy Steward*: it records every contribution with provenance, classifies it on the 3x7 matrix, records the authors' decisions, and audits whether the documents reflect everything discussed. It never writes the strategy and never turns discussion into a decision.

## The framework

|  | H1 Extend the core | H2 Build emerging businesses | H3 Create options |
|---|---|---|---|
| DOF1 Existing products, existing customers | | | |
| DOF2 Existing products, new customers | | | |
| DOF3 New products and services | | | |
| DOF4 New delivery approaches | | | |
| DOF5 New geographies | | | |
| DOF6 New industry structure | | | |
| DOF7 New competitive arenas | | | |

Every idea lands in a cell. The coverage report shows which cells are thin and which accepted ideas are missing from the documents.

## Install

1. Download the versioned ZIP from the [latest release](https://github.com/stuartpa/3h-7dof/releases/latest).
2. In Microsoft Copilot: **Plugins > Add > Upload**, then choose the ZIP. Skills require Microsoft Copilot (Premium).
3. Create a Copilot Workspace, invite your authors and contributors, and add your source material.

To upgrade, remove the existing skill in Copilot **Plugins**, refresh and confirm it is gone. Upload the new ZIP once, refresh and confirm exactly one entry is present and enabled; then start a new chat and ask `3h-7dof what version are you?`.

## Use

| Say | Copilot does |
|---|---|
| "Set up a 3H/7DOF workspace for <topic>" | Creates the charter and four registers |
| "Capture: <idea>" or "Capture from <meeting recap / chat / file>" | Extracts, de-duplicates, classifies, appends with provenance |
| "We accept I-0012" (by an author) | Records decision D-nnnn and updates the idea |
| "Reconcile" | Compares the documents with the registers and writes the Coverage Report |
| "Prep the authors' review" | Decisions needed, contradictions, thin cells, discussion prompts |
| "Show the strategy status" | Read-only summary |

## Repository layout

```
skill/3h-7dof/            the skill (SKILL.md at the root of skill.zip)
  SKILL.md
  agents/ui_metadata.yaml
  references/             framework, register schemas, workspace setup
  assets/templates/       charter, registers, strategy outline, coverage report
  scripts/coverage.py     validation and 3x7 coverage matrix (stdlib only)
examples/                 sample registers
tests/                    unit tests for coverage.py
tools/build_skill_zip.py  packaging
docs/design.md            design and known limits
```

## Test

```
python -m unittest discover -s tests -v
python skill/3h-7dof/scripts/coverage.py --ideas "examples/10 Idea Register.md" --decisions "examples/11 Decision Register.md"
```

## Status

v0.1. Verify in your tenant that skills are invoked from Workspace chats and that register files are visible to all members; see `skill/3h-7dof/references/workspace-setup.md` for an acceptance test.

## License

MIT
