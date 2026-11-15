---
name: project-question
description: Use when the user asks a question about this hardware project or wants an answer based on the Obsidian vault. Reads Project.md first, routes to relevant folders, cites project notes, and avoids treating raw capture as project fact.
---

# Project Question

## Goal

Answer from the project's own evidence, not from generic hardware knowledge
presented as project fact.

## Required process

1. Read `Project.md`.
2. Use its "问题路由" to select the smallest relevant set of folders.
3. Read coherent Markdown notes in the selected `00` to `09` folders.
4. Read `Project.md` linked indexes or decision notes when relevant.
5. Use `10_Notes/drafts/` only as draft material requiring review.
6. Never use `10_Notes/inbox/` or `10_Notes/archive/` as evidence for project
   facts.
7. Cite the notes used with Obsidian wikilinks.
8. Separate project evidence from general engineering knowledge.
9. State clearly when the vault does not contain enough evidence.

## Answer structure

Use only the sections needed by the question:

- **结论**
- **项目依据**
- **推理过程**
- **通用工程知识**
- **待确认**
- **来源**

Label statements when the distinction matters:

- `[事实]` directly supported by a project note or source;
- `[推断]` derived from those facts;
- `[推测]` a hypothesis requiring more evidence.

## Forbidden behavior

- Do not scan the entire Vault before reading `Project.md`.
- Do not invent a requirement, test result, parameter, standard clause, or
  datasheet value.
- Do not treat a draft, AI derivation, or fragmented inbox note as confirmed.
- Do not silently resolve conflicting project notes.
- Do not present general engineering guidance as a project decision.

## Insufficient evidence

If the relevant folders do not contain enough information, respond:

```text
当前 Vault 中没有足够依据回答该问题。
已检查：
- ...
缺少：
- ...
建议补充：
- ...
```
