---
name: produce-slide-deck-videos
description: Turn a slide deck, ordered images, or source material into a concise speaker-ready narration script with unspoken visual cues or a synchronized narrated slide video. Use for script editing, voice, cue timing and finishing; delegate new visual design when needed, not merely reading text aloud.
---

# Produce narrated slide explainers

Make the slides and the voice explain the same thing at the same time. This skill owns narration, speech, cue timing and video; the visual-explainer skill owns visual design and the deck's presenter notes. Honor the requested endpoint: **script only**, **voice audition**, **rough cut**, or **finished video**. Never start synthesis for a script-only request. Do not alter or share the source deck unless authorized.

**Choose the input route before production.**

- **Existing deck:** preserve its pages and order; use the accompanying presenter notes (the visual-explainer skill's default output) as editorial source, not a word-for-word transcript. Screen every claim against the actual visuals and other supplied material. Existing decks without notes are also usable.
- **Ordered image list:** treat the exact supplied images as slides in the order listed, not a filename sort. Map any source material (notes, documents, text, transcript or other evidence) to those images even if it is not already slide-aligned; images alone are sufficient for narration of their visible, supported content. Do not invoke the deck skill, redesign, substitute, or reorder these slides unless the user explicitly asks.
- **Source material without usable slide visuals:** when creating a new visual deck is necessary for the requested video, invoke [$opl:produce-visual-explainers](../produce-visual-explainers/SKILL.md) for the illustrations/deck and presenter notes. Feed those outputs into this workflow. Do not reproduce its visual design process here.
- **Accepted narration:** follow the resume path below rather than regenerating the script.

**Resume and scope.** When the user supplies an accepted narration script or prior production artifact, identify the next unfinished phase and requested slide range. Reuse the accepted work; do not re-author or reopen review unless requested or a real mismatch prevents the next phase. For a video from an accepted script, validate the selected pages, cue/spoken pairs and source version, then go straight to step 5. Honor inclusive slide numbers from the source deck or supplied image order (not renumbered output pages), and exclude all others from speech, picture and captions. A confirmation to resume an existing cut is not a new authorization to involve other providers.

1. **Prepare the source.** Open the selected visuals and all authorized editorial inputs. Inventory the exact slides in supplied order and map source material to visible anchors; distinguish factual content from presenter directions, private asides and references. Confirm audience, purpose, delivery language and time constraint. Mark unsupported or uncertain interpretations rather than filling gaps by invention.
2. **Cue the existing eye path.** For each slide, orient the viewer at its title or first recognizable visual anchor. Lead from a recognizable object, through its most useful relationship or change, to the takeaway. Choose the best reading path for *this* diagram. Let the viewer find a thing before explaining what changes. Do not narrate coordinates or repeat every heading. Use [storyboard and script format](references/narration-script.md).
3. **Write and edit.** Draft words that can be spoken without stagecraft; attach each beat to a precise visible anchor and cut anything that does not help the intended inference. Use the [independent review and value-per-word passes](references/editing.md). When writing or revising a script, apply the [shared optional CLI review procedure](../produce-visual-explainers/references/provider-review.md); use an existing explicit choice rather than asking again. Do not send materials just because another CLI is installed.
4. **Screen the script.** Read the spoken segments aloud or silently at speaking pace against the actual slide order. Check coverage, transitions, pronunciation, and separation of spoken copy from unspoken directions. Deliver the requested Markdown with the deck's slide numbers and titles. **Stop here for script only.**
5. **Produce and finish when requested.** Audition voices and direction on a difficult passage; time the video to the approved or selected recording, not rough word counts. See [voice, picture and final QA](references/production.md). Deliver only requested artifacts. Say whether you inspected the script against rendered slides, heard the audio, and watched the final export.

If narration reveals a visual misread that cannot be repaired without changing a supplied page, report the suggested slide edit separately. Invoke the visual-explainer skill for that revision only when authorized.
