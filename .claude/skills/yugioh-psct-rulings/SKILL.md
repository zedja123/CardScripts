---
name: yugioh-psct-rulings
description: Read, write and rule on Yu-Gi-Oh! card text (Problem-Solving Card Text, PSCT). Use when the user asks how a card or an interaction works, who is right in a ruling dispute, whether an effect can be activated, misses the timing, targets, has a cost or starts a Chain; and when card text must be written, corrected or reviewed, for example for a custom card. Scripting is done with edopro-card-scripting, design with yugioh-archetype-design.
---

# Card text and rulings

Two jobs: **rule** on a situation (part A) and **write or review** card text (part B).

Paths are relative to the CardScripts root. `R` is
`python3 .claude/skills/yugioh-psct-rulings/tools/rulings.py` and `S` is
`.claude/skills/edopro-card-scripting/tools`.

| File | Content |
|---|---|
| `docs/02-psct-to-lua.md` §1, §2, §4 to §6, §10 to §13 | The grammar, from Konami's PSCT articles: colon and semicolon, if and when, conjunctions, "that target" and "it", Summon wording |
| `references/rulings.md` | How the game applies text: activation, Chains, negation, "unaffected", Damage Step, substitution, what a card remembers; each rule with an official Q&A |
| `references/writing.md` | Current wording for new cards, with counts from recent official cards, and the review checklist |

## What decides, in this order

1. **The current official text** of each card (`$R card NAME`). The TCG text decides for the
   TCG. An old printing, a translation or memory does not.
2. **The rules**: the rulebook, Konami's rule pages and the PSCT articles.
3. **Official Q&As and FAQ notes** (`$R qa ...`). They are issued for the OCG. They are strong
   evidence for the TCG, not authority over it: watch for `MAY DIFFER IN THE TCG` and compare
   the TCG wording.
4. **The precedent** of another card with the same wording, named as such.
5. **Our engine**: what MASQPro and EDOPro do. It shows what will happen in the client, not what
   is right. A difference from 1 to 3 is a possible bug to report.

At a tournament the Head Judge has the last word. Say so when the question is about an event.
In MASQPro's own formats (Domain, 3 or 4 players), Miguel's rulings in the project memory come
before this list.

## A. Ruling on a situation

1. **Fix the facts.** Cards, who controls them, whose turn, phase and step, what was activated in
   which order, what was already used. If the answer depends on a missing fact, give the answer
   for each case instead of stopping; ask only when there are too many cases.
2. **Get the texts** with `$R card`. Never quote a card from memory. A custom card: read its text
   in its database (`python3 $S/cdb.py show`).
3. **Split each effect**: condition `:` activation `;` resolution; Spell Speed; optional or
   mandatory; target or not; conjunctions; limit per turn. Use docs 02.
4. **Walk through the events in order**: legal to activate? → Chain links, first to last →
   resolve last to first, checking for each link what is still true → triggers after the Chain.
   Use `references/rulings.md` for each step.
5. **Look for an official answer**: `$R qa CARD1 CARD2`, then one card with `--grep`, then a
   card with the same wording (`python3 $S/cdb.py analogs --text "..."`), then a topic
   (`$R tags`, `$R qa @"Costs" CARD`). Do this also when the logic looks clear: it is the check
   on your own reasoning.
6. **If the official answer contradicts your reasoning**, the official answer wins, and you say
   which wording explains it. If two sources disagree, show both and say which one you follow.
7. **Client question** ("why did MASQPro do this?"): read the script and, if needed, test it
   (edopro-card-scripting, `duelcheck.py`, `scenario.py`).

### The answer

Lead with the ruling in one sentence. Then the words of the card that decide it, the steps only
if the Chain matters, and the confidence:

* **Official**: a Q&A or FAQ note on these cards. Give its number, link and date.
* **By precedent**: a Q&A on another card with the same wording. Name the card.
* **By the text**: only the rules and the wording. Say that no official answer was found.
* **Unclear**: the text allows two readings. Give both, recommend one, and say who decides.

Never present the last three as official. Never invent a Q&A number. If the site cannot be
reached, say that the check was not made.

## B. Writing or reviewing card text

1. Get the intent in plain words: what happens, when, at what price, how often. A question about
   intent belongs to the designer; one about wording is yours.
2. Write with the patterns in `references/writing.md`. For each clause find an official card that
   does the same: `python3 $S/cdb.py search 'REGEX' --limit 5` or `cdb.py analogs --text "..."`.
   A phrase that no official card uses is a warning: use the official one, or say why not.
3. Run the checker: `textcheck.py db <file.cdb>`, `textcheck.py card <name>` or `textcheck.py text
   "<draft>"` (beside `rulings.py`). FIX and CHECK need an answer; SEE lists word groups that no
   official card has (half of the recent official cards have one, so it is only a hint). A clean
   report does not prove the text right: then do the review checklist at the end of
   `references/writing.md`.
4. For each effect, state the consequences the designer may not expect: can it miss the timing,
   can it be used in the Damage Step, what happens if the target leaves, what answers it.
5. Show changes as old text, new text and the reason. A change of wording that changes play is
   the designer's decision, never a silent correction.
