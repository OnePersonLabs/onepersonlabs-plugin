# A creative studio for coding agents

**Design handoff • 29 December 2026**

The first thing to build is a test of creative continuity. Give one agent a working scene. Give another a performance problem to solve. If it speeds up the scene by removing the visual cue that tells a player when to act, the team has shipped a regression. The plugin should make that mistake visible before the revision reaches the player.

Start with a small pilot in OPL. Keep the creative workflows portable across Codex, Claude Code, Antigravity, Gemini and local models. A separate public package can follow when it serves a real distribution or dependency need. This is a proposed design. No creative plugin, game or asset pipeline has been built or benchmarked.

## Start here

| If you own… | Read | Bring to the first review |
| --- | --- | --- |
| Creative direction and product | [Experience design](experience-design.md) | Two distinct compositions of the same real activity. Show one ordinary state and one interruption. |
| Engineering and design systems | [Production lab](production-lab.md) | A runnable comparison using existing tools, with a baseline the new workflow could reasonably lose to. |
| Art and real-time effects | [Art and rendering](art-and-rendering.md) | One playable shot, source assets, export settings and a capture showing how motion responds to input. |
| Sound | [Audio and local production](production-lab.md#audio-direction-and-implementation) | One event heard in the actual mix and understood with sound off. |
| Research and integration | [Source trails](source-trails.md) and [original research brief](brief.md) | The mechanism to try, why it could fail, and what existing behavior must survive. |

## Proposed skill surface

| Entry point | It owns | First proof |
| --- | --- | --- |
| `creative-direction` | Audience, real activity, visual thesis, references, alternatives and approved relationships | The same activity remains recognizable after the identifying branding is hidden. |
| `product-ux-and-copy` | Journeys, navigation, content, component states, recovery, motion, accessibility and platform-specific conventions | A failed export tells the truth about the saved work, offers a useful recovery action and returns focus to the right place. |
| `game-design-and-playtest` | Decisions, teaching, rules, camera, control feel, progression, failure and retry | A new player can diagnose a failure and improve on the next attempt. |
| `art-and-3d-assets` | Editable artwork, sprites, illustration, materials, modeling, deformation, rigs, animation and export | A changed silhouette or joint survives another export without manual repair downstream. |
| `realtime-3d-and-shaders` | Rendering, interaction, simulation, shader effects, splats, profiling and device tiers | The cheaper tier preserves the same essential signal under camera movement. |
| `sound-and-music` | Sonic identity, cue priority, adaptive score, dialogue, playback and listening | A transition survives rapid reversal without a gap, a doubled transient or a masked cue. |

Use one review method across all six. The builder supplies reproducible inputs. A fresh reviewer first experiences the task without an explanation of why it should work. Then reveal the design intent and compare actual behavior with what had to survive. Preserve strengths as explicitly as defects. Human judgment determines the desired direction and whether a tradeoff is worth taking.

A single wording change can go straight to the writer. A scene with a broken foot contact needs an animation inspection. Neither requires six agents, six documents or a recurring service.

## One example of creative continuity

A storm observatory loses power. The relay heats up, the lamp starts skipping beats, the switch begins to vibrate and an electrical pulse cuts through the rain. The player can reroute power before the receiver goes dark.

**Protect the relationship.** The warning must arrive while there is still time to act. The player must locate the affected circuit without relying on color, hearing or camera shake. The panel, animation, audio and input window all read the same game state.

**Give the next agent a hard assignment.** Reduce GPU work on a slower device. It can replace volumetric light, condense particles or reduce reflection updates. It must preserve the lamp's rhythm, the warning window, readable switch labels and the recovery action. Compare matched recordings at the same simulation time. Test muted audio, reduced motion, fast repeated input and the route back from failure.

**What the team hands over.** Include the playable state, controls, relevant source locations, an ordinary capture, an adverse capture, the protected relationship, a known weakness and one next assignment. Reuse the project's current design, issue and asset records. Introduce another file only if it supplies missing information.

## Decision sequence

1. Compare a concise guide plus the strongest existing workflow with the proposed six-skill approach. Include a simple change that should avoid the whole process. If the guide is sufficient, keep it.
2. Use three briefs. A native take manager must retain a comparison after interruption. A weather field guide must preserve the connection between a phenomenon and its explanation as loading gets faster. The observatory must keep its coordinated warning as effects get cheaper.
3. Give the second assignment to a fresh agent. Match source material, device, time, model and revision budget. Compare the results blind and reverse the presentation order when close. Record unresolved preferences honestly.
4. The proposed adoption bar is preference on at least two of three briefs, no critical regression and retention of the protected relationships. A tie needs a demonstrated handoff benefit. Drop any mechanism that adds more review time than the defects it prevents.
5. Expand specialist tooling only where a trial exposes a gap. Benchmark the locally available models before buying hardware or services. Reserve spending decisions for actual shortfalls in 3D, materials or audio.

## Prompt for a team reviewing the proposal

```text
Read the creative studio handoff and the panel's complete proposal.
Use the current product and the available tools as the baseline.
Choose one real task and identify the relationship a later revision
must preserve. Show the cheapest comparison that could prove the new
workflow unnecessary. Assign one owner for integration. Keep competing
directions independent until the first review. Show what the player or
customer will actually do, see, read and hear. Name assumptions that need
a device, a human or a license check. Return the pilot design for sign-off.
Do not install tools, purchase services or implement yet.
```
