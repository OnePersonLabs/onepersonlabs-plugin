# Production lab • what to try first

Research snapshot, 29 December 2026. This is a proposed comparison, not a claim of measured creative improvement. The aim is to learn which techniques let a team deliver a better experience repeatedly. Use the [interaction study](experience-design.md) and [art pipeline](art-and-rendering.md) to build the samples.

## A small experiment that can change the architecture

Start with one working activity. Give a player a field recorder, a map and three unidentified sounds. They can isolate a sound, locate it by ear or through an equivalent visual cue, label it and save a discovery. This forces the visual hierarchy, controls, copy, spatial audio, accessible alternative and environment to communicate the same idea. It also works as a native utility. A short web introduction can teach the interaction before a visitor opens the instrument.

| Comparison | Change only this variable | Question |
| --- | --- | --- |
| A | Existing best workflow, with no additional design skill | What quality does the team already achieve? |
| B | Add a brief-specific direction sheet and a rendered reference state | Does the result belong to this product and survive more than one viewport? |
| C | Add an independent task walkthrough and revise from recorded defects | Does a second agent catch consequential failures worth its time? |
| D, only for a specific gap | Add one specialist technique from the table below | Can the improvement survive a second feature or a change of platform? |

Freeze the brief, asset allowance, model, effort, tools, target device, time and number of revision opportunities. Separate results by host. Where models vary between runs, repeat the baseline once before attributing a small difference to the skill. Hide the maker and workflow when an evaluator compares builds. Reverse the presentation order for close calls. Record a tie when preference changes with order. Use the smallest sample first. Expand to another product and a game before turning a prompt into a general rule.

A [daily.dev comparison on Opus 5.6](https://daily.dev/blog/best-anti-slop-skill-opus-5-6/) reported worse detector scores for 11 of 18 interventions. That finding challenges the idea of stacking every popular skill. Its detector cannot decide whether a player finds a sound, understands a label or wants to come back. A high detector score by itself is insufficient grounds to reject an intentional direction.

## What to take from the catalogs

High means try in the first slice. Medium means introduce when the named failure is observed. Low means defer until the constraint changes. Priority describes this project.

| Priority and source | Useful mechanism | Test before keeping it |
| --- | --- | --- |
| High · [Anthropic frontend design](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md) | Ask for a distinctive direction tied to the subject. Show competing compositions using the same content. | Remove the logo, gradients and motion. Can someone still tell what activity the screen enables? |
| High · [Google DESIGN.md](https://github.com/google-labs-code/design.md/blob/main/docs/spec.md) | Pair terse rationale with semantic tokens and motion relationships. Use the project's existing tokens when present. | Change the accent, enlarge text, turn motion off and add a destructive action. Does the semantic hierarchy survive? |
| High · [OpenAI frontend builder](https://github.com/openai/plugins/blob/main/plugins/build-web-apps/skills/frontend-app-builder/SKILL.md) and the installed browser testing skills | Close the loop against an actual running surface. | Reproduce a dead control and an overflow with a trace. Check the fixed interaction with keyboard, touch and the longest realistic strings. |
| Medium · [Impeccable](https://github.com/pbakaus/impeccable) | Borrow a targeted critique of hierarchy or unclear language. | Compare a single corrective pass against the same review without the checklist. Reject cleanup that removes intentional identity or vital information. |
| Medium · [Stitch design extraction](https://github.com/google-labs-code/stitch-skills/blob/main/plugins/stitch-utilities/skills/design-md/SKILL.md) and [iteration](https://github.com/google-labs-code/stitch-skills/blob/main/plugins/stitch-utilities/skills/stitch-loop/SKILL.md) | Transfer selected design decisions and carry a concrete next-screen brief. | Verify access before invoking tools. Test a second screen with atypical content. Reject a page factory that invents a different product model per screen. |
| Medium · [Bruno Simon's source](https://github.com/brunosimon/folio-2025) and [r/ClaudeGameDev](https://www.reddit.com/r/ClaudeGameDev/) | Learn how navigation itself can be play. Build a specialist diagnostic, such as a contact timeline for sliding feet. | Verify visitors can reach their goal directly. Treat community posts as leads until the team reproduces the effect. |
| Low · install every donor, personify every discipline, create persistent services | Additional process may pay off when bottlenecks repeat. | First log a real missed dependency, contention failure or review blind spot. Make the new component earn its upkeep against a simpler comparison. |

On this machine the curated plugin inventory also contains Product Design, Game Studio, Stitch Design, Open Design, Meshy, Tripo and Sound. Discovery alone says nothing about entitlement, output rights or whether a tool works in another host. Prefer an existing project tool when it can produce the deliverable. Store the editable source, export and test evidence in common formats. A Claude or Gemini participant can critique a render or revise an event sheet without access to the generator that produced it.

## Audio direction and implementation

Start with a sound map. Assign each sound a cause, narrative purpose, priority, position, concurrency policy, replay behavior and a non-audio equivalent when it signals a decision. Study [TUNIC's audio session](https://gdcvault.com/play/1029369/The-TUNIC-Audio) as a lead for connecting sound and discovery. Use original sounds and musical material.

| Event | Sound and mix | Failure to reproduce |
| --- | --- | --- |
| Move through reeds | A continuous environmental bed, sparse one-shots and distance-filtered calls. Relate visual movement and sound to the same wind value. | Standing still exposes a loop seam. Turning the camera flips the scene or restarts a loop. |
| Sweep the receiver | Tie pitch and noise to a smoothed proximity value. Pair it with a directional visual indicator and controller feedback where available. | A jittery value repeatedly triggers the same bark. Very fast turns erase the clue. |
| Lock on | One clear transient over a briefly lowered ambient bus. Avoid masking narration. Show the matched source and action. | Repeated input makes the achievement sound twice or the confirmation precedes a failed save. |
| Save a recording | A short mechanical closure after a successful durable write. On failure, retain the take and explain how to retry. | A player hears success while the recording is missing. |
| Enter the discovered area | Add a synchronized musical layer or transition between authored sections. Preserve the playhead when intensity falls. | Switching in both directions at a boundary causes a click, silence, tempo drift or an extra downbeat. |

Keep dry one-shots, loops, multichannel recordings, stems, dialogue takes and editable session files separate from compressed deployment assets. Document tempo, meter, loop start/end in source samples, pickup, tail, loudness observations and intentional dynamic range. Render all musical layers from the same origin. An effects return that rings past the loop may need a separate tail or crossfade. Check decoded runtime audio after compression. Match comparisons by perceived level before choosing a winner.

For the browser, schedule starts against the [audio clock](https://developer.mozilla.org/en-US/docs/Web/API/AudioBufferSourceNode/start). The animation callback can request a transition while the audio engine determines its precise time. Test suspended contexts, a lost audio device and background/resume. In Godot, use [synchronized streams](https://docs.godotengine.org/en/stable/classes/class_audiostreamsynchronized.html) for parallel layers and [interactive streams](https://docs.godotengine.org/en/stable/classes/class_audiostreaminteractive.html) for transitions across sections. Limit simultaneous voices per event, protect vital cues, interrupt obsolete lines, and test both stereo and mono downmixes with dialogue, music and effects individually muted. Listen on small speakers and headphones. Keep a gameplay capture and a recording of the exact mix under review.

### Acquisition order

1. Use owned recordings, original synthesis and the existing [Sound capability](https://help.openai.com/en/articles/20001764-generating-sound-in-chatgpt-and-codex) for effects, atmospheres, speech and instrumental sketches within its limits. Do not assume that a batch of independent generations yields phase-aligned stems.
2. If a loop must adapt, arrange and edit the stems together. If the missing quality is texture, record or source a specific sound. Preserve source links, creator, license and terms for each file. Review dialogue consent separately from background asset rights.
3. For local music trials, the [ACE-Step 1.5 project](https://github.com/ACE-Step/ACE-Step-1.5) documents memory tiers. Evaluate timing, tunable structure, unwanted artifacts and rights before treating it as an alternative. Only run a generator the user has selected for that task.
4. Consider a paid library, session musician, rigging cleanup or material scan only after naming the exact deficit. Compare a licensed sample with the free baseline, check commercial use and redistribution, and quote the actual current cost before asking for approval. Never depend on a free trial for production.

## RTX 3090 workbench

Local inspection found a 24,576 MiB RTX 3090, Ollama, llama-server and FFmpeg. Ollama reports vision and tools for the installed Q4_K_M builds of gemma4:26b (18 GB on disk) and qwen3.6:latest (23 GB). There is also a smaller gemma4:e4b and local embedding models. These are inventory observations. Disk size, peak VRAM and useful context capacity are different quantities. No new model or paid account is required to start the comparison.

- Try the smaller model first for asset tagging, repeated labels and screenshot sorting. Use the larger models one at a time for critique. Give them an image, task and state without the builder's rationale. Ask for a visible defect, its location and how to reproduce it. Include a good example to measure false alarms.
- Evaluate the same known defects across models: clipped text, wrong active tab, invisible focus, lost subject in a crop, inconsistent lighting and an intentional asymmetry. Compare with DOM geometry and a human reader. Keep automated critics advisory if they cannot distinguish intent from a defect.
- Start the 3D experiment with [ComfyUI's native TRELLIS.2 and Pixal3D path](https://blog.comfy.org/p/trellis2-and-pixal3d-are-now-native). Comfy describes a replacement for compiled dependencies and an integrated PBR bake. Inspect the installed version, exact weight files and license chain before release. Do not transfer that claim to a third-party custom node. The [upstream TRELLIS.2](https://github.com/microsoft/TRELLIS.2) minimum equals the nominal GPU capacity and its verification hardware differs. Unload other heavy models, start small, capture peak allocation and wall time, and stop on repeated memory failure. Compare the export with an authored low-poly proxy in the target engine, including cleanup effort. Start with one job at a time before building a resource scheduler.
- Keep system RAM for offload, editing and preprocessing. Do not count it as VRAM. Profile a representative batch before committing to a model server. A model that needs extensive CPU offload may suit overnight tagging and still be unsuitable for interactive critique.

## Handback to the director

For each trial hand over a runnable build, the source assets, one normal and one adverse capture, tested device and input, an issue list ordered by user impact, and a decision on what to preserve. Separate implemented, observed and inferred claims. Freeze the accepted behavior before adding another donor. Record the cost in elapsed time and revisions, including human cleanup. Stop when the remaining preference is a human choice and show the competing examples.
