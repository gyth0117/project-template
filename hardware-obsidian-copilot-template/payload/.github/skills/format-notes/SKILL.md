---
name: format-notes
description: Use when the user asks to clean up, organize, or normalize the formatting of an existing Markdown note without changing technical meaning. Do not use for content expansion, technical derivation, translation, or fact completion.
---

# Format Notes

## Goal

Improve readability while preserving the user's original technical meaning,
uncertainty, wording, numbers, units, symbols, and evidence.

## Required process

1. Read `Project.md` before processing a project note.
2. Identify the source note and the requested destination.
3. If no destination is specified, create a copy under `10_Notes/drafts/`.
4. Preserve the original note unless the user explicitly asks to modify it in
   place.
5. Reorganize only structure and Markdown presentation.
6. Add a visible note that formatting was performed by AI.
7. Report the output path and any ambiguity that could not be resolved by
   formatting alone.

## Allowed changes

- headings and heading hierarchy;
- paragraph order that does not change the argument;
- bullet and numbered lists;
- tables;
- callouts;
- code fences and inline code;
- spacing and Markdown syntax;
- splitting an overloaded section when all original statements remain.

## Forbidden changes

- Adding technical facts, explanations, values, test results, or references.
- Removing uncertainty, caveats, alternative interpretations, or open questions.
- Replacing the user's terminology with a more idiomatic but different term.
- Translating the note.
- Adding wikilinks or keywords unless the user separately requests it.
- Turning tentative statements into conclusions.
- Reordering content in a way that changes cause, sequence, or dependency.

## Output marker

Begin an AI-formatted copy with:

```markdown
> [!ai-formatted] AI 格式整理
> 来源：[[Source Note]]。
> 仅调整结构和 Markdown 格式，未补充技术事实。
```

## Completion report

Report:

- source file;
- output file;
- whether the original was modified;
- sections whose formatting changed;
- any unresolved ambiguity.
