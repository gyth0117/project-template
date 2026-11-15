---
name: literal-translation
description: Use when the user asks to translate Chinese Markdown into English faithfully and idiomatically. Preserve meaning, hedging, technical terms, units, and ambiguity without paraphrasing or adding content, while using natural English grammar and word order.
---

# Literal Translation

## Goal

Produce a direct, faithful translation that reads like natural professional
English.

Here, "literal" means no paraphrase, omission, expansion, or change of meaning.
It does not mean word-for-word Chinese syntax. Adjust sentence structure and
word order when needed for idiomatic English.

## Required process

1. Read `Project.md`.
2. Identify the source note and output path.
3. If no output path is specified, create a copy under `10_Notes/drafts/`.
4. Preserve paragraph order and the sequence of ideas.
5. Use natural English grammar, collocation, and word order.
6. Split or merge sentences only when needed for clear English and never change
   the logical relationship between ideas.
7. Preserve every hedge, uncertainty word, negation, qualifier, and caveat.
8. Preserve technical terms, component identifiers, symbols, units, version
   strings, and equations.
9. Add a visible translation marker and a link to the source.
10. Do not add explanations unless the user separately requests them.

## Literal-fidelity rules

- Do not summarize.
- Do not omit meaningful repetition.
- Do not paraphrase to make the source sound more sophisticated.
- Do not strengthen uncertain statements.
- Do not change active/passive voice when the change affects responsibility.
- Do not replace a technical term with a broader generic term.
- Avoid Chinese-style calques when they are unnatural in English.
- Prefer concise, professional English over ornate language.
- If a Chinese term has no safe single English equivalent, keep the Chinese
  term in parentheses on first occurrence.
- If a sentence is genuinely ambiguous, preserve the ambiguity and add a
  separate `待确认` line below it.

## Output marker

Begin the translation with:

```markdown
> [!ai-translated] AI 直译
> 来源：[[Source Note]]。
> 在地道英文表达的基础上直译；未增删信息或进行意译。
```

## Completion report

Report:

- source file;
- output file;
- any terms kept in Chinese;
- any ambiguities requiring user confirmation;
- whether the source itself was modified.
