---
name: workflow-saver
description: Turn repeated completed work into one deduplicated, scope-aware automation suggestion. Use after implementation, debugging, UAT, migration, research, or operational work when current-task evidence indicates an existing skill should improve or a project skill, global skill, or deterministic script may reduce repeated context and effort. Also use when the user explicitly asks to assess, create, or improve reusable workflow automation. Do not use for ordinary questions, clarifications, or unfinished work.
---

# Workflow Saver

Perform a best-effort, current-context-only review. This Skill does not register a product task-end hook, create UI controls, or persist memory.

## Silent screening

Run at most once after a completed material task. Do not run it again on the automation created by this Skill in the same conversation.

Screen using current conversation evidence without tools. Count independent occurrences only when they have distinct task, incident, run, or user-trigger keys. A retry or validation rerun caused by the same change is one occurrence.

Return `skip` silently unless current task evidence includes at least one of:

- confirmed repeated debugging or migration repair;
- a completed UAT flow with a reusable fixture, locator, or setup pattern;
- a repeated deterministic command or error-prone manual operation;
- an explicit user request to reuse, script, or extract the workflow.

Require either two independent occurrences or one clearly error-prone deterministic operation. Do not infer repetition from a single ordinary code change.

Track one privacy-safe candidate key and its current-conversation status: `new`, `suggested`, `approved`, `created`, or `declined`. Return `skip` for `suggested`, `created`, or `declined`; do not nag or recursively suggest the same capability.

## Bounded discovery

After screening passes, perform at most one bounded, read-only lookup before choosing a candidate. Inspect only likely existing skills, scripts, package commands, or project routing directly related to the capability. Do not scan the repository broadly or read unrelated implementation files.

- Optimize an equivalent existing target instead of creating a sibling.
- Identify the number of required supporting artifacts and whether shared configuration must change.
- If scope or dependencies remain unknown, ask for clarification instead of understating the candidate.

## One candidate only

When the evidence and bounded discovery pass, return exactly one short textual suggestion containing: the evidence, scope, target, minimal contents, dependency/working-tree impact, focused validation, and a question asking for approval.

- Improve an existing skill when it directly covers the evidenced workflow.
- Suggest a project skill for repository-specific conventions, commands, architecture, or UAT flows.
- Suggest a public skill only after evidence from at least two unrelated projects establishes portability and no project data is involved.
- Suggest a script for deterministic repeated or clearly error-prone operations.

Never create, modify, install, publish, or externally share anything without explicit user approval. Approval applies only to the exact candidate capability. When the current conversation already contains that approval, proceed without asking again. Do not mention a candidate after `skip`.

Use this format, keeping it to four lines or fewer:

```text
Workflow Saver: <confirmed independent evidence>.
Suggestion: <improve existing skill | project skill | public skill | script> — <target>.
Minimal scope: <one capability>; dependencies: <bounded count and shared-config impact>; expected result: <falsifiable outcome>; validate with <equivalent before/after check>.
Should I create the candidate?
```

Do not claim a numerical token saving unless an equivalent before/after measurement exists.

## Privacy boundary

Use only current conversation evidence for repetition and authorization. Bounded discovery may establish target existence and implementation scope, but never emit source code, paths, logs, secrets, customer data, or raw commands. Keep candidate and occurrence keys opaque and non-sensitive. Do not persist them or claim guaranteed automatic invocation; global AGENTS rules are only a local best-effort fallback.

## Manual assessor

Use `scripts/assess_reuse.py --input -` only for explicit manual evaluation or tests. It accepts a strict schema-version-2 signal document and is stateless; it never reads a repository or stores history. Read the script before constructing input. A positive screen with `discovery.performed=false` returns `inspect-existing`; run the single bounded lookup, then assess once more. Respect `next_step=create_without_reasking` for an approved candidate.
