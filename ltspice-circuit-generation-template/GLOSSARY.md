# Glossary

## Feature

用户能够识别、具有独立功能结果和验收要求的单元。用户回答“单一功能还是
多个独立功能”，agent 负责 feature 的细节整理。

## Circuit block

Feature 内部的实现分块，例如偏置、输入级、增益级、反馈或保护。由 agent
根据调研和仿真决定，不要求用户确认。

## Topology contract

`topology.json` 所表达的电气连接契约，是唯一电气事实源。

## Schematic realization

`design.asc` 对 topology contract 的 LTspice 图形实现。它不是第二份
电气事实源。

## Requirement-driven report

只报告用户要求参数的 HTML 报告。每条电气需求必须有当前 RAW 生成的波形证据。

## Prototype

以功能可复现为目标的电路，不默认包含量产可靠性、热设计、EMC 或器件降额。

## Feature research gate

在写 feature spec 前，先完成现成实现、拓扑、参考设计和器件调研的门。

