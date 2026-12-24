# Writing current card text

Counts: 2,982 official cards with a TCG date from 2022 to 2026, December 2026. They show what
Konami writes now. The grammar itself is in `docs/02-psct-to-lua.md`.

## Order of a text

1. Materials, or "Cannot be Normal Summoned/Set. Must be Special Summoned by ...".
2. Name clauses: "(This card is always treated as a "X" card.)".
3. Procedure to Summon itself, no colon.
4. Continuous effects.
5. Activated effects, in the order in which they are used.
6. Limits: "You can only use each effect of "NAME" once per turn."

## Patterns

| Intent | Write | Count |
|---|---|---|
| Optional trigger | "**If** ...: You can ..." | 1,418 cards |
| Trigger that must be answered at once | "**When** ...: You can ..." for activations, attacks, battle damage and battle destruction | 334 |
| Respond to an activation | "When your opponent activates a card or effect (Quick Effect): You can ..." | |
| Use in either turn | "During the Main Phase (Quick Effect): You can ..." | 553 with "(Quick Effect):" |
| B only if A, same moment | "A, **and if you do**, B" | 672 |
| B only if A, after it | "A, **then** B"; optional: "A, **then you can** B" | 1,070; 338 |
| Independent parts | "A, **also** B" | 499 |
| All or nothing | plain "and" between two actions: rare, avoid it | |
| Refer to the target | "it", "them"; "that target" only if the conditions must still hold | 922; 50 |
| Summon by this effect of another kind | "**Immediately after this effect resolves**, Synchro Summon ..." | 108 |
| Choice on activation, on resolution | "You can activate 1 of these effects;", "apply 1 of these effects" | 67; 26 |
| Limit for the turn after use | "you cannot Special Summon for the rest of this turn, except ..." | 187 |
| Limit that also looks back | "You cannot Special Summon the turn you activate this effect, except ..." | 43 |
| No use in the Damage Step | "If ... (except during the Damage Step): You can ..." | 305 |
| Duration | "until the end of this turn" (now common), "until the End Phase" | 194; 53 |

### Limits per turn

| Intent | Write | Count |
|---|---|---|
| Each effect once, all copies together | You can only use each effect of "NAME" once per turn. | 1,012 |
| One effect | You can only use this effect of "NAME" once per turn. | 713 |
| Only one of the effects | You can only use 1 "NAME" effect per turn, and only once that turn. | 111 |
| The Spell/Trap Card | You can only activate 1 "NAME" per turn. | 337 |
| Each copy by itself | Once per turn: | 79 |

"Once per turn:" is forgotten when the monster leaves or is turned face-down; use a named limit
unless that is wanted.

### Words

"GY", never "Graveyard" (0 of 2,982). "banishment" for the place (118 cards), "banished" for the
state. "monster", "Spell", "Trap", "Spell/Trap" with capitals for the card kinds; Types as names
("Zombie monster"), Attributes in capitals. "Special Summon", "Tribute", "Set", "Main Deck", "Extra
Deck" with capitals. "add to your hand", not "draw", from the Deck by choice. "negate the
activation" and "negate that effect" are different effects. "destroy" is not "send to the GY".

## Review checklist

1. **Colon and semicolon.** Every effect that should start a Chain has one; no continuous effect
   has one. Costs and targets are before the semicolon, nothing else is.
2. **You can.** Is every effect without it meant to be mandatory? A mandatory effect that repeats
   itself can lock the game in a loop.
3. **If or when.** A "when" on a Summon or on being sent to the GY misses the timing often.
4. **Target.** "target" or not is a choice: it decides what can answer the effect. A target that
   the text does not use after the semicolon is an error.
5. **Conjunctions.** Say aloud what happens if the first part fails, and if the second part fails.
6. **Limits.** Each effect has one, and it is the intended kind. Can the effect start itself again?
7. **Where.** The place it works from is clear: hand, field, GY ("If this card is in your GY:").
   "This card you control" or "this face-up card" when it must be on the field.
8. **Whose.** "you control", "your opponent controls", "on the field", "either GY". "Your
   opponent's card" (owner or controller?) is ambiguous: use an official phrase.
9. **Can and cannot.** "Cannot" beats "can". A restriction says from when to when, and for whom.
10. **Names.** Archetype in quotation marks as printed; "except "NAME"" on searches of itself.
11. **Scripting.** Every phrase has an official card with a script, or the new idea is marked for
    a test.
