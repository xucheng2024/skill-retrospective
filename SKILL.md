---
name: skill-retrospective
description: Assess a completed engineering, debugging, research, or operational task for reusable automation. Use after a meaningful task when Codex should decide whether existing global or project skills/scripts can be improved, or whether to propose a new project or global skill without automatically changing installed capabilities.
---

# Skill Retrospective

Assess completed work only. Keep the review small, evidence-based, and opt-in for changes.

When a global post-task rule invokes this skill, run it once immediately before the final handoff. Use only evidence visible in the current conversation; do not create persistent task records unless the user explicitly requests them.

## Workflow

1. Run only after a task produced a confirmed result, a repeated friction point, or a reusable artifact. Skip greetings, single-answer questions, and unfinished work.
2. State the task outcome, repeated evidence count, and any paths or commands reused. Do not infer repetition from one task.
3. Run the assessor from the project root when a repository is available:

```bash
python "$CODEX_HOME/skills/skill-retrospective/scripts/assess_reuse.py" \
  --root "$PWD" --task "<completed task summary>" --repeated-evidence <count>
```

4. Read the decision before proposing anything:

   - `skip`: report no action in the final handoff.
   - `optimize-existing`: name the existing skill or script and propose a minimal, tested change.
   - `propose-project-skill` or `propose-global-skill`: provide a short candidate design and ask for approval before creating it.
   - `propose-script`: provide the deterministic workflow, inputs, outputs, and validation before creating it.

5. Never automatically create, install, overwrite, or publish a skill. Treat generated material as a candidate until the user explicitly authorizes it.

## Decision rules

- Prefer improving an existing skill when its name or description directly matches the task vocabulary.
- Propose a script only for deterministic work that has recurred at least twice or is demonstrably error-prone.
- Propose a project skill for repository-specific conventions, commands, architecture, or workflows.
- Propose a global skill only when the workflow is portable, has no project secrets, and is useful across unrelated projects.
- Require at least two independent occurrences before a new-skill proposal. One occurrence may only yield a note for later review.
- Do not copy secrets, source dumps, proprietary data, raw logs, or user credentials into skills or scripts.
- Keep successful proposals minimal: one clear trigger, a bounded workflow, and only the resources that eliminate repeated work.

## Candidate format

For a non-skip result, report: recommendation, evidence, scope (project/global), target to improve or proposed name, smallest useful contents, and a focused validation command. Do not claim token savings without a measured comparison.
