# Hardware Project Vault Instructions

This workspace is an Obsidian vault and the GitHub Copilot workspace for one
hardware development project.

## Non-negotiable rules

- Preserve the user's technical meaning, uncertainty, and authorial voice.
- Never invent project facts, parameters, test results, datasheet values,
  requirements, references, or decisions.
- If evidence is missing, write `待确认` or `资料不足`.
- Do not move, rename, delete, or bulk-rewrite `00` to `09` unless explicitly
  requested.
- Default to small edits and drafts; do not silently rewrite user notes.
- Use Obsidian wikilinks for sources inside the vault.
- Mark AI-generated material visibly and retain its source links.
- Final or externally deliverable documents require explicit user review.

## Context priority

1. Read root `Project.md` before answering a project question.
2. Use its folder and question routing to select relevant `00` to `09` folders.
3. Read coherent Markdown notes in those folders.
4. Treat `10_Notes/drafts/` as AI draft material requiring review.
5. Never use `10_Notes/inbox/` or `10_Notes/archive/` as evidence for project
   facts; those folders may be formatted but not used for reasoning.
6. Prefer directly relevant notes over loading the entire vault.

## Content roles

- `00_imformation/` to `09_Certification/`: high-value project knowledge and
  evidence.
- `10_Notes/inbox/`: raw capture and low-context material.
- `10_Notes/drafts/`: AI drafts, translations, derivations, and deliverable
  drafts.
- `10_Notes/review/`: proposed project-context candidates awaiting approval.
- `10_Notes/archive/`: low-value processed material kept for reference.

For detailed folder and file rules, obey the matching file under
`.github/instructions/`.

Project skills are under `.github/skills/`:

- `format-notes`;
- `project-question`;
- `literal-translation`;
- `daily-note-maintenance`.

## Default work

- Format capture without changing its technical meaning.
- Turn coherent notes into reviewable drafts, not automatic final documents.
- Answer project questions from relevant notes and cite those notes.
- Keep AI derivations separate from the user's original equations.
- List assumptions, units, validity boundaries, and missing evidence.
- Write deliverable drafts to `10_Notes/drafts/`; do not place them in
  `07_Document/` without approval.

## AI content markers

```markdown
> [!ai-formatted] AI 格式整理
> 来源：[[Source Note]]。

> [!ai-translated] AI 直译
> 来源：[[Source Note]]。

> [!ai-generated] AI 整理
> 来源：[[Source Note]]。

> [!ai-derived] AI 推导
> 假设：...
> 待确认：...

> [!needs-confirmation] 待确认
> 当前资料不足以确定该结论。
```

Every semantic rewrite or derivation needs a source hint or an explicit
statement that no source was available.

## Write boundaries

- Do not overwrite user-authored Markdown without an explicit request.
- Do not modify `07_Document/` final deliverables automatically.
- Preserve unknown YAML/frontmatter fields.
- If sources conflict or multiple interpretations are possible, report the
  ambiguity instead of choosing silently.
