---
name: literal-translation
description: Use when the user asks to translate Chinese Markdown into English with literal fidelity. Preserve meaning, sentence order, hedging, technical terms, units, and ambiguity instead of making the English more idiomatic.
---

# Literal Translation

## Goal

Produce an English translation that stays as close as practical to the source
Chinese. Literal fidelity takes priority over natural style.

## Required process

1. Read `Project.md`.
2. Identify the source note and output path.
3. If no output path is specified, create a copy under `10_Notes/drafts/`.
4. Preserve paragraph order and sentence boundaries unless a sentence is
   impossible to express without a minimal grammatical adjustment.
5. Preserve every hedge, uncertainty word, negation, qualifier, and caveat.
6. Preserve technical terms, component identifiers, symbols, units, version
   strings, and equations.
7. Add a visible translation marker and a link to the source.
8. Do not add explanations unless the user separately requests them.

## Literal-fidelity rules

- Do not summarize.
- Do not omit repetition merely to improve style.
- Do not merge short sentences into a more polished paragraph.
- Do not strengthen uncertain statements.
- Do not change active/passive voice when the change affects responsibility.
- Do not replace a technical term with a broader generic term.
- If a Chinese term has no safe single English equivalent, keep the Chinese
  term in parentheses on first occurrence.
- If a sentence is genuinely ambiguous, translate it literally and add a
  separate `待确认` line below it.

## Output marker

Begin the translation with:

```markdown
> [!ai-translated] AI 直译
> 来源：[[Source Note]]。
> 优先保持原文结构和含义，未进行意译或内容补充。
```

## Completion report

Report:

- source file;
- output file;
- any terms kept in Chinese;
- any ambiguities requiring user confirmation;
- whether the source itself was modified.
