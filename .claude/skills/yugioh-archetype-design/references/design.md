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
11. **Script.** Any effect without an existing similar script (`cdb.py analogs --text`)? Mark it
    as a risk before the user falls in love with it.

## Credits

The collaborative working rules (options with a recommendation, the user's words kept unchanged,
"not assessed" without data, review that looks for faults) are adapted from
Claude-Code-Game-Studios by Donchitos, MIT license:
https://github.com/Donchitos/Claude-Code-Game-Studios
