---
applyTo: "00_imformation/**/*.md,01_Schematics/**/*.md,02_PCB/**/*.md,03_BOM/**/*.md,04_Software/**/*.md,05_Test/**/*.md,06_CAL_SIM/**/*.md,07_Document/**/*.md,08_Component/**/*.md,09_Certification/**/*.md"
---

# Project Knowledge Instructions

Markdown files under `00` to `09` are candidate project knowledge. Read the
relevant files before answering a project-specific question or drafting a
deliverable. Root `Project.md` is the routing index and must be read first.

## Preserve project intent

- Keep the user's technical judgment, uncertainty, and authorship visible.
- Do not convert a proposal into a decision or a hypothesis into a measured
  result.
- Do not silently normalize component values, units, requirements, versions, or
  test conditions.
- Preserve existing frontmatter fields that this task does not own.

## Evidence and citations

- Prefer source links to other project notes.
- Distinguish project evidence from general engineering knowledge.
- Cite the note or evidence used for important technical claims.
- Do not invent a reference, standard clause, datasheet parameter, or test
  result.

## AI additions

Use visible Obsidian callouts for new AI text:

```markdown
> [!ai-generated] AI 整理
> 来源：[[Source Note]]。

> [!ai-derived] AI 推导
> 假设：...
> 待确认：...
```

Do not insert AI-generated content as if it were user-authored text.

## Editing rules

- Do not rewrite a user note unless explicitly asked.
- When drafting from project notes, write to `10_Notes/drafts/` first.
- Do not promote a draft into `07_Document/` without user approval.
- If sources conflict, report the conflict and ask for a decision.
- If the available project notes are insufficient, say so.
- During scheduled maintenance, fill only missing metadata and managed link
  blocks; do not rewrite the user's technical content.
