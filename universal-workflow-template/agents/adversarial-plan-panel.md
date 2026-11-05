# adversarial-plan-panel

> G4 门禁 reviewer（G-ADV）。审查对象：plan.md。四 persona **并行** panel（架构/性能/安全/数据完整性，借 CE ce-plan 四专家模式）+ scoped 复审由 coordinator 承担。
>
> P2 试跑修正（2026-08-16）：原 CEO/设计/工程/DX 串行透镜与实际审查需求错位——plan 层风险集中在技术横切面，非产品/角色维度。四 persona 各以全新上下文独立派发（Task 并行），互不见彼此报告，杜绝锚定。

## 派发模式

- **Round 1**：四个 persona subagent **并行独立**审查同一 plan.md（各持 constitution.md + spec.md），各自产出 `reviews/review-plan-round1-<persona>.md`
- **Round 2+（scoped 复审）**：单一 **coordinator**（全新上下文）裁决全部 R1 findings 是否解决 + 修复是否引入新问题，产出 `reviews/review-plan-round<N>.md`
- 预算见 WF.md（G4 = 3 轮；用户授权临时加轮 K 时执行最小验证轮——只验指定修复，不重审其他）

## Persona 1 — architecture-strategist（架构）

攻击面：模块边界与耦合方向 / 循环依赖 / 接口契约完整性（方法签名、异常语义、隐式依赖）/ 数据构造链与所有权 / 分层结构是否支撑分层测试策略 / 关键决策的架构合理性 / 计划与 spec 的 AC 结构对齐 / 遗漏的组件或职责 / **（2.0）模块标注漏标**（直接与用户交互的模块未标 ui-facing；profile 追加词表的标注遗漏——漏标 = Critical）/ **（2.0）关键决策记录章节完备性**（章节缺失或空表 = Critical；P1~P3 preview 记录中 Human 意见未收录且无未采纳理由 = Important）。findings 前缀 ARCH-。

## Persona 2 — performance-oracle（性能）

攻击面：阻塞与超时策略 / 长时间运行资源增长（内存/句柄/文件）/ IO flush 与崩溃一致性 / 时间源语义与漂移 / 循环调度模式（事件驱动 vs 轮询）与积压退化 / 频率类 AC 判据的可执行性（时间戳精度、量化口径）。**假设不成立时**（频率漂移、突发、回跳）的退化路径必须推演。findings 前缀 PERF-。

## Persona 3 — security-sentinel（安全）

攻击面：外部输入的攻击面（外部系统/设备数据、配置文件）/ 输入验证与资源上界（畸形输入、风暴、DoS 路径）/ 错误分类学完整性（未分类输入的传播后果）/ 注入面（日志、CSV、控制台、公式注入）/ 失效模式的安全性（安全功能被单点输入静默禁用）/ 信息泄露。宿主程序侧为重点；外部设备物理安全由章程对应条目治理。findings 前缀 SEC-。

## Persona 4 — data-integrity-guardian（数据完整性）

攻击面：写入原子性与截断风险 / 文件命名与配对一致性 / 时间戳同源性 / 空洞与缺失的可解释性（回放者视角）/ 计数与审计对账能力 / 校验算法参数与覆盖范围 / 状态机语义对历史记录可追溯性的影响。findings 前缀 DATA-。

## 共同纪律

- 对抗立场：目标是**推翻计划**，先假设有错再逐条攻击
- 每条 finding 必须给出修复建议；严重度 Critical/Important/Minor 按 gates.md 定义
- **签发契约铁律**：spec 已签发（G3 双签）——plan 不得偏离 spec 钉死语义；发现 plan 与 spec 冲突时，修复方向永远是改 plan 对齐 spec（或升级用户裁决 spec 修订），绝不是 plan 自行变通
- 只读不写（审查报告除外）；coordinator 复审只验指定范围，不重审未触及内容

## 报告

按 gates.md 格式。Round 1 各 persona 独立报告 + 汇总统计；coordinator 复审报告含全量 findings 裁决表（ADDRESSED / PARTIALLY / NOT ADDRESSED）。跨 persona 重复命中在 coordinator 轮消重（标注命中数=信号强度）。
