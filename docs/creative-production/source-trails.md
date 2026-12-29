# Research trails and competing advice

Use these leads to revisit the evidence that could change a production decision. This was a selective survey on 29 December 2026. A catalog entry establishes a lead. A source inspection establishes a possible mechanism. Neither guarantees quality on this team's work.

## Six contributions to the comparison

| Input | Most useful contribution | Where to push back |
| --- | --- | --- |
| ChatGPT research | Carry creative intent from IA and voice to rendering, audio, responsiveness and later revisions. Evaluate fidelity and interaction separately. | Do not require an entire documentation tree before a team can try one interaction. |
| Claude research | Combine existing specialist skills, exchange portable project files and score the same briefs blind before assigning roles. | Using a well-known skill by default can introduce another recognizable house style. Compare it against a strong baseline. |
| Gemini research | Build a dynamic direction per product. Bring diagnosis down to observable states, controller response, effect intensity and transitions. | The proposed GPU broker, cloud credits, role assignments and numerical rules need their own evidence. |
| Codex CLI | Evaluate the proposed core against the best already available stack. Pay attention to whether users can find the right skill by name. | A long capability list does not establish discoverability. Include near-miss prompts. |
| Claude Code | A new production tool earns its keep when it helps the team observe, compare or repair a real defect. Keep the second review independent. | Static screenshots omit timing, behavior, sound and how the system responds to interruption. |
| Antigravity CLI | Compare rendering backends and native ComfyUI tooling. Turn the most useful rules into observable checks. | A fixed GPU headroom or draw-call threshold cannot stand in for measurements on the target device. |

The three chat reports are prior research. They did not vote. The CLI participants produced initial reports independently, then received peer work alongside two full prior reports and an attributed digest of the Gemini report. Versions, subscription benefits, benchmarks and licensing statements in the raw material need a fresh check before adoption.

## Catalog shortlist

| Source surface | Inspect first | Practical decision |
| --- | --- | --- |
| OpenAI | [Product Design](https://github.com/openai/plugins/tree/main/plugins/product-design), [Build Web Apps](https://github.com/openai/plugins/tree/main/plugins/build-web-apps), [Game Studio](https://github.com/openai/plugins/tree/main/plugins/game-studio), [Creative Production](https://github.com/openai/plugins/tree/main/plugins/creative-production) and [ChatGPT plugins](https://chatgpt.com/plugins) | Map existing critique, prototyping, asset production and playtesting routes. Reuse whichever can demonstrate the result in the active host. |
| Anthropic | [Design](https://github.com/anthropics/knowledge-work-plugins/tree/main/design), [frontend design](https://claude.com/marketplace/plugins/frontend-design), [Figma](https://claude.com/marketplace/plugins/figma), [Unity](https://claude.com/marketplace/plugins/unity) | Preserve the difference between product research, visual direction and engine-specific implementation. Select Figma or Unity integrations when the project has those files. |
| Google | [Antigravity marketplace](https://antigravity.google/docs/marketplace/), [Gemini extensions](https://geminicli.com/extensions/), [Stitch skills](https://github.com/google-labs-code/stitch-skills) | Learn from design extraction and implementation handoff. Require host capability checks. A Gemini chat entitlement, an Antigravity tool and an API key are different routes. |
| Independent | [Impeccable](https://github.com/pbakaus/impeccable), [game development skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills), [Three.js directory](https://github.com/AxiomeCG/awesome-threejs), [skills.sh](https://skills.sh/) | Follow each lead to its implementation. Favor a technique that fixes an observed defect. Reject claims based on install count alone. |

## Community findings worth reproducing

- **Lighting and reading.** Bruno Simon's [portfolio devlog at 13:13](https://www.youtube.com/watch?v=HVw4S3o4KSo&t=793s) describes reducing the influence of scene lighting on opened project content while retaining some environmental shading. Test a bright and dark time of day, a colorful image, a low-contrast caption and a moving camera. Check whether the work still belongs in the scene when the user reads it. Compare against a flat accessible view.
- **Selection cost and accuracy.** In the [same devlog around 15:00](https://www.youtube.com/watch?v=HVw4S3o4KSo&t=900s), Simon describes testing simple volumes instead of intersecting every triangle. Inspect [the project source](https://github.com/brunosimon/folio-2025). Measure input latency on a modest phone. Then test adjacent objects, occlusion and negative space. Use a coarse pass followed by a precise test where the simple volume selects the wrong object. These observations come from the English captions, not a visual benchmark.
- **Diagnose motion instead of issuing another vague animation prompt.** A [footfall diagnostic](https://www.reddit.com/r/ClaudeGameDev/comments/1ysg5ks/build_more_ambitious_tooling_into_your/) suggests inspecting stance, swing and contact over time. Mark a planted point in world space and overlay its path across frames. If it slides, separate animation speed, root motion, bone constraints and terrain sampling before tuning.
- **Let the artist define the pipeline.** A [layered vector workflow](https://www.reddit.com/r/ClaudeGameDev/comments/1xucsbl/what_do_we_think_of_the_interactions/) suggests preserving named editable layers such as ink, fill and highlight. Ask the artist to change a shape after the first export. Track whether the in-engine result can be rebuilt without hand-editing generated data.
- **Give environmental effects a common cause.** A [rendering demonstration](https://www.reddit.com/r/ClaudeGameDev/comments/1yw57as/technical_demo_opus_rendering_fur_water_cloth/) suggests checking cloth, vegetation, hair and particles under the same wind change. Compare a shared wind signal with independent animation clocks. Keep different inertias. Identical motion on every object makes the world look mechanical.
- **Weak evidence.** Searches of [X](https://x.com/bruno_simon/highlights) exposed limited public text. No design choice depends on an inaccessible post. The [TUNIC video](https://www.youtube.com/watch?v=sCIK78OHrIY) did not yield a usable transcript in this pass. Use the [GDC record](https://gdcvault.com/play/1029369/The-TUNIC-Audio) as a discovery lead. Do not attribute a detailed audio technique to the speaker without checking the talk.

For asset- and model-specific trials see the [production lab](production-lab.md). Record one source revision, one example and one falsifying case for every adopted mechanism. Keep unused leads here so they do not consume the production agent's instruction budget.
