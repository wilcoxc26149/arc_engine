# Forgotten Self — design pitch

Competing experience concept for a future **`ForgottenSelf`** game repo that depends on **ArcEngine** as the world engine. Pitch only — no implementation yet. Sleep-on-it backlog item; see [status.md](status.md) **Later**. Full planning session archive: [forgotten_self_design.plan.md](forgotten_self_design.plan.md).

---

## Packaging

ArcEngine is a **multi-game world engine** — one graph/runtime substrate that can support many different game designs (questionnaire traveler + authored reveal, Forgotten Self, and others later). Forgotten Self is **one** experience on that engine, not the engine’s only identity.

| Repo | Owns |
|------|------|
| **`arc_engine`** | Graph schema, loader, traversal, (future) value stamps, chaos pool draws, eligibility gates, graduate-on-quit hooks, Cognee lore plumbing, CLI/UI harness patterns — **game-agnostic primitives** |
| **`ForgottenSelf`** (new, later) | Amnesia premise, probe/name-pressure content, value-axis theming, authored bootstrap past, graduate presentation, game entrypoint that depends on `arc_engine` |

Keep the Mira/forest demo in ArcEngine as a **reference world** for engine features — not as “the” ArcEngine game. Do not create the ForgottenSelf repo until a dedicated implementation pass. Other designs stay free to live as separate repos or alternate world packs that consume the same engine.

```mermaid
flowchart LR
  fs[ForgottenSelf_repo]
  ae[arc_engine]
  world[FS_world_modules]
  eng[World_API_chaos_graduate]

  fs --> ae
  world --> fs
  ae --> eng
```

---

## Premise

You wake with no memory and **no name**. The arc is not “pick a backstory, then walk a forest.” The arc *is* becoming yourself: each morally gray situation is a probe. Your answers stamp values; those stamps **bias** which beats chaos draws next. **You earn your name** — it is not typed at the door.

Meanwhile the world holds a **real forgotten self** — traces, witnesses, objects — that the player did not invent. Late in the arc, present-you and a past face meet — which face is a weighted roll, not a scripted reunion.

**Core tension:** reconstruction vs invention. Evidence insists someone existed. Answers write who you are *now*. Match, diverge, or refuse — that is the climax. The name you leave with (or refuse) is the seal on that climax.

**Session afterlife:** on quit, the present-self **graduates** into a descriptively rich NPC. A later run can meet them — including confronting a character *you* once were.

This competes with today’s flow in `world/creation.json`: name first, then origin/career/event/traits, then Mira’s reveal.

---

## Truth model

| Layer | What it is | Who authors it |
|--------|------------|----------------|
| **Past self** | Someone who lived here / left / failed / kept a vow | Authored figures and/or graduated NPCs from prior runs |
| **Present self** | Playable character defined by answer stamps; nameless until earned | Player choices this session |
| **Earned name** | Seal of identity — claimed, conferred, or refused | Deeds + resolve; never a start-of-run text box |
| **Graduated NPC** | Rich character sheet left behind on quit | Stamps, crystallize prose, deeds, name-state |
| **Story lead** | Which scenes / NPCs / evidence appear next | Chaos draw from pools; weights biased by stamps |

Past self is not a quiz answer key. False or overheard names mid-run are temptation with stamp weight, not character creation.

---

## Gray situations (not form fields)

Diegetic dilemmas that feel like personality-quiz items:

- Two goods in conflict, or two harms; no required villain option
- Answers are actions or short spoken stances, not “I am Loyal”
- Each option stamps value ticks and may tag consequence pools

Tone: mist/duty register (lanterns, thresholds, silence between lights) — same family as Mira’s “keep the path answerable.”

**Example:** A stranger asks which fork is safe. Short path floods after rain; long path costs the last light. Send them the honest long way, the tempting short way, or walk with them and leave your own errand cold?

---

## Value axes

1. **Care ↔ Boundary** — tend others vs protect the line / the self
2. **Truth ↔ Mercy** — name what is vs soften what hurts
3. **Duty ↔ Freedom** — keep the watch vs walk away when it costs you
4. **Belonging ↔ Solitude** — take a place at the table vs stay unnamed

Traits like “watchful” emerge from dominant axes at crystallization — not a menu pick.

---

## Arc (single run)

```mermaid
flowchart TD
  wake[Wake_nameless]
  sit1[Gray_situation]
  lead[Chaos_weighted_leads]
  evidence[Past_traces]
  sitN[More_situations]
  crystal[Identity_crystallizes]
  confront[Meet_forgotten_face]
  resolve[Earn_name_or_refuse]
  quit[Quit_or_end_run]
  graduate[Graduate_to_rich_NPC]

  wake --> sit1 --> lead
  lead --> evidence
  lead --> sitN
  sitN --> lead
  evidence --> sitN
  sitN --> crystal --> confront --> resolve --> quit --> graduate
```

1. **Wake** — Nameless. No origin/career form. Never a required name prompt.
2. **Probe loop** — Chaos draws gray situations; stamps bias later draws. Interleave evidence and **name-pressure** beats.
3. **Crystallize** — “Who you have become” prose from stamps; may still be nameless.
4. **Confront** — Chaos picks face from authored past + graduate pool.
5. **Resolve / earn the name** — inhabit, diverge (claim new), or refuse (unnamed).
6. **Graduate on quit** — write into the world under name-state (earned / false-accepted / unnamed).

---

## You earn your name

The player does not name the character at start. The name is an outcome of the arc.

| Path | How the name arrives |
|------|----------------------|
| **Conferred** | An NPC names you after a deed |
| **Claimed** | You speak a new name at resolve after rejecting the past’s |
| **Inhabited** | You answer to the forgotten / graduate name |
| **False early** | You accept a pressed name before crystallize (haunts the sheet) |
| **Refused** | Leave unnamed; thin graduate |

Inverts today’s CLI/Gradio: name is the last hard identity beat, not the first.

---

## Quit → rich NPC

**Trigger:** any exit can write a ghost; full crystallize + resolve yields a thick graduate.

**Sheet includes:** name-state, crystallize prose, axes/traits, deed anchors (including what they answered to), haunt placement.

**World role:** enters chaos pools (probe-giver, evidence, confront). Not a save-game resume — you *meet* them when drawn. Recency may weight up; never lock to “always last character.”

**Bootstrap:** until graduates exist, authored past fills pools.

```mermaid
flowchart LR
  runA[Run_A_present_self]
  npcA[Graduated_NPC_A]
  pool[Chaos_pools]
  runB[Run_B_blank_wake]
  meet[Drawn_confrontation_or_probe]

  runA -->|quit| npcA
  npcA --> pool
  runB --> meet
  pool -->|weighted_draw| meet
```

---

## Chaos-style randomization

Stamps **bias the dice**; chaos **picks the path**.

| Draw | Pool | Bias |
|------|------|------|
| Next probe | Gray-situation deck | Under-sampled axes; mild pull toward current lean |
| Evidence | Traces / greetings | Slight rhyme with stamps |
| Lead scene | Tagged consequences | Chosen stamp raises weight; others can still win |
| Confront face | Authored + graduates | Recency / similarity raise weight; mismatch remains possible |
| Haunt slot | Placement hooks | Weighted among hooks touched this run |

Chaos does not erase stamps or choose within a dilemma. Live play: fresh entropy. Debug seed for authoring only.

**Avoid:** always confronting the latest graduate; stamp thresholds that leave one path; shuffling text on a fixed beat order.

---

## Contrast with current ArcEngine

| Current | Forgotten Self |
|---------|----------------|
| Name prompt first | Nameless wake; earn name at resolve |
| Create then explore | Explore-as-create |
| Menu identity fields | Gray situations → value stamps |
| Finalize at `create_ready` | Crystallize mid/late |
| Traveler ends with session | Quit → NPC in chaos pools |
| Fixed / golden path | Weighted pool draws |

---

## Open questions (for later)

- When to spin the `ForgottenSelf` repo vs grow engine primitives first
- Weight curves and probe / name-pressure deck size
- Graduate thickness thresholds and storage format
- Mira’s role in Forgotten Self vs ArcEngine demo
- Distinct Cognee dataset for FS graduates vs shared stack
