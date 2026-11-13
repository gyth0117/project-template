---

description: "Executable plan template — tasks.md IS the SDD plan (no separate exec-plan)"

---

# Tasks: [FEATURE NAME]

> **This file is the plan.** `superpowers:subagent-driven-development` reads it directly through
> `scripts/task-brief`. Do NOT create `exec-plan.md`, `docs/superpowers/plans/*`, or any second plan.

**Input**: `spec.md`、`plan.md`、`research.md`、`data-model.md`、`contracts/`

**Prerequisites**:
- 普通 S5：`plan.md`、`spec.md` 必需。
- S5-lite：允许两者不存在；Task 1 内联目标、边界、文件路径和验证命令即可。

P4 就是对本文件的人工批准。

**Plan contract（硬性）**：

- 每个任务是一个 **`### Task <整数>:`** 标题，从 1 连续编号，不跳号。
- 每个任务带 `**Task ID:** Txxx`，保留 spec-kit 的追溯编号。
- 禁止占位写法：`TBD` / `TODO` / "稍后补" / "加适当错误处理" / "类似 Task N"。
- 每个任务必须有**精确文件路径**与**可直接运行的验证命令**。
- `##` 级标题可以出现在任务之间（阶段分隔）或文件末尾（依赖图/AC/P4）；`### Task N` 之间不要插别的 `###` 标题。

## Global Constraints

> 从 `spec.md` / `plan.md` / `.specify/memory/constitution.md` **逐字抄**项目级约束：
> 版本下限、依赖白名单、命名与文案规则、平台要求、禁止的 API。一行一条。
> 每个任务都隐式继承本节；派发与评审都从这里取绑定要求。不要写成摘要。

- [CONSTRAINT 1]
- [CONSTRAINT 2]

## Format

每个任务严格按下面的块写（示例里的 `<...>` 是占位，生成时全部替换）：

### Task <N>: <任务标题>

**Task ID:** Txxx
**Phase:** Setup / Foundational / USn - <标题> / Polish
**Story:** USn（Setup / Foundational / Polish 写 `—`）
**Parallel:** yes（不同文件、无未完成依赖）/ no
**Depends on:** Task a, Task b（无则 `—`）

**Files:**

- Create: `exact/path/to/file.ext`
- Modify: `exact/path/to/existing.ext:123-145`
- Test: `exact/path/to/test.ext`

**Interfaces:**

- Consumes: <前面任务产出的精确名称/签名>
- Produces: <后续任务可依赖的精确名称/签名>

**Verify:**

```text
<exact command>
```

Expected: <exact result>

- [ ] **Step 1: Write the failing test** — <精确测试代码或精确断言>
- [ ] **Step 2: Run it and confirm it fails**
- [ ] **Step 3: Write the minimal implementation**
- [ ] **Step 4: Run the verification command and confirm it passes**
- [ ] **Step 5: Commit** — 仅当用户已授权提交；未授权时在 ledger 记 `no commit`

---

## Phase 1: Setup

### Task 1: <任务标题>

（按上面的块填写）

---

## Phase 2: Foundational

### Task 2: <任务标题>

（按上面的块填写）

---

## Phase 3: US1 - <标题>（Priority: P1）

### Task 3: <任务标题>

（按上面的块填写）

---

## Phase N: Polish & Cross-Cutting

### Task <N>: <任务标题>

（按上面的块填写）

---

## Dependency Graph

按阶段与任务依赖写清执行顺序；被依赖的任务必须先完成。

## AC Coverage

| AC group | Tasks | Verification layer |
|---|---|---|
| [AC-x.y] | Task a - Task b | unit / mock / dut |

## P4 Gate

**P4 = 对本 `tasks.md` 的人工批准，必须发生在 S6 / Task 1 之前。**

批准前确认：每个任务都有精确文件路径、可运行的 `Verify` 命令、无占位写法；
`tasks.md` 是**唯一**计划文档（不存在 `exec-plan.md`）。
