---
applyTo: "10_Notes/**/*.md"
---

# Capture Workspace Instructions

Files under `10_Notes/` are capture-stage material. Their presence does not make
their content a project fact.

Read root `Project.md` before deciding what a capture is about or which business
folder could receive a promoted note.

## Allowed work

- Improve headings, lists, paragraph order, and Markdown readability.
- Split a long capture into clearer notes while preserving the original text.
- Identify a possible project topic and propose a context candidate.
- Create drafts in `10_Notes/drafts/`.
- Link drafts back to source notes.

## Required safeguards

- Do not infer project requirements, design decisions, test outcomes, or
  component parameters from `inbox/` or `archive/` notes.
- Do not move content into `00` to `09` without explicit user confirmation.
- Do not overwrite the user's original capture.
- Mark semantic rewrites, AI-generated text, and AI derivations with visible
  Obsidian callouts.
- When the scheduled maintenance job requests it, fill only missing safe
  metadata such as `keywords`, `tags`, `hw_note_type`, `hw_project_area`,
  `hw_context_status`, and `hw_suggested_folder`.
- If the note is too fragmented to understand, format it for readability and
  say that it is not suitable as project context.

## Promotion rule

A capture may become a project-context candidate only after it identifies:

- the object or subsystem;
- relevant background;
- evidence or current reasoning;
- current conclusion;
- unknowns or next actions;
- the proposed destination folder in `00` to `09`.

Place the candidate in `10_Notes/review/` and wait for user confirmation.
