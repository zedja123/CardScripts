# How the game applies card text

Working rules for part A of the skill. `#number` is an official Q&A that shows the rule
(`rulings.py qa '#number'`); most are marked as precedents by the maintainers of the ruling
database. They are OCG answers. **[TCG]** marks a rule from Konami's TCG pages. A general rule
drawn from one Q&A is a reading of it: check a case that differs.

**Tested December 2026:** 22 random Q&As were answered from card texts and these rules before the
official answer was read. 17 agreed, 5 did not (they are now included below). So reasoning alone is
wrong too often to be called a ruling: always do the lookup.

## 1. May it be activated?

* **Only a colon or semicolon starts a Chain**, plus the activation of a Spell/Trap Card itself.
  Summoning, Tributing, changing battle position and paying costs cannot be chained to. **[TCG]**
* **It must be possible to do what the text requires**, seen from the moment of activation: a card
  to find, a zone, a legal target. A part after "then you can" does not have to be possible.
* **The effect may supply its own needs.** "Add 1 Dragon, then discard 1 Dragon" is legal with no
  Dragon in the hand (#8865). A cost may free the zone the effect needs, but then it must be paid
  with a card that frees it (#18428); the same for a card destroyed before the Summon (#19576).
* **A second part that only the first part makes impossible** does not stop the activation (#23507).
* **A part delayed to a later phase is not checked now** (#23006).
* **Zero counts.** Halving, lowering or swapping 0 ATK, or gaining 0 LP, is legal and counts as
  done (#10961, #17230, #16404, #19667). An effect that also negates needs a monster whose effects
  can still be negated, or something else to change (#12982).
* **Attempts that will fail may be allowed.** You can chain a negation to something whose
  activation cannot be negated; it does nothing (#14083). But you cannot try to take control of a
  monster whose control cannot switch, if it is the only choice (#17477).
* **"Includes an effect that ..."** looks at what the effect says, even if it is impossible now
  (#14068). Synchro, Xyz, Link and Pendulum Summons performed by an effect count as Special
  Summons it includes (#23933).
* **Cards that go to another place instead.** While cards sent to the GY are banished, a **cost**
  that sends a monster to the GY cannot be paid; also a cost that sends unknown cards from the
  Deck (#9234). An **effect** that sends cards is still legal, but the sending did not succeed:
  an "and if you do" or "then" part is not applied (#23818, #23097). Materials are different: the
  Link Summon (#20778) or the Fusion Summon by "Miracle Contact" (#23678) goes on.
* **"The turn you activate"** and "only Special Summon X once per turn" count successful Summons
  only. **[TCG]** They look at what the monster was treated as when Summoned (#24297).
* **Choosing between effects**: legal if at least one of the choices can be done (#11724).
* **A Continuous Spell/Trap** can use one of its effects as it is activated, but not one that
  sends "this face-up card" to the GY as a cost (#24095). Its triggers do not see events from
  before it resolved (#19471).

## 2. Building the Chain

Several triggers at once **[TCG]**, rulebook p. 50: turn player's mandatory, opponent's
mandatory, turn player's optional, opponent's optional; each player orders their own. Then fast
effects, starting with the player who did not make the last link (Konami, Fast Effect Timing).

* **TCG and OCG differ here.** In the TCG all trigger effects take part, also from the hand. In
  the OCG optional triggers from hidden places wait and are used like fast effects (#24174,
  #17888). Discard OCG answers that rest on this (marked, for example #12582, #12925, #16813).
* **"Cannot activate in response"** also stops triggers that would be added later in the same
  Chain, so the order chosen matters (#17888).
* Things that happen while a Chain is built or resolves are answered **after the whole Chain**, in
  a new one (#22833).
* **The trigger must still be where it can be activated.** If its place changes between the event
  and the activation, it does not activate. **[TCG]** 2021 update; #24228, #23251. Turned into an
  Equip Card: no (#13238).
* If control changed in between, the **new controller** may activate it (#23349, #24016).
* The event is judged when it happened, also if the card's name or Type changed after (#12691).
  The watching card must already be in place when the event happens (#12279).

## 3. Missing the timing

* "**When** ...: You can" needs the event to be the last thing that happened. "**If** ...: You
  can" and every mandatory effect do not. **[TCG]** PSCT part 7.
* The last thing that happened is: the last link to resolve (Chain Link 1), and in it the part
  after the last "then". "And if you do", "also" and "and" are the same moment as what is before
  them. A cost or Tribute paid to activate a link is never the last thing.
* Inflicting 0 damage still happened, and can cause others to miss the timing (#22137).
* "When X happens, your opponent cannot activate" protects only if X is the last thing (#23451).

## 4. Resolving a link

* Conditions before the colon are not checked again. Cost and targets are not chosen again.
* "That target" must still meet the targeting conditions; "it" only has to be there. "Both" needs
  all. **[TCG]** PSCT part 4; docs 02 §10.
* A card that left and came back is **a new card**: a targeting effect loses it. This is also so
  for a change between Monster Zone and Spell & Trap Zone that changes the card's kind (#9328). A
  Trap that becomes a monster and stays a Trap is the same card (#22093, #15243).
* Conjunctions: docs 02 §6. A Token counts as banished (#275) and an Extra Deck
  monster as "shuffled into the Deck" (#14925), but a card banished instead of sent to the GY was
  not sent (#23818).
* Summoning several at once by one effect: without zones for all of them, none is Summoned
  (#22518), unless the text says "as many as possible" or "up to".
* A continuous condition such as "if you control ..., send this card to the GY" applies before the
  activated effect starts to resolve (#14157).
* A continuous effect of a card that arrives while an effect resolves starts only after that effect
  has finished (#22890).
* A bulleted effect that depends on a state is fixed at activation (#23219).
* If an effect needs two targets for one linked action, losing one means that nothing is applied
  (#21112).
* The player who activates an effect that switches control chooses the zones for both monsters
  (#23069).
* An effect resolves as activated where the card was at activation (#21698).
* "Immediately after this effect resolves" happens before the next link resolves (#11166,
  #16359).

## 5. Negating: four different things

| Wording | What it stops | Card face-down or gone |
|---|---|---|
| "negate the Summon" | A Summon that does not start a Chain | |
| "negate the activation" | The whole activation. A Spell/Trap Card did not count as activated and was not on the field when destroyed (#23289) | Still works (#10826) |
| "negate that effect" | The effect of that link. It was activated | Still works (#14034) |
| "negate its effects" | The effects of a face-up card | Cannot be applied to a face-down monster (#21704, #6811) |

* A monster whose effects were negated by "negate its effects" and that then leaves the field still
  has its activated effect negated; if it is turned face-down, no longer (#12314).
* "You can only **activate** 1 per turn" is given back after a negated activation; "you can only
  **use**" is not.
* Costs are not refunded. **[TCG]**
* Lingering changes made by an effect, such as a new name, stay when the monster's effects are
  negated later. Continuous ones stop (#18811, #15597).
* Negating an Xyz material's effects before the Summon does not stop the effect it gives (#16363).

## 6. "Unaffected by"

* Ask: does the effect do something **to this card**, or to a player or another card?
* Affects the monster: attaching material (#19), placing counters (#19109), changing the attack
  target of the attacker (#22680), "cannot be destroyed" given to it (#10702), negating its
  activation (#17304).
* Does not affect it: "cannot be targeted" (binds the player, #10702), substitution that protects
  it (#18424). "Cannot be targeted for attacks" affects the attackers (#17557).
* A monster that Tributed itself to activate is no longer protected (#12523).
* "Unaffected by **activated** effects" covers only what is applied while a link resolves. Skill
  Drain and other lasting effects still apply to it, and so do later parts (#23491, #23259).

## 7. Damage Step

The rulebook allows Counter Traps and effects that directly change ATK/DEF, until damage
calculation begins. **[TCG]** Practice is wider and the official Damage Step page is no longer
online, so **look at the card's FAQ note first**: it usually says "can/cannot be activated during
the Damage Step". Usual results:

* yes: "negate the **activation**" Quick Effects (Stardust Dragon's note), mandatory effects, Flip
  effects (after damage calculation), triggers for events that happen there, any text that names
  the moment;
* no: "negate that **effect**" (Ash Blossom's note), Ignition Effects, Quick Effects without
  ATK/DEF change, text with "(except during the Damage Step)".

The end of the Damage Step is reached even if there was no damage calculation (#6177, #19155). A
negated attack was still declared (#21445).

## 8. Destruction, substitution, leaving

* An **optional** "you can destroy this card instead" cannot be used if this card would be
  destroyed at the same time (#17672, #21986); one that **must** apply does (#10501). A substitute
  that is another card may be used (#20669).
* A monster already determined to be destroyed by battle cannot be Tributed for a cost (#22233), but
  an effect may still choose to destroy it (#23937).
* Several "not destroyed once per turn" effects are all spent on the same destruction (#15427).
* Destruction by "you can only control 1" is not by a card effect (#8632). What a player is made
  to send by an "unaffected" boss is not "by card effect" (#13408).
* "Leaves the field **by your opponent**" includes the opponent's Tribute or material (#23560),
  not a card sent to the GY by the rules because an equip failed (#23547).
* Leaving to the Deck or Extra Deck by shuffling, or becoming Xyz material, does not trigger
  "leaves the field". **[TCG]** rulebook p. 51 and 2021 update.
* Xyz materials are not on the field. **[TCG]**

## 9. What a card remembers

| Fact | Flipped face-down | Banished and returned |
|---|---|---|
| Was Fusion, Synchro, Xyz, Link, Ritual or Special Summoned | kept (#213, #69, #15149, #16189) | kept (#22383, #16838, #18652) |
| Special Summoned **from a place** (from the GY) | lost (#23330) | kept (#23329) |
| Which materials were used, effects that depend on them | lost (#69) | lost (#69) |
| "Once per turn" without a name: already used | forgotten (#12487) | forgotten (#12487) |
| Being the target of a lasting effect | lost | lost (#17512) |

A change of control does not reset "once per turn" (#11282). Applying another card's effect
ignores that card's named limit (#16653), and the result counts as done by the card that applies
it (#23784).

## 10. ATK and DEF

Compute original value first, then current changes.

* Original ATK changes later: recalculate, then reapply gains and losses (#7, #22612). Values may
  go below 0 on the way; the shown value is at least 0 (#17230).
* A lasting change that set the current ATK is replaced when the original ATK changes later
  (#12291). In the other order it uses the changed original ATK (#21633).
* A monster's own continuous "set to" is applied after the change of the original (#6143).
* This order has many exceptions: always look for a Q&A (`rulings.py tags ATK`).
