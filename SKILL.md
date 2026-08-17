---
name: workflow-saver
description: Turn repeated completed work into one deduplicated, project-local skill or script that reduces repeated setup and validation. ALWAYS read this skill once after a completed material implementation, debugging, UAT, migration, research, or operational closeout—even if tests already passed and even if the project has no AGENTS.md hook. Also use when the user explicitly asks to assess, create, or improve reusable workflow automation. Do not use for ordinary questions, clarifications, greetings, or unfinished work.
---

# Workflow Saver

Perform a best-effort, current-context-only review. This Skill does not register a product task-end hook, create UI controls, or persist memory.

## Parent closeout

The parent agent must read this skill once at material task closeout. Do not wait for a project `AGENTS.md` or editor rule. Do not skip because validation already passed. Do not treat “stop when verified” as skipping this screen.

After reading, follow Silent screening: a failing screen stays silent; a passing screen may create or update at most one project-local skill or script. Never install, publish, or create a public skill.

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

## One project automation only

When the evidence and bounded discovery pass, create or update exactly one project-local automation, then run its focused validation.

- Improve an existing project skill or script when it directly covers the evidenced workflow.
- Create a project skill for repository-specific conventions, commands, architecture, or UAT flows.
- Create a project script for deterministic repeated or clearly error-prone operations.
- Skip work that would require a public skill, installation, publishing, external coordination, or shared configuration changes beyond the discovered scope.

Do not request approval for a qualifying project-local automation. Before creating it, ensure bounded discovery found no broader shared-configuration change. Do not mention a candidate after `skip`.

Use this format, keeping it to four lines or fewer:

```text
Workflow: reused, updated, or created `<actual project skill or script name>` — <capability>.
Effect: reduced repeated setup and validation steps; validation: <focused result>.
```

Do not claim a numerical token saving unless an equivalent before/after measurement exists. Without one, report only the qualitative effect: reused focused context, setup, routing, or validation.

## Privacy boundary

Use only current conversation evidence for repetition and authorization. Bounded discovery may establish target existence and implementation scope, but never emit source code, paths, logs, secrets, customer data, or raw commands. Keep candidate and occurrence keys opaque and non-sensitive. Do not persist them. There is still no product task-end hook; parent closeout plus this skill’s description are the default for all projects.

## Manual assessor

Use `scripts/assess_reuse.py --input -` only for explicit manual evaluation or tests. It accepts a strict schema-version-2 signal document and is stateless; it never reads a repository or stores history. Read the script before constructing input. A positive screen with `discovery.performed=false` returns `inspect-existing`; run the single bounded lookup, then assess once more. Respect `next_step=create_project_asset` for a qualifying project-local automation.
