# Third-Party Notices

本仓库（universal-workflow）融合并改造了以下开源项目的理念与方法。各上游项目均采用
MIT License 授权；依据 MIT 条款，本文件随本仓库及所有分发副本完整保留各上游的
版权声明与许可证全文。

| 上游项目 | 仓库 | License | 借用内容 |
|---------|------|---------|---------|
| spec-kit | https://github.com/github/spec-kit | MIT | artifact 模板体系、constitution/spec/plan/tasks 流程骨架、bug 修复流水线 |
| superpowers | https://github.com/obra/superpowers | MIT | brainstorming 方法、SDD（implementer/reviewer/re-review）、TDD、verification-before-completion |
| gstack | https://github.com/garrytan/gstack | MIT | plan-review persona、careful/freeze 护栏语义、真机 QA 守护进程模式（经 hw-test profile 改造为 DUT 驱动） |
| compound-engineering-plugin | https://github.com/EveryInc/compound-engineering-plugin | MIT | 对抗审查 persona 池、ce-compound 知识固化、learnings-researcher、ce-handoff 会话交接（经 uw-handoff 适配 TRAE/Windows） |

---

## spec-kit

**项目**: spec-kit — Toolkit to help you get started with Spec-Driven Development
**仓库**: https://github.com/github/spec-kit
**借用内容**: artifact 模板体系、constitution/spec/plan/tasks 流程骨架、bug 修复流水线（failure_paths 语义）

```
MIT License

Copyright GitHub, Inc.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## superpowers

**项目**: superpowers — An agentic skills framework & software development methodology that works.
**仓库**: https://github.com/obra/superpowers
**借用内容**: brainstorming 方法（苏格拉底式探索）、SDD（implementer/reviewer/re-review 分离）、TDD、verification-before-completion

```
MIT License

Copyright (c) 2025 Jesse Vincent

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## gstack

**项目**: gstack — Garry Tan's Claude Code setup
**仓库**: https://github.com/garrytan/gstack
**借用内容**: plan-review persona（经 P2 试跑修正为 ARCH/PERF/SEC/DATA 四透镜）、careful/freeze 护栏语义、真机 QA 守护进程模式（经 hw-test profile 改造为 DUT 驱动）

```
MIT License

Copyright (c) 2026 Garry Tan

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## compound-engineering-plugin

**项目**: compound-engineering-plugin — Official Compound Engineering plugin
**仓库**: https://github.com/EveryInc/compound-engineering-plugin
**借用内容**: 对抗审查 persona 池、ce-plan 四专家模式（ARCH/PERF/SEC/DATA）、ce-compound 知识固化（solutions 沉淀）、learnings-researcher

```
MIT License

Copyright (c) 2025 Every

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

**本地参考副本说明**: 本仓库开发时的本地分析副本位于同级 `../repos/` 目录，该目录
不随本仓库分发，亦非运行依赖。
