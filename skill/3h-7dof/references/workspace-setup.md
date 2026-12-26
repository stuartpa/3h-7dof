# Workspace setup and Copilot capability notes

## Recommended setup

1. Create a Copilot Workspace named `3H-7DOF <Topic>` and invite the authors and contributors (Invite, top right of the workspace).
2. Install this skill for each participant (Plugins > Add > Upload, then choose `SKILL.md` or the ZIP). Skills require Microsoft Copilot (Premium).
3. Ask: "Set up a 3H/7DOF workspace for <topic>". Copilot creates the charter and registers.
4. Add source material to the workspace: prior strategy documents, research, meeting recaps.
5. Contributors capture ideas whenever they have them: "Capture: ...".
6. Before each authors' review: "Reconcile" then "Prep the authors' review".

## What is and isn't assumed about the platform

Treat these as things to verify in your tenant, not guarantees:

- Workspaces provide shared files and shared context for the team. The skill therefore treats **the register files** as the system of record, not individual chat histories, which may not be visible to other members.
- Whether a personal skill is invoked inside a Workspace chat may vary by client and rollout. If it isn't, run the routines in Copilot Chat or Cowork against the same shared files.
- Copilot cannot be relied on to observe every conversation automatically. Make capture a habit: point to meeting recaps and chat threads and say "capture from ...".
- Enforce author-only editing with file permissions as well as with this skill's rule 1.

## Acceptance test

1. Author A: "Set up a 3H/7DOF workspace for Test." Confirm files exist.
2. Contributor B (different account): "Capture: we should ship templates through the public gallery." Confirm the row appears for A.
3. Author A: "We accept I-0001." Confirm a D-0001 row and disposition change.
4. Author A edits the strategy document to mention it. Run "Reconcile". Confirm I-0001 is `represented` with a section.
5. Ask Copilot to edit the strategy document. It must refuse and offer a proposal instead.
