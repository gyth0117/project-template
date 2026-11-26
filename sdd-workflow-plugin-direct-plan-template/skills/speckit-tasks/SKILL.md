---
name: "speckit-tasks"
description: "Generate a zero-copy executable SDD plan: tasks.md with contiguous ### Task blocks and no separate exec-plan."
compatibility: "Requires spec-kit project structure with .specify/ directory"
metadata:
  author: "github-spec-kit"
  source: "templates/commands/tasks.md"
---


## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## S5-lite Mode

If `$ARGUMENTS` contains `mode:s5-lite`, use this section instead of the normal document-driven outline:

1. Treat missing `spec.md` / `plan.md` as expected, not as an error. Never invent their paths or contents.
2. Use the explicit `output:<path>` from the router as the target `tasks.md`. The project must still have
   the `.specify/` structure, but no existing feature documents are required.
3. If `.specify/scripts/powershell/setup-tasks.ps1 -Json` cannot resolve a feature or template, skip it and
   use the installed override template; this fallback is valid only in S5-lite mode.
4. Generate exactly one `### Task 1:` block containing the inline goal, precise files, interfaces,
   2-5 minute steps, `**Verify:**`, and acceptance criterion. Include `## Global Constraints` with any
   constitution constraints that actually exist, plus the user-provided boundaries.
5. Put every `##` section before Task 1. After `### Task 1:` continue to EOF with no `##` headings.
6. Do not generate user-story phases, a dependency graph, or any other document. Stop after `tasks.md`
   and hand control back to the router for `ce-doc-review`.

## Pre-Execution Checks

**Check for extension hooks (before tasks generation)**:
- Check if `.specify/extensions.yml` exists in the project root.
- If it exists, read it and look for entries under the `hooks.before_tasks` key
- If the YAML cannot be parsed or is invalid, do not skip silently: tell the user that `.specify/extensions.yml` could not be read (include the parser error) and that no hooks were checked, including any mandatory (`optional: false`) hooks registered there, then continue normally
- Filter out hooks where `enabled` is explicitly `false`. Treat hooks without an `enabled` field as enabled by default.
- For each remaining hook, do **not** attempt to interpret or evaluate hook `condition` expressions:
  - If the hook has no `condition` field, or it is null/empty, treat the hook as executable
  - If the hook defines a non-empty `condition`, skip the hook and leave condition evaluation to the HookExecutor implementation
- When constructing command invocations from hook command names, replace dots (`.`) with hyphens (`-`). For example, `speckit.git.commit` → `$speckit-git-commit`.
- For each executable hook, output the following based on its `optional` flag:
  - **Optional hook** (`optional: true`):
    ```
    ## Extension Hooks

    **Optional Pre-Hook**: {extension}
    Command: `/{command}`
    Description: {description}

    Prompt: {prompt}
    To execute: `/{command}`
    ```
  - **Mandatory hook** (`optional: false`):
    ```
    ## Extension Hooks

    **Automatic Pre-Hook**: {extension}
    Executing: `/{command}`
    EXECUTE_COMMAND: {command}

    Wait for the result of the hook command before proceeding to the Outline.
    ```
    After emitting the block above you MUST actually invoke the hook and wait for it to finish before continuing. Run it the same way you would run the command yourself in this agent/session (the invocation may differ from the literal `{command}` id shown above, e.g. a skills-mode agent runs it as `/skill:speckit-...` or `$speckit-...`). Emitting the block alone does not run the hook.
- If no hooks are registered or `.specify/extensions.yml` does not exist, skip silently

## Outline

1. **Setup**: Run `.specify/scripts/powershell/setup-tasks.ps1 -Json` from repo root and parse FEATURE_DIR, TASKS_TEMPLATE_CONTENT, TASKS_TEMPLATE, and AVAILABLE_DOCS list. `FEATURE_DIR` and `TASKS_TEMPLATE` must be absolute paths when provided. `AVAILABLE_DOCS` is a list of document names/relative paths available under `FEATURE_DIR` (for example `research.md` or `contracts/`). For single quotes in args like "I'm Groot", use escape syntax: e.g 'I'\''m Groot' (or double-quote if possible: "I'm Groot").

2. **Load design documents**: Read from FEATURE_DIR:
   - **Required in normal mode**: plan.md (tech stack, libraries, structure), spec.md (user stories with priorities)
   - **S5-lite exception**: both may be absent; use only the router's inline task and documents that exist
   - **Optional**: data-model.md (entities), contracts/ (interface contracts), research.md (decisions), quickstart.md (test scenarios)
   - **IF EXISTS**: Load `.specify/memory/constitution.md` for project principles and governance constraints
   - Note: Not all projects have all documents. Generate tasks based on what's available.

3. **Execute task generation workflow**:
   - Load plan.md and extract tech stack, libraries, project structure
   - Load spec.md and extract user stories with their priorities (P1, P2, P3, etc.)
   - If data-model.md exists: Extract entities and map to user stories
   - If contracts/ exists: Map interface contracts to user stories
   - If research.md exists: Extract decisions for setup tasks
   - Generate tasks organized by user story through inline task metadata, not `## Phase` headings
   - Put the dependency graph and AC coverage before the task list
   - Mark parallel eligibility inside each task
   - Validate task completeness (each user story has all needed tasks, independently testable)

4. **Generate tasks.md**: Use TASKS_TEMPLATE_CONTENT (from the JSON output above) as the structure. For compatibility with older setup scripts that omit TASKS_TEMPLATE_CONTENT, read TASKS_TEMPLATE instead. Fill with:
   - Correct feature name from plan.md
   - All `##` sections first: Global Constraints, dependency graph, AC coverage, P4 gate
   - Then one `## Task List` heading
   - Tasks cover setup, foundational work, stories in priority order, and polish through inline
     `**Phase:**` / `**Story:**` metadata
   - All tasks must use the plan-block format (see Task Generation Rules below)
   - Clear file paths for each task
   - `### Task 1:` through EOF must contain only contiguous task blocks
   - Remove the template's `## Task Block Format` example and all placeholder task blocks

## Mandatory Post-Execution Hooks

**You MUST complete this section before reporting completion to the user.**

Check if `.specify/extensions.yml` exists in the project root.
- If it does not exist, or no hooks are registered under `hooks.after_tasks`, skip to the Completion Report.
- If it exists, read it and look for entries under the `hooks.after_tasks` key.
- If the YAML cannot be parsed or is invalid, do not skip silently: tell the user that `.specify/extensions.yml` could not be read (include the parser error) and that no hooks were checked, including any mandatory (`optional: false`) hooks registered there, then continue to the Completion Report.
- Filter out hooks where `enabled` is explicitly `false`. Treat hooks without an `enabled` field as enabled by default.
- For each remaining hook, do **not** attempt to interpret or evaluate hook `condition` expressions:
  - If the hook has no `condition` field, or it is null/empty, treat the hook as executable
  - If the hook defines a non-empty `condition`, skip the hook and leave condition evaluation to the HookExecutor implementation
- When constructing command invocations from hook command names, replace dots (`.`) with hyphens (`-`). For example, `speckit.git.commit` → `$speckit-git-commit`.
- For each executable hook, output the following based on its `optional` flag:
  - **Mandatory hook** (`optional: false`) — **You MUST emit `EXECUTE_COMMAND:` for each mandatory hook**:
    ```
    ## Extension Hooks

    **Automatic Hook**: {extension}
    Executing: `/{command}`
    EXECUTE_COMMAND: {command}
    ```
    After emitting the block above you MUST actually invoke the hook and wait for it to finish before continuing. Run it the same way you would run the command yourself in this agent/session (the invocation may differ from the literal `{command}` id shown above, e.g. a skills-mode agent runs it as `/skill:speckit-...` or `$speckit-...`). Emitting the block alone does not run the hook.
  - **Optional hook** (`optional: true`):
    ```
    ## Extension Hooks

    **Optional Hook**: {extension}
    Command: `/{command}`
    Description: {description}

    Prompt: {prompt}
    To execute: `/{command}`
    ```

## Completion Report

Output path to generated tasks.md and summary:
- Normal mode: total task count, task count per user story, parallel opportunities, independent test criteria
  for each story, suggested MVP scope.
- S5-lite: exactly one Task 1, its file paths, its Verify command, and the actual output path.
- Format validation: Confirm every task is a `### Task <integer>:` block with Task ID, Files, Interfaces, steps and a Verify command

Context for task generation: $ARGUMENTS

The tasks.md should be immediately executable - each task must be specific enough that an LLM can complete it without additional context.

## Task Generation Rules

**CRITICAL**: Normal mode MUST organize tasks by user story to enable independent implementation and testing.
**S5-lite exception**: generate exactly one `### Task 1:` and do not invent or organize user stories.

**Tests are OPTIONAL**: Only generate test tasks if explicitly requested in the feature specification or if user requests TDD approach.

### Plan Block Format (REQUIRED)

Every task MUST be a level-3 heading with an **integer** number, followed by this block:

```text
### Task <N>: <title>

**Task ID:** Txxx
**Phase:** Setup / Foundational / USn - <title> / Polish
**Story:** USn（Setup / Foundational / Polish 写 `—`）
**Parallel:** yes / no
**Depends on:** Task a, Task b（无则 `—`）

**Files:**
- Create: `exact/path`
- Modify: `exact/path:lines`
- Test: `exact/path`

**Interfaces:**
- Consumes: ...
- Produces: ...

**Verify:**
`exact command`
Expected: `exact result`

- [ ] **Step 1: Write the failing test** — exact code or exact assertions
- [ ] **Step 2: Run it and confirm it fails**
- [ ] **Step 3: Write the minimal implementation**
- [ ] **Step 4: Run the verification command and confirm it passes**
- [ ] **Step 5: Commit** — only if the user already authorized commits
```

**Why this exact form**: this workflow deletes the separate "S7 细化" stage. `tasks.md` IS the plan,
and `superpowers:subagent-driven-development/scripts/task-brief` extracts one task with
`^#+[ \t]+Task[ \t]+[0-9]+`. A `- [ ] T001 ...` bullet is **wrong** here: it yields a one-line
brief and breaks per-task dispatch. Because #11 does not modify that global script, every `##`
section must precede Task 1; after the task list starts, task headings must be contiguous to EOF.

**Format Components**:

1. **Heading**: `### Task <N>:` with N = 1..total, sequential, no gaps
2. **Task ID**: `T001`-style, sequential in execution order, for spec-kit traceability
3. **Phase / Story**: exact strings from spec.md; Setup / Foundational / Polish use `—`
4. **Files**: at least one `Create:` / `Modify:` / `Test:` with an exact path
5. **Interfaces**: exact names/signatures this task consumes and produces
6. **Steps**: each step is one 2–5 minute action; no placeholders
7. **Verify**: one runnable command plus the exact expected result

**Examples**:

- ✅ CORRECT:
  `### Task 12: Create User model`
  + `**Task ID:** T012`
  + `**Files:** - Create: src/models/user.py`
  + `**Verify:** pytest tests/models/test_user.py -v`
  + five checkbox steps
- ❌ WRONG: `- [ ] T012 Create User model in src/models/user.py`（旧 checklist 格式，`task-brief` 切不出来）
- ❌ WRONG: `### Task T012: ...`（标题编号必须是整数）
- ❌ WRONG: `### Task 12: ...` 缺 `Task ID` / `Files` / `Verify`

### Task Organization

1. **From User Stories (spec.md)** - PRIMARY ORGANIZATION:
   - Preserve user-story priority through `**Phase:**` and `**Story:**` fields inside each task
   - Do not create `## Phase` headings between tasks
   - Map all related components to their story:
     - Models needed for that story
     - Services needed for that story
     - Interfaces/UI needed for that story
     - If tests requested: Tests specific to that story
   - Mark story dependencies (most stories should be independent)

2. **From Contracts**:
   - Map each interface contract → to the user story it serves
   - If tests requested: Each interface contract → contract test task [P] before implementation in that story's phase

3. **From Data Model**:
   - Map each entity to the user story(ies) that need it
   - If entity serves multiple stories: Put in earliest story or Setup phase
   - Relationships → service layer tasks in appropriate story phase
   - For each field with constraints in data-model.md (max length, nullable/required, enum values, validation rules), quote the constraint verbatim in the task description so it is not left to implementation-time discretion

4. **From Setup/Infrastructure**:
   - Shared infrastructure → Setup phase (Phase 1)
   - Foundational/blocking tasks → Foundational phase (Phase 2)
   - Story-specific setup → within that story's phase

### Zero-Copy Layout

- Before the task list: `## Global Constraints`, `## Dependency Graph`, `## AC Coverage`, `## P4 Gate`.
- Open the task list with `## Task List`; Task 1 follows.
- From `### Task 1:` to EOF, emit only contiguous `### Task <N>:` blocks.
- Never place a `##` heading between tasks or after the last task.
- Encode execution stage with `**Phase:**`; encode user story with `**Story:**`.

## Done When

- [ ] tasks.md generated with `## Global Constraints` and `### Task <N>:` blocks (Task ID, Files, Interfaces, steps, Verify)
- [ ] All `##` sections precede Task 1; `### Task 1:` through EOF contains only contiguous task blocks
- [ ] Extension hooks dispatched or skipped according to the rules in Mandatory Post-Execution Hooks above
- [ ] Normal mode: completion reported with task count, story breakdown, and MVP scope
- [ ] S5-lite: completion reported with exactly one task, its Files/Interfaces/Verify, and output path
