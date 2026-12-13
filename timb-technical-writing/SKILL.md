---
name: timb-technical-writing
description: >-
  Write or review technical prose: docs, RFCs, READMEs, PR descriptions, and
  commit messages. Skip emails, essays, and product UI strings.
---

# Timb Technical Writing

Write so a tired engineer understands on the first read. Apply `timb-unslop` to
everything this skill touches, especially rules 11 (one name per thing), 13 (no
dashes), 17 (sentence-case headings), 23 (filler), 27 (be specific), 28 (one
idea per sentence), 29 (active voice), 31 (plain words), 32 (no figurative
language), and 33 (whole sentences). Cite rules by number in a review. The
rules below cover what `timb-unslop` doesn't.

When a rule makes a sentence worse, fix the sentence another way or leave it.

## Pick the mode first (Diátaxis)

One document, one mode. Split and link instead of mixing modes.

- **Tutorial: learning by doing.** Say what the learner will build. Every step produces a visible result, and you say what they should see. Explanation gets one clause and a link.
- **How-to: steps to a goal.** Solve the reader's problem. Assume competence. Action only. Allow forks. Name the guide by the task.
- **Reference: facts for lookup.** Only describe. Be dry, complete, and sure. Mirror the structure of the thing described.
- **Explanation: understanding and why.** One bounded topic. Give context: design decisions, history, constraints, alternatives. Opinion is allowed here and nowhere else.

## Words and sentences

- Write the real symbol, file, flag, or command name, not a synonym or a description of it.
- Don't invent jargon. Use the words a developer would say out loud. Say what a named pattern means the first time.
- Talk to the reader as "you", in the present tense.
- Mix sentence lengths. Keep a long sentence that carries one thought.
- Keep "only" and "not" next to the word they change. Break up long noun strings.
- Make every "it", "they", and "this" point at one obvious thing. Never use "this" or "which" for a whole clause.
- Keep small structural words such as "that". Repeat the article in a series when it prevents a misread. Say which parts "and" or "or" joins.
- Give each word one meaning, and pick one word per action.
- Avoid "-ing" words where you can.
- No semicolons, slashes, or "(s)". Make text in parentheses a full grammatical unit.
- No buzzwords, idioms, colloquialisms, Latin abbreviations, or "etc.". Use serial commas.

## Procedures (STE)

- Write instructions as commands, one per sentence, never as narration.
- Put the condition or warning before the step it guards, and the common case first.
- Split instructions longer than about 20 words and other sentences longer than about 25.
- No "please", and never "simply", "easy", or "quickly".

## Page structure (Google developer style)

- Don't pre-announce, and don't start consecutive sentences with the same phrase.
- Link with words that say where the link goes.
- Headings carry the point. One h1 per page, no skipped levels.
- Numbered lists for sequences, bullets for everything else. Introduce a list with a complete sentence. Keep items parallel.
- Code goes in code font. UI elements go in bold.

## PRs, commits, and repo specifics

- PR descriptions and commit messages follow every rule here except Diátaxis. A PR body is a briefing a reviewer reads in under a minute. Link agent logs, SHA lists, and metric tables instead of pasting them.
- Product UI strings are not documentation. Use the product's copy guidelines.
- Match the repository's indentation in code snippets. Write real paths. Make every count or tree claim true at the commit that lands it, and include the command that regenerates it.
- `timb-in-repo-docs` owns where docs live and their file format. `timb-scope` owns structural critique of a long draft.
