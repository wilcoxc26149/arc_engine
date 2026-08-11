---
name: Forgotten Self Design
overview: "Design write-up only for Forgotten Self as a future game repo on top of ArcEngine: earn-your-name amnesia arc, gray probes, chaos routing, quit→NPC graduation."
todos:
  - id: write-design-doc
    content: Write docs/forgotten-self.md (earn-your-name, packaging, axes, chaos, probe loop, graduate/echo).
    status: completed
  - id: status-pointer
    content: Add a Later pointer in docs/status.md to the forgotten-self design (no engine work, no new repo yet).
    status: completed
isProject: false
---

# Forgotten Self — Design Write-Up

Archived copy of the Cursor planning session (source: `.cursor/plans/forgotten_self_design_cf8c3d93.plan.md`). Readable pitch: [forgotten-self.md](forgotten-self.md).

## Deliverable

When approved, write this design to [`docs/forgotten-self.md`](forgotten-self.md) and add a short pointer under **Later** in [`docs/status.md`](status.md). **No engine changes, world JSON changes, or new repo in this pass** — pitch lives in ArcEngine docs until ForgottenSelf is spun up.

---

## Packaging (locked)

**Yes:** ArcEngine is a **multi-game world engine**; Forgotten Self is **one** game/experience on top of it — not the only design the engine will ever host.

| Repo | Owns |
|------|------|
| **`arc_engine`** | Graph schema, loader, traversal, (future) value stamps, chaos pool draws, eligibility gates, graduate-on-quit hooks, Cognee lore plumbing, CLI/UI harness patterns — **game-agnostic primitives** |
| **`ForgottenSelf`** (new, later) | Amnesia premise, probe/name-pressure content, value-axis theming, authored bootstrap past, graduate presentation, game entrypoint that **depends on** `arc_engine` |

```mermaid
flowchart LR
  fs[ForgottenSelf_repo]
  other[Other_game_designs]
  ae[arc_engine]
  world[FS_world_modules]
  eng[World_API_chaos_graduate]

  fs --> ae
  other --> ae
  world --> fs
  ae --> eng
```

**Why split:** ArcEngine’s README already frames an engine others grow on; Forgotten Self’s identity loop (earn name, chaos pools, quit→NPC) is product narrative, not core library. Keeping Mira/forest demo in `arc_engine` lets the engine stay a working **reference** world while ForgottenSelf (and future titles) ship competing or parallel experiences without deleting the demo.

**This pass:** design doc only inside `arc_engine/docs`. **Do not** create `ForgottenSelf` until a later implementation pass. When that pass comes: new repo + thin dependency on ArcEngine; engine grows generic mechanisms usable by many designs; ForgottenSelf grows content and the nameless→named loop.

---

## Premise

You wake with no memory and **no name**. The arc is not “pick a backstory, then walk a forest.” The arc *is* becoming yourself: each morally gray situation is a probe. Your answers stamp values; those stamps **bias** which beats chaos draws next. **You earn your name** — it is not typed at the door. Meanwhile the world holds a **real forgotten self** — traces, witnesses, objects — that the player did not invent. Late in the arc, present-you and a past face meet — which face is a weighted roll, not a scripted reunion.

**Core tension:** reconstruction vs invention. Evidence insists someone existed. Answers write who you are *now*. Match, diverge, or refuse — that is the climax, not a questionnaire summary screen. The name you leave with (or refuse) is the seal on that climax.

**Session afterlife:** when the player quits (or otherwise ends the run), the crystallized present-self does not vanish. They **graduate** into a descriptively rich NPC seeded into the world — under the name they earned, a false name they accepted, or as an unnamed presence. A later run can meet them — including the uncanny beat of confronting a character *you* once were.

This competes with today’s flow in [`world/creation.json`](../world/creation.json): **name first**, then origin/career/event/traits, then Mira’s reveal. Forgotten-self folds creation into play, delays naming until it is deserved, and turns finished travelers into living world memory.

---

## Truth model (locked)

| Layer | What it is | Who authors it |
|--------|------------|----------------|
| **Past self** | Someone who lived here / left / failed / kept a vow | Seeded authored figures **and/or** graduated NPCs from prior runs |
| **Present self** | Playable character defined by answer stamps; nameless until earned | Player choices this session |
| **Earned name** | The seal of identity — claimed, conferred, or refused | Deeds + resolve; sometimes an NPC confers; never a start-of-run text box |
| **Graduated NPC** | Descriptively rich character sheet left behind on quit | Auto-composed from stamps, crystallize prose, key deeds, name-state |
| **Story lead** | Which scenes, NPCs, and evidence appear next | **Chaos draw** from pools, weights biased by stamps / graduate axes |

Past self is **not** a “correct quiz key.” There is no score for guessing who you were. Past self is dramatic pressure: hospitality offered to the wrong person, a ledger that expects a hand that no longer moves that way, a familiar stranger who flinches at your cadence — and, across sessions, **an NPC who still believes they are the traveler.** False or overheard names may be offered mid-run as temptation; accepting one early is a choice with stamp weight, not “character creation.”

---

## Interaction shape: gray situations, not form fields

Replace origin/career/event/trait hubs with **diegetic dilemmas** that feel like personality-quiz items but live inside scenes:

- Two goods in conflict, or two harms; no “villain option” required.
- Answers are actions or short spoken stances, not “I am Loyal.”
- Each option stamps one or more **value ticks** (see axes below) and may set a **lead tag** (which beat unlocks next).

Tone stays in the existing mist/duty register (lanterns, thresholds, silence between lights) — same family as Mira’s “keep the path answerable,” not a corporate ethics battery.

**Example situation (illustrative, not final content):** A stranger asks which fork is safe. One fork is shorter but floods after rain; the other is longer and costs them the last light. Do you send them the honest long way, the tempting short way, or walk with them and leave your own errand cold? Stamps land on care vs duty vs self-preservation; the next node may be the flooded path, a grateful return, or an empty cottage when you get back.

---

## Value axes (working set)

Keep a small, authorable set — enough to branch, few enough to remember when writing nodes:

1. **Care ↔ Boundary** — tend others vs protect the line / the self
2. **Truth ↔ Mercy** — name what is vs soften what hurts
3. **Duty ↔ Freedom** — keep the watch vs walk away when the watch costs you
4. **Belonging ↔ Solitude** — take a place at the table vs stay unnamed

Each dilemma ticks one primary axis (optional secondary). Stamps accumulate as counts or lean enums on the traveler draft (conceptually the same slot as today’s `attributes.creation`, but filled mid-story). Traits like “watchful” become **emergent labels** derived from dominant axes at crystallization — not chosen from a menu.

---

## Arc structure (single run)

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

1. **Wake** — Nameless. No origin/career form. Body knows a path; mind does not. UI may say “traveler” or nothing — never a required name prompt.
2. **Probe loop** — Chaos draws the next gray situation from a pool; answers stamp values; those stamps **bias** later draws. Interleave **evidence** (journal hand, scratched name, wrong greeting, graduated NPC). Chaos may draw **name-pressure** beats: someone calls you by a forgotten name, a ledger line waits for a signature, Mira asks what to call the extra bowl.
3. **Crystallize** — After N probes (or when axes are decisive), present-self sheet locks: short prose “who you have become,” derived from stamps — still may be nameless.
4. **Confront** — Chaos picks the confronting face from authored past + graduate pool. The past may speak a name you do not remember earning.
5. **Resolve / earn the name** — Naming is the seal of resolve, not a menu before play:
   - **Inhabit** — take up the forgotten name (or the graduate’s name) and the role it binds
   - **Diverge** — refuse that name; earn a **new** name from a deed, a witness, or a chosen word the world will keep
   - **Refuse** — remain unnamed; graduate as a thin, answerable absence (“the one who would not name themselves”)
6. **Graduate on quit** — present-self writes into the world under its **name-state** (earned / false-accepted / unnamed). Thick graduates almost always have an earned or inhabited name; thin ones often do not.

Mira’s cottage / lantern duty remains a natural pressure surface; she may be witness, mirror, name-giver, or keeper of absences — including absences left by graduated travelers.

---

## You earn your name (locked)

**Vow:** the player does not name the character at start. The character’s name is an outcome of the arc.

| Path | How the name arrives | Stamp color |
|------|----------------------|-------------|
| **Conferred** | An NPC names you after a deed (hospitality, truth told, watch kept) | Belonging, Care, Duty |
| **Claimed** | You speak a new name at resolve after rejecting the past’s | Freedom, Boundary |
| **Inhabited** | You answer to the forgotten / graduate name | Duty, Belonging — with cost |
| **False early** | You accept an overheard or pressed name before crystallize | Mercy or Fear-adjacent cost; may haunt graduate sheet as “once called X” |
| **Refused** | You leave unnamed | Solitude; thin graduate |

**Authoring rule:** name-pressure situations are gray like other probes — accepting, correcting, or declining a name ticks axes. The final earned name at resolve overrides temporary labels for the graduate’s primary display name, but deed anchors may remember what you answered to along the way.

**Contrast with today:** [`main.py`](../main.py) / Gradio ask for a name before creation. Forgotten-self inverts that: name is the last hard identity beat, not the first.

---

## Quit → rich NPC (session afterlife)

**Trigger:** player quits, abandons, or completes a resolve beat. Prefer “any exit writes a ghost” over “only finished arcs graduate,” so even early exits leave a thin presence; full crystallize + resolve yields a thick one.

**What gets written (descriptively rich sheet):**

- Display name = **name-state** at quit: earned, inhabited, false-accepted, or unnamed epithet
- Crystallize prose (“who they became”) expanded into NPC `text` — voice, posture, what they keep, what they fear
- Dominant value axes + emergent traits
- A few **deed anchors** from this run (which fork they chose, whom they walked with, which vow they broke, **what they answered to**) so dialogue can cite specifics
- Placement hook: where in the graph they haunt (cottage threshold, ridge lookout, flooded short path)

**Density rule:** thin graduate = short paragraph + one deed; thick graduate = Mira-class sheet (origin-like flavor from stamps, fears/keeps, hooks). Aim for prose a later player can *recognize* without a UI badge saying “this was you.”

**World role after graduation:**

- Appears as a normal character node / module fragment in the living world
- Enters the **chaos pools** (probe-giver, evidence, confront face) — not a guaranteed reunion
- Can offer gray situations *to* the new blank self when drawn
- Can be the confront beat when the dice say so — including the uncanny “character you made confronting you,” but not on every run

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

**First-run bootstrap:** until any graduate exists, authored past selves (and Mira-adjacent absence) fill the pools. After graduates accumulate, draws mix authored + graduated faces; **recency can weight up, never lock**.

**Design vow:** the graduate is not a save-game resume. You do not “load” them — you *meet* them when chaos surfaces them. Continuity is social and moral, not inventory-as-player.

---

## Chaos-style randomization (locked)

Routing is **not** a fixed questline and **not** a pure stamp→branch flowchart. It is pool draws with bias.

**What chaos decides**

| Draw | Pool | Bias (weights, not rails) |
|------|------|---------------------------|
| Next probe | Gray-situation deck | Prefer under-sampled axes; mild pull toward current lean so pressure mounts |
| Evidence beat | Traces / items / wrong greetings | Slight pull toward deeds that rhyme with stamps |
| Lead scene after answer | Consequence vignettes tagged by lead tags | Chosen stamp’s tags raise weight; other tagged scenes can still win |
| Confront face | Authored past + graduates | Recency and axis-similarity raise weight; mismatch and deep ghosts remain possible |
| Graduate haunt slot | Placement hooks | Weighted random among hooks touched this run, else global haunt list |

**What chaos does not erase**

- Player answers still **stamp** — identity crystallize and graduate sheets stay faithful to choices.
- A hard-gated beat (rare) may require a minimum stamp; chaos only rolls among *eligible* candidates.
- Within a drawn situation, the player still chooses; chaos picks the dilemma, not the answer.

**Feel goal:** each run is a different weather through the same forest. You recognize your old self when they appear, but you cannot route to them on purpose. Personality-quiz structure stays; encounter order and echo faces feel like fog, not a menu.

**Seed policy (design default):** live play uses fresh entropy each run. Optional debug seed for authoring/tests only — not a player-facing “fairness” feature.

**Anti-patterns to avoid**

- Always confronting the most recent graduate
- Stamp thresholds that collapse to one remaining path
- Shuffling text only while keeping identical beat order (false chaos)

---

## How “the story leads” (design rule)

- **Chaos lead (default):** stamps and graduate axes **reweight pools**; the next beat is a draw.
- **Soft flavor:** dominant axis may tint node prose when a beat is drawn.
- **Hard gate (sparingly):** eligibility filter before the draw (e.g. only Truth+Duty may enter the sealed-ledger pool at all).
- Avoid binary good/evil routes. Prefer **which cost you accepted** as stamp input to the next weighted draw.
- **Echo lead (cross-run):** graduates in the pool bias probes and confrontations when drawn — never guaranteed reunion.

Personality-quiz feel = repeated structure and clear stakes; story feel = consequences that *might* echo (the stranger returns — or a different stranger wearing your old vow; the flood waits — or the long path’s night does; Mira sets one fewer bowl; *someone who was you* may be on the ridge).

---

## Relationship to current ArcEngine

| Current | Forgotten self |
|---------|----------------|
| Name prompt first | Nameless wake; **earn your name** at resolve |
| Create then explore | Explore-as-create |
| Menu identity fields | Gray situations → value stamps |
| Finalize at `create_ready` | Crystallize mid/late arc |
| Mira arc = NPC reveal | Past self = authored *and* graduated confrontation |
| Traits chosen explicitly | Traits derived from axes |
| Traveler ends with the session | Quit graduates traveler into chaos pools as NPC |
| Cognee lore = authored story nodes | Graduates are natural lore appends (rich NPC text + deeds) |
| Fixed graph walk / golden path | Weighted pool draws; stamps bias, chaos picks |

Future split: `ForgottenSelf` consumes ArcEngine’s World API; engine grows stamp/chaos/graduate primitives; game owns content. Cognee may ingest graduate sheets from the game’s world store into a ForgottenSelf lore dataset (or shared stack with a distinct dataset name).

---

## Out of scope for this write-up

- Creating the `ForgottenSelf` repo or wiring a package dependency
- JSON modules, UI, quit hooks, RNG implementation, or persistence format
- Replacing Mira or deleting current creation in `arc_engine`
- Full question bank / full probe deck (only taxonomy + examples)
- Scoring “accuracy” against the forgotten self
- Multiplayer / shared-server graduate pools (design assumes single-player local world that accumulates)
- Player-facing seed entry or “fairness” rerolls

---

## What lands in the doc

[`docs/forgotten-self.md`](forgotten-self.md) will hold: premise, **packaging (game on ArcEngine)**, truth model, earn-your-name, axes, situation authoring rules, arc beats, chaos-style pool routing, quit→NPC graduation + echo confrontation, contrast with current creation, and open questions for a later prototype (when to spin the repo, weight curves, name-pressure deck, graduate thickness, Mira’s role in FS vs engine demo, probe count, graduate storage).
