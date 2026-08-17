---
name: workflow-saver
description: Turn repeated completed work into one safe, reusable automation suggestion. Use after implementation, debugging, UAT, migration, research, or operational work when current-task evidence indicates an existing skill should improve or a project skill, global skill, or deterministic script may reduce repeated context and effort. Do not use for ordinary questions, clarifications, or unfinished work.
---

# Workflow Saver

Perform a best-effort, current-context-only review. This Skill does not register a product task-end hook, create UI controls, or persist memory.

## Silent screening

Run at most once after a completed material task. Do not run scripts, scan the repository, read Git status, or add tool calls solely for this review.

Return `skip` silently unless current task evidence includes at least one of:

- confirmed repeated debugging or migration repair;
- a completed UAT flow with a reusable fixture, locator, or setup pattern;
- a repeated deterministic command or error-prone manual operation;
- an explicit user request to reuse, script, or extract the workflow.

Require either two independent occurrences or one clearly error-prone deterministic operation. Do not infer repetition from a single ordinary code change.

## One candidate only

When the evidence passes screening, return exactly one short textual suggestion containing: the evidence, scope, target, minimal contents, focused validation, and a question asking for approval.

- Improve an existing skill when it directly covers the evidenced workflow.
- Suggest a project skill for repository-specific conventions, commands, architecture, or UAT flows.
- Suggest a public skill only after evidence from at least two unrelated projects establishes portability and no project data is involved.
- Suggest a script for deterministic repeated or clearly error-prone operations.

Never create, modify, install, publish, or externally share anything without explicit user approval. Do not mention a candidate after `skip`.

Use this format, keeping it to four lines or fewer:

```text
Workflow Saver: <confirmed repeated evidence>.
Suggestion: <improve existing skill | project skill | public skill | script> — <target>.
Minimal scope: <one concrete capability>; expected result: <falsifiable outcome>; validate with <equivalent before/after check>.
Should I create the candidate?
```

Do not claim a numerical token saving unless an equivalent before/after measurement exists.

## Privacy boundary

Use only current conversation evidence. Do not persist or emit source code, task summaries, paths, logs, secrets, customer data, or raw commands. Do not claim guaranteed automatic invocation; global AGENTS rules are only a local best-effort fallback.

## Manual assessor

Use `scripts/assess_reuse.py --input -` only for explicit manual evaluation or tests. It accepts a strict, structured JSON signal document and is stateless; it never reads a repository or stores history.
