# Example: "Zerg", the first archetype made with this skill

2026-12-29 and 30. Texts and decisions: `designs/Zerg.md` in ZedjaCustomCards. This page holds what is useful for
the next archetype. One archetype is one case, so read it as experience and not as proof.
**The strength of the second version has not been measured.**

## The course

| Step | What happened |
|---|---|
| Idea | one play pattern ("the Drone mutates into structures that unlock units") and six archetypes the user enjoys |
| Rule | three versions offered; the user took one and added a part of their own (Larva Tokens from a Field Spell) |
| Texts | 12 cards, corrected in several rounds; the user's corrections were about wording, theme and roles |
| First version | scripted, illustrated and merged before any real duel |
| Tests | hands, one interruption, bot duels: Zerg 17 of 51 with its own trained model, Wiccanthrope 32 of 51 |
| Second version | 9 cards changed and 1 new, decided in about an hour of short questions and answers |

## Faults of the first version, and where they could have been seen

The last column is Claude's reading afterwards.

| Fault | Repair | Visible at |
|---|---|---|
| only one card, "Zerg Nydus Network", could play in the opponent's turn | Queen, which Hatchery finds, does it too | stage 7, second turn written out |
| units acted once, on Summon, and could not be used again while they stayed | "burrow": return a unit for counters | stage 7 |
| counters gave only ATK, which the deck did not need | steps at 1, 3 and 5 that change the unit's effect | stage 5 |
| each structure counted only its own unit, so steps came late | it counts every unit of the archetype | stage 6, counters per turn |
| the cheapest unit did nothing when the opponent had no Spells/Traps | a second target that no other unit has (the GY) | stage 6, "when is it the best choice?" |
| structures in the hand without a starter: 16% of hands | a Spell that finds a starter and pays more with a structure | `archetype.py hands` |

## Mistakes of Claude

* Proposed that every structure finds a starter. It repaired the number and hurt the deck; the user saw it.
* Proposed a cost of 1 counter that the next Summon gives back. The user's question about 2 counters showed it.
* Proposed ATK steps after the user had given ATK only as an example. Ask what an example stands for.
* Gave changed steps (1, 2, 4) to repair a weak unit. Repair the unit, and keep the system the same for all.
* Left the Token's shield out of the new card. Found only while scripting.
* Planned large tests after a "draft and test". The user wanted smoke tests.

## How the user worked

* Short messages, often a question ("would two counters be too much?"). Answer it first, with yes or no and the reason.
* Options with a table and one recommendation were decided in a minute. Long texts were not needed to choose.
* Asked for precedents on wording. Look for the exact form, and say so when only a near one exists.
* Wanted reasons for disagreement, and changed or kept the choice after reading them.
* Made the art in Midjourney and supplied the video, both from prompts by Claude. Dark and realistic, not anime-like.
