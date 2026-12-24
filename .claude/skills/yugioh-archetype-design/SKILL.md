---
name: yugioh-archetype-design
description: Design Yu-Gi-Oh! archetypes and custom cards together with the user, step by step. Use when the user wants to create, extend, rework or review a custom archetype, needs ideas for a theme, a boss monster or support cards, or asks what makes an archetype good. The user makes the creative choices; Claude offers options, checks and writes. Scripting is done afterwards with edopro-card-scripting.
---

# Archetype design with the user

The user is the designer. You bring contrasting options, knowledge of official cards, card
text and criticism. **Never generate a whole archetype on your own**, also when asked to be
quick: go stage by stage and stop at each choice marked **[user]**.

`T` is `.claude/skills/yugioh-archetype-design/tools` and
`S` is `.claude/skills/edopro-card-scripting/tools`, from the CardScripts root.

Read `references/design.md` before stage 2. It holds the principles, the families of rules,
the roles and the critical check.

## Working rules

* **Ask before proposing**, one topic at a time, in plain words. A question must change the
  design; do not ask what the user already said.
* At each choice show 2 to 4 options that differ in how they play, not in wording. Say what
  each gives up, and recommend one with the reason. Always accept "none of these".
* "You choose" → make one proposal, mark it *(Claude's choice)* in the design file, go on.
* Keep the user's own words unchanged in the design file. Mark anything you filled in.
* Disagree when a choice hurts the archetype's rule: say what breaks and what would fix it.
  The user still decides; record the decision and do not raise it again.
* Never claim that a design is balanced from its text. Without duels the answer is "not
  assessed".
* A claim about an official card comes from the database (`cdb.py show`, `archetype.py read`),
  not from memory.

## The design file

`designs/<Archetype>.md` in the ZedjaCustomCards repository, started at stage 1 and updated
after each choice, so that a later session can continue:

```markdown
# <Archetype>
Stage: <number and name> · Next choice: <what the user decides next>
## In the user's words
## The rule            (one sentence; the closest official archetypes)
## Good at / Cannot do / Strength
## Roles               (table: role, card, status: idea, approved, scripted)
## Cards               (approved texts)
## Decisions           (date, choice, who chose, what was refused and why)
## Open problems
```

## Stages

1. **Idea [user].** Ask for an image, character, story or play pattern, archetypes the user
   likes and dislikes and why, and where the cards will be played. One or two questions are
   often enough. Read the user's earlier archetypes when they help
   (`archetype.py profile <file>.cdb`).
2. **The rule [user].** Offer three rules from different families that fit the idea. For each:
   the rule in one sentence ("When ..., your cards ...; the price is ..."), one turn of play as
   an example, and the nearest official archetypes, found with
   `python3 $T/archetype.py idea '<regex>'` and read with `archetype.py read`. If one already
   does the same, say so and name the difference. The user picks, combines or writes one.
3. **Strengths, weakness, strength level [user].** Two things it does well, at least one it
   cannot do, how the opponent sees and answers it, and an official archetype to compare its
   strength with.
4. **Roles [user].** A table of slots without texts. Start small: 7 to 10 cards, one kind of
   Extra Deck monster unless the rule needs more. The user adds, cuts and names slots.
5. **Flagship cards [user].** The boss and the card that shows the rule best, two versions of
   each. They must make sense to somebody who reads only those two.
6. **The other cards [user].** Groups of 3 or 4: starters, then extenders and recovery, then
   defense. Full card text, written with part B of the yugioh-psct-rulings skill, one line on
   why the card exists. The user approves or changes each group before the next.
7. **Critical check.** Save the cards as a draft (a JSON list in the `cdb.py new` format) and
   run `python3 $T/archetype.py profile draft.json`. Review every text with the
   checklist of yugioh-psct-rulings. Then do the whole check in `references/design.md` and look for faults, not for confirmation. Show each problem with
   the cards involved and one or two fixes. **[user]** decides on each.
8. **Data and scripts.** Only after the user approves the full list. Follow
   edopro-card-scripting: archetype number, database, scripts, lint, load test, random duels
   and scenario tests. A text that cannot be scripted as written goes back to the user.
9. **Play and revise [user].** Give a test deck and three questions for the first duels.
   Change one thing at a time and record why.

For **support for an existing archetype**: stages 1, then read all of its cards, state its rule
and what it lacks, then stages 4 to 9. For a **review**: stage 7 only, and offer changes.

## Tools

| Command | Use |
|---|---|
| `archetype.py profile NAME`, `FILE.cdb` or `DRAFT.json` | composition, functions, shared wording, next to official archetypes since 2021 |
| `archetype.py idea REGEX` | does a rule exist already, and where |
| `archetype.py read NAME` | texts of an official archetype's first year |
| `archetype.py refresh` | rebuild the comparison data after new sets (needs db.ygoprodeck.com) |

A mark "above" or "below" is a question to ask, not a fault. The best themes leave the usual
range exactly where their rule is.
