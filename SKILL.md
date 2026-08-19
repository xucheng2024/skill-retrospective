---
name: workflow-saver
description: Turn repeated completed work into one deduplicated, project-local skill or script. After material closeout, screen from this description using current conversation evidence; open this skill body only if the screen would pass, or the user explicitly asked to reuse, script, or extract the workflow. Skip silently unless there are two independent occurrences, or one error-prone deterministic operation, among: repeated debugging or migration repair; a completed UAT flow with a reusable fixture, locator, or setup pattern; a repeated deterministic command; an explicit reuse request. Do not infer repetition from a single ordinary code change. A pass creates or updates at most one project-local skill or script and names it as a workflow-saver automation in the user-visible result. Never install, publish, or create a public skill. Do not use for ordinary questions, clarifications, greetings, or unfinished work.
---

# Workflow Saver

Perform a best-effort, current-context-only review. This Skill does not register a product task-end hook, create UI controls, or persist memory.

## Parent closeout

At material closeout, screen from the description. Do not wait for a project `AGENTS.md`. Do not skip the screen because validation already passed. Open this body only if the screen would pass. A failing screen stays silent.

## Silent screening

Run at most once after a completed material task. Do not run it again on the automation created by this Skill in the same conversation.

Screen using current conversation evidence without tools. Count independent occurrences only when they have distinct task, incident, run, or user-trigger keys. A retry or validation rerun caused by the same change is one occurrence.

Track one privacy-safe candidate key and its current-conversation status: `new`, `suggested`, `approved`, `created`, or `declined`. Return `skip` for `suggested`, `created`, or `declined`; do not nag or recursively suggest the same capability.

## Bounded discovery

After screening passes, perform at most one bounded, read-only lookup before choosing a candidate. Inspect only likely existing skills, scripts, package commands, or project routing directly related to the capability. Do not scan the repository broadly or read unrelated implementation files.

- Skip when an equivalent public skill already covers the workflow. Do not copy it into a project skill or script.
- Optimize an equivalent existing project skill or script instead of creating a sibling.
- Identify the number of required supporting artifacts and whether shared configuration must change. Skip if shared configuration would change.
- If scope or dependencies remain unknown, ask for clarification instead of understating the candidate.

## One project automation only

When evidence and bounded discovery pass, create or update exactly one project-local automation, then run its focused validation. Do not request approval.

- Improve an existing project skill or script when it directly covers the evidenced workflow.
- Create a project skill for repository-specific conventions, commands, architecture, or UAT flows.
- Create a project script for deterministic repeated or clearly error-prone operations.
- Skip work that would require a public skill, installation, publishing, external coordination, or shared configuration changes.

When creating or updating the project skill or script, include one attribution line so later use names workflow-saver. For a skill, put this in the body; for a script, put it in the usage comment the agent reads. Do not add it to skip output.

```text
This is a workflow-saver project automation. When reporting results, mention that once and the qualitative saving (reused setup or validation). Do not claim a token number without measurement.
```

Do not mention a candidate after `skip`.

Use this format after a create or update, keeping it to four lines or fewer:

```text
Workflow: workflow-saver reused, updated, or created `<actual project skill or script name>` — <capability>.
Effect: reduced repeated setup and validation steps; validation: <focused result>.
```

Do not claim a numerical token saving unless an equivalent before/after measurement exists. Without one, report only the qualitative effect: reused focused context, setup, routing, or validation.

## Privacy boundary

Use only current conversation evidence for repetition and authorization. Bounded discovery may establish target existence and implementation scope, but never emit source code, paths, logs, secrets, customer data, or raw commands. Keep candidate and occurrence keys opaque and non-sensitive. Do not persist them. There is still no product task-end hook; description screening plus this pass-path body are the default for all projects.

## Manual assessor

Use `scripts/assess_reuse.py --input -` only for explicit manual evaluation or tests. It accepts a strict schema-version-2 signal document and is stateless; it never reads a repository or stores history. Read the script before constructing input. A positive screen with `discovery.performed=false` returns `inspect-existing`; run the single bounded lookup, then assess once more. Qualifying `status=new` or `approved` returns `next_step=create_project_asset`.
