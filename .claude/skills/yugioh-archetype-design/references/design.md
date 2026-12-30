# Archetype design reference

Basis: texts of 143 official archetypes that debuted from 2017 to 2025, five of them read in
full, and Mark Rosewater's articles on Magic design. No interview was found in which Konami's
designers explain their method, so the principles are a reading of the cards. Report:
https://claude.ai/artifact/519TU8YKUuCrtJ8gotXH1o

## Principles

1. **One rule, many roles.** The same rule shows in the searcher, the extender, the removal and
   the boss. In official archetypes the strongest shared wording is on a median of 58% of the
   cards (middle half 46% to 75%). Test: cover the names; can a reader still tell the archetype?
2. **The price is part of the identity.** Dinomorphia pays half its LP, and at 2000 LP or less
   its protections start. A rule without a price is only a bonus.
3. **The rule creates decisions.** Vanquish Soul asks which Attributes stay in the hand. If the
   condition is always met, or there is one correct line, there is no decision.
4. **The opponent can see it and answer it.** Columns, LP, a set card, a named monster. Give the
   opponent at least one point where a common card helps.
5. **Something is missing on purpose.** Write down what the archetype cannot do and refuse cards
   that fill that hole.
6. **Name, art and effect tell one story.** The effect should be guessable from the name.
7. **Some doors to the outside.** If every card names only the archetype, the deck builds itself.
   Two or three cards that work with a Type, an Attribute or a card kind leave room for the
   player's ideas.
8. **Simple at first sight, deep in use.** Spend complicated text on the flagship cards. A
   starter should be understood in one reading.

No single feature predicted popularity (16 compared). Do not justify a card with "official
archetypes have this many".

## Families of rules

| Family | Examples to read | Question for the user |
|---|---|---|
| A card kind with an unusual job | Labrynth (Normal Traps), Sky Striker (Spells), Purrely (Quick-Play Spells as material), Centur-Ion (monsters as Continuous Traps) | Which card kind is the hero? |
| An event to provoke | Tearlaments (sent to the GY by effect), Unchained (destroyed), Maliss (banished), Mitsurugi (Tributed) | What do your cards want to suffer? |
| A place on the field | Mekk-Knight and S-Force (columns), Vaylantz (moving), Elfnote (center zone) | Where on the field does the fight happen? |
| A price that becomes a benefit | Dinomorphia, Gold Pride (LP lower than the opponent's) | What does the player give up? |
| Information | Vanquish Soul (reveal), Danger! (random discard) | What is hidden, and who learns it? |
| A value that limits material | Spright (2), Mannadium (1500 ATK/2100 DEF) | Which number is sacred? |
| What the opponent did | K9, Mimighoul (cards on the opponent's field) | What does the opponent do to themselves? |
| Another time | Floowandereeze (Normal Summons in a row), Nephthys (next Standby Phase) | When does it pay back? |

Combining two families gives depth. Three usually hide the rule.

## Roles

| Role | Job | Common fault |
|---|---|---|
| Starter | begins the plan alone, from the hand | the plan needs two exact cards |
| Extender | continues after an interruption | it is as good as a starter, so nothing stops the deck |
| Payoff | rewards following the rule | it also works without the rule |
| Defense | slows the opponent, in the theme's own way | another unconditional negation |
| Recovery | gives a second plan in a long duel | it returns everything every turn |
| Boss | shows the rule at its largest | protected, negates and destroys at once |
| Door | connects to cards outside | better in other decks than in its own |

A card may fill two roles. Three is a warning.

Chance of at least one copy in the opening hand, 40-card Deck:

| Copies of starters | 5 cards | 6 cards |
|---|---|---|
| 3 | 34% | 39% |
| 6 | 58% | 65% |
| 9 | 74% | 81% |
| 12 | 85% | 90% |
| 15 | 92% | 95% |

Count as a starter only a card that begins the plan alone. Cards that need a starter first
(structures, equips, payoffs) are **stuck** cards: `archetype.py hands --starters 10 --stuck 7`
says how often they come without one. About 80% of hands with a starter was the target for Zerg; it
is a choice, not a rule.

Three ways to repair consistency, from the least to the most risky:

1. More copies, or a general searcher.
2. One separate card that finds a starter, with a limit per turn and a place in the Deck as its price. Best when it
   also gives the stuck cards a use.
3. Cards of the engine that find each other. Every line then begins the same way, and one card is as good as
   all. Miguel refused this for Zerg as over-consistent.

## Counters and steps

* Write down who gives counters, how many in one turn of each player, and in which turn each step is reached. If only its
  own unit feeds a card and that unit comes once per turn, 5 counters never come.
* A step that the first use already reaches is not a reward. Treat it as part of the basic strength.
* Steps should change **what the unit does** (second target, other destination, new way to attack), not only its ATK.
* A counter paid as a cost is free if the same play gives it back. Compare the count before and after the whole line.
* Say from where a cost of several counters may be taken. "From your field" lets the player split it and
  avoid the price; "from 1 card" does not.

## Usual size since 2021

First release: 7 to 10 cards. First year: 10 to 14, with 4 to 6 Main Deck monsters, 0 to 3 Extra
Deck monsters, 2 to 4 Spells, 1 to 3 Traps. 88% use at most one kind of Extra Deck monster.
`archetype.py profile` compares with the archetypes that have 8 or more cards, so its ranges are a
little higher.

## Critical check

Answer each with card names. "Not assessed" is a valid answer; a guess is not.

1. **Rule.** Which cards do not carry it? Why are they here?
2. **Openings.** For each starter alone: every step, the final field, cards left in the hand.
   The same with the worst likely hand.
3. **Interruption.** Where does one Ash Blossom, Infinite Impermanence or Nibiru stop each line?
   What remains? If nothing stops it, or anything ends it, change it.
4. **The opponent's turn.** Count what the final field can stop. What can the opponent still do?
5. **Loops.** List every effect without a "once per turn", every card that returns itself or
   another, and every pair that returns each other. Include general cards.
6. **Going second.** What does it do against a finished field?
7. **Abuse outside.** Which card is best in another deck? Does it need a limit?
8. **Escape from the price.** Can general cards remove the price or the weakness?
9. **Text.** PSCT correct; limits consistent (one style of "once per turn" unless there is a
   reason); longest text justified.
10. **Neighbours.** `archetype.py idea` for the rule. What does the player get here that the
    nearest official archetype does not give?
11. **Need of one card.** Does the whole play in the opponent's turn depend on one card? Zerg v1: 79% of hands had a
    starter, 54% also removed a card in that turn. Only one card could act there.
12. **Dead effects.** For each effect on Summon: what does it do in your first turn, with no opponent's cards? For each unit: in
    which situation is it the best choice? A unit that is never the best one is not a toolbox.
13. **Value of an effect.** Does the new effect give something that the card does not have already? A dodge is worth
    little to a card that returns anyway; there, the worth is the moment and what the return triggers.
14. **Same clause everywhere.** Every card that makes the same Token or allows the same thing carries the same limit. The new
    card of Zerg made a Larva without the shield that the other two cards give.
15. **Length.** Does the longest text still print well on the card picture? Move details to the card that owns them.
16. **Script.** Any effect without an existing similar script (`cdb.py analogs --text`)? Mark it
    as a risk before the user falls in love with it.

## Measuring

Each level answers another question. Offer them; do not start levels 3 to 6 unasked.

| Level | Answers | Does not answer |
|---|---|---|
| 1. `archetype.py hands` | how often a hand starts | whether the start is good |
| 2. Smoke tests: lint, load, one duel test per new effect, random duels | the scripts do what the text says | strength |
| 3. Scripted player, many hands, real engine | what a known line leaves behind, and how much one interruption costs | decisions, matchups |
| 4. Bot duels against several decks | rank next to decks played by the **same** bot | the deck's limit: the bot may not see the line |
| 5. The same with a model trained on the deck | how much of the gap was the player | play by people |
| 6. Real duels of the user | fun, clarity, feeling of power | numbers |

* Compare with at least two decks, one of them your own, and with the same player on each side.
* Give the number of duels and the uncertainty. 51 duels separate 33% from 63%, not 16% from 31%.
* Count the use of each effect, not only wins. It shows the dead ones. That winners used an effect more often does not
  prove that the effect wins.
* An interruption test needs the same test of another deck. Alone it cannot tell a fragile deck from a strict test: in Zerg v1
  one interruption at the worst moment cut play in the opponent's turn from 72% of hands to 8% or less with four
  of the five cards tried, and that figure has no comparison.
* A model trained on the old version does not know the new cards: a first indication, not a verdict.
* Tools for levels 3 to 5 were written for Zerg and are in the project files: `archetype-design/hand-tests/` and
  `archetype-design/decklight-tests/`.

## Credits

The collaborative working rules (options with a recommendation, the user's words kept unchanged,
"not assessed" without data, review that looks for faults) are adapted from
Claude-Code-Game-Studios by Donchitos, MIT license:
https://github.com/Donchitos/Claude-Code-Game-Studios
