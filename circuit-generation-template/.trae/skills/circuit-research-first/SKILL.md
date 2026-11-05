---
name: "circuit-research-first"
description: "Research existing patents/papers/textbooks/app-notes before designing any new circuit. Invoke when user asks to design/generate a new circuit or topology, or create a new circuit project in this workspace."
---

# 先调研后设计工作流（Research-First Circuit Design）

本工作区的硬性规则：**任何新电路设计，必须先完成现有设计调研，再动手设计**。
直接凭空发明拓扑是禁止的——绝大多数"新"需求在行业里都有成熟方案，站在现有设计上
做增量改进，比从零发明更快、更可靠。

## 1. 触发条件

用户要求以下任一事项时，**必须先走完本 skill 的调研阶段**：
- 设计/生成一个新电路（新拓扑、新功能电路）
- 用新需求新建电路工程（从 circuit-generation-template 拷贝）
- 对现有电路做拓扑级变更（换结构，不是调参）

**不触发**：调参优化、修 bug、重跑仿真、画原理图、写报告、环境问题。

## 2. 调研阶段（Stage R）

### R1 提取检索关键词
从用户需求中拆出「电路类别 + 拓扑变体 + 关键约束」：
- 拓扑关键词：功能名 + 变体（例："charge pump" + "1.5x fractional ratio"）
- 约束关键词：输入输出范围、效率目标、纹波、器件数限制、负载类型
- 中英文各检索一轮（英文资料远多于中文）

### R2 检索渠道（按优先级）

| 渠道 | 检索入口 | 关注点 |
|---|---|---|
| 专利 | Google Patents（patents.google.com） | 拓扑结构权利要求、实施方案 |
| 论文 | IEEE Xplore / arXiv / 高校博士论文 | 拓扑分析方法、设计公式、优化方法论 |
| 教材 | 经典教材相关章节 | 基础拓扑与设计方程 |
| 厂商资料 | TI / ADI / MPS / onsemi 的 datasheet、app note | 已量产验证的拓扑、实测效率、选型表 |
| 开源/社区 | GitHub、EEVblog、StackExchange | 参考实现、踩坑记录 |
| 本工作区 | 已有工程目录 | 项目内已验证的基线电路（最可靠的参考） |

### R3 综述输出（必须落盘为 research.md）
调研结果写入新工程根目录 `research.md`，包含：

```markdown
# 调研综述：<电路功能>
## 1. 候选拓扑对比表
| 拓扑 | 关键指标（增益/器件数/效率/纹波/复杂度） | 来源 |
## 2. 专利综述（每篇必含）
- 专利号 / 标题 / 核心权利要求要点 / 与本设计的相关性 / 原文链接
## 3. 论文与教材
- 标题 / 作者或出处 / 核心贡献 / 链接或章节号
## 4. 厂商器件参考
- 型号 / 关键参数 / datasheet 链接
## 5. 选型决策
- 逐项对照 spec（输入输出范围、负载、纹波、效率、器件数）
- 选定参考拓扑：继承什么 / 改什么 / 为什么（每处改动给依据）
- 提炼可复用设计准则
```

### R4 拓扑选型决策
- 把候选拓扑逐一对照用户 spec（输入输出范围、负载、纹波、效率、器件数）
- 明确选定参考拓扑，写清三点：**继承什么**（直接采用的结构）、
  **改什么**（适配本需求的改动）、**为什么**（每处改动的依据）
- 从调研中提炼可复用的设计准则
  （例：电荷泵「截止相位体二极管反偏的开关位置，可用二极管替代 MOS，省栅驱」）

## 3. 调研之后的开发流程

调研综述经用户确认后，按 circuit-generation-template 的 7 步流程执行：
Step 1 手绘原理图 → Step 2 PySPICE 电路 → Step 3 DC 工作点 → Step 4 AC/Tran 仿真 →
Step 5 SKiDL KiCad 版 + ERC → Step 6 参数优化 → Step 7 回写验证 + 报告。

## 4. 红线（violation）

- 跳过调研直接给拓扑 = 违规
- 参考了专利但不提供原文链接和综述 = 违规
- 综述只有结论、没有对比依据（候选表/指标对照）= 不合格，退回重做
