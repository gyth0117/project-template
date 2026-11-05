---
name: uw-compound
description: 阶段 S8。将本次工作流解决的问题固化为持久化学习文档写入 solutions/，供后续所有门禁检索。工作流终态节点。
---

# uw-compound — 知识固化（S8）

## profile 扩展（开工前必查）

读 `.fusion/profile.yaml` → 若 `active_profiles` 非空，按对应 manifest 的 `stage_extensions.S8` 读取扩展文档并**同等效力遵循**（冲突时扩展文档优先；领域专属的沉淀触发条件通常由此提供）。

## 职责（移植 CE ce-compound，并行子代理精简为单代理两档深度）

工作流完成后，把**值得复利的经验**写下来，让下一个 feature 的每一道门禁都更聪明。

## 沉淀判定（不是每次都写）

满足任一条件才产出 solutions/ 文档，否则记 no-op 并结束：

- G1~G6 任一门禁消耗 ≥2 轮（说明产物有系统性弱点）
- S7 触发过 bug 流水线（≥1 次失败重入）
- 实现中出现计划外架构调整 / 放弃备选方案有可复用教训
- 运行环境验证发现真实环境与 mock/unit 行为差异

## 产出格式：`solutions/<YYYYMMDD>-<topic-slug>.md`

```markdown
---
topic: <一句话主题>
feature: <feature 编号>
trigger: <沉淀判定条件>
related_gates: [G4, G6]        # 哪些门禁最该检索到它
---

# <问题/经验>

## 症状
当时怎么发现的（哪道门禁、第几轮）

## 根因
真正的原因链，不是表面现象

## 解法
做了什么、为什么有效

## 预防指南
下次哪个阶段、怎么提前识别（给门禁 reviewer 的检查点建议）

## 关联
相关 AC / 任务 ID / 审查报告路径
```

**两档深度**：默认完整档（上述全章节）；问题简单时用轻量档（症状/解法/预防指南三节）。

## 深度校验（借 CE ce-compound 领域验证者思路）

涉及以下领域时，产出前针对性自查对应维度，缺项补全再落盘：

| 领域 | 自查维度 |
|------|---------|
| 安全 | 漏洞类别 / 利用路径 / 残余风险 / 预防点 |
| 数据 | 何种不变量遇险 / 迁移回滚注意 / 验证方法 |
| 性能 | 瓶颈类别 / 为何有效 / 测量举证 / 监控点 |
| 模式 | 成因模式 / 他处复现识别特征 / 如何泛化 |

## solutions/ 审计（定期，独立触发）

非本 skill 主流程。当 solutions/ 超过 10 篇或季度性触发时，逐篇对照当前代码库判定：Keep / Update / Consolidate / Replace / Delete（借 ce-compound-refresh 五门闸），防知识漂移。

## 完成标志

solutions/ 新增文档（或显式 no-op 记录），`.fusion-state.yaml` 标记工作流 `terminal: reached`。
