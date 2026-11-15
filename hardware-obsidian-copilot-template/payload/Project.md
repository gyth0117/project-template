---
hw_manifest: 1
hw_schema: 1
hw_project_id: ""
hw_project_name: ""
hw_project_status: active
last_maintained: ""
---

# Project Index

> [!important] AI 读取入口
> 回答任何项目相关问题前，先读本文件。根据“目录路由”和“问题路由”决定下一步要读哪些文件夹，不要一开始扫描整个 Vault。

## 项目概览

### 项目目标

### 当前阶段与版本

### 当前重点关注

## 目录路由

| 目录 | 内容 |
|---|---|
| `00_imformation/` | 项目背景、竞品、requirement、标准、关键决策 |
| `01_Schematics/` | 各阶段原理图、review log、changelist、原理图分析 |
| `02_PCB/` | 各阶段生产文件、assembly plan、PCB review |
| `03_BOM/` | 各阶段 BOM、替代料和选型依据 |
| `04_Software/` | 软件版本、临时版本、升级记录 |
| `05_Test/` | 测试方案、测试报告、工厂测试 specification 和分析 |
| `06_CAL_SIM/` | 电路计算、数学物理推导、仿真过程和结果 |
| `07_Document/` | milestone 交付文档、PI planning |
| `08_Component/` | datasheet、器件选型和器件阅读结论 |
| `09_Certification/` | 认证要求、认证文档和 review |
| `10_Notes/` | 原始记录、AI 草稿、待升级内容、低价值归档、维护日志 |

## 问题路由

- 项目目标、需求、标准、背景 → 先读 `00_imformation/`
- 原理图设计、review、change → 读 `01_Schematics/`，必要时读 `06_CAL_SIM/`
- PCB 生产、assembly、review → 读 `02_PCB/`，必要时读 `03_BOM/`
- 器件选择或 datasheet → 读 `08_Component/`，必要时读 `03_BOM/` 和 `01_Schematics/`
- 测试结果、工厂问题 → 读 `05_Test/`，必要时读 `01_Schematics/`、`02_PCB/`
- 公式、仿真、设计依据 → 读 `06_CAL_SIM/`
- 交付文档 → 读 `07_Document/`，然后回溯其来源笔记
- 认证 → 读 `09_Certification/`
- 原始流水账和 AI 草稿 → 只用于格式整理或待审核材料，不作为项目事实

## 术语与缩写

| 术语 | 含义 |
|---|---|

## 当前关键决策

## 当前开放问题

## 最近维护索引

<!-- hw-recent-maintenance:begin -->
- 尚未运行每日维护。
<!-- hw-recent-maintenance:end -->

## 人工维护入口

- 完整维护历史：`[[10_Notes/maintenance/index]]`
- 原始记录：`10_Notes/inbox/`
- AI 草稿：`10_Notes/drafts/`
