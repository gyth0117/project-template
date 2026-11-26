---

description: "Executable plan template — tasks.md IS the SDD plan (no separate exec-plan)"

---

# Tasks: [FEATURE NAME]

> **This file is the only plan.** `superpowers:subagent-driven-development` reads it directly through
> the unmodified global `scripts/task-brief`. Do NOT create `exec-plan.md`,
> `docs/superpowers/plans/*`, or any second plan.

**Input**: `spec.md`、`plan.md`、`research.md`、`data-model.md`、`contracts/`

**Prerequisites**:
- 普通 S5：`plan.md`、`spec.md` 必需。
- S5-lite：允许两者不存在；Task 1 内联目标、边界、文件路径和验证命令即可。

P4 就是对本文件的人工批准。

**Plan contract（硬性）**：

- 每个任务是 `### Task <整数>:` 标题，从 1 连续编号，不跳号。
- 每个任务带 `**Task ID:** Txxx`、Files、Interfaces、2–5 分钟步骤和可运行 Verify。
- 禁止 `TBD` / `TODO` / “稍后补” / “加适当错误处理” / “类似 Task N”。
- **所有 `##` 标题必须放在任务列表之前。**
- **从 `### Task 1:` 到文件末尾只能连续排列任务块**，不得再出现 `##` 标题、尾随附录或分隔标题。
- 这是零复制约束：项目不修改全局插件的 `task-brief`，原生脚本会在下一个 Task 标题处切段。
- 生成最终文件时，删除 `## Task Block Format` 示例和占位任务，只保留真实约束、索引和任务。

## Global Constraints

> 从 `spec.md` / `plan.md` / `.specify/memory/constitution.md` **逐字抄**项目级约束：
> 版本下限、依赖白名单、命名与文案规则、平台要求、禁止使用的 API。一行一条。
> 每个任务都隐式继承本节；派发与评审都从这里取绑定要求。不要写成摘要。

- [CONSTRAINT 1]
- [CONSTRAINT 2]

## Dependency Graph

按任务依赖写清执行顺序；被依赖的任务必须先完成。不要使用阶段标题分隔任务。

## AC Coverage

| AC group | Tasks | Verification layer |
|---|---|---|
| [AC-x.y] | Task a - Task b | unit / mock / dut |

## P4 Gate

**P4 = 对本 `tasks.md` 的人工批准，必须发生在 S6 / Task 1 之前。**

批准前确认：每个任务都有精确文件路径、可运行的 `Verify` 命令、无占位写法；
`tasks.md` 是**唯一**计划文档（不存在 `exec-plan.md`）；任务块连续到 EOF。

## Task Block Format

每个任务严格按下面的块写。示例中的 `<...>` 生成时全部替换；实际任务标题必须是整数编号。

```text
### Task <N>: <任务标题>

**Task ID:** Txxx
**Phase:** Setup / Foundational / USn - <标题> / Polish
**Story:** USn（Setup / Foundational / Polish 写 `—`）
**Parallel:** yes / no
**Depends on:** Task a, Task b（无则 `—`）

**Files:**
- Create: `exact/path/to/file.ext`
- Modify: `exact/path/to/existing.ext:123-145`
- Test: `exact/path/to/test.ext`

**Interfaces:**
- Consumes: <前面任务产出的精确名称/签名>
- Produces: <后续任务可依赖的精确名称/签名>

**Verify:**
`exact command`
Expected: `exact result`

- [ ] **Step 1: Write the failing test** — exact test code or exact assertions
- [ ] **Step 2: Run it and confirm it fails**
- [ ] **Step 3: Write the minimal implementation**
- [ ] **Step 4: Run the verification command and confirm it passes**
- [ ] **Step 5: Commit** — only if already authorized
```

## Task List

### Task 1: <任务标题>

（按 Task Block Format 填写）

### Task 2: <任务标题>

（按 Task Block Format 填写）
