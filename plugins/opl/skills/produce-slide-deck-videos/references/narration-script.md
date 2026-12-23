# Storyboard and script format

Start with a numbered inventory of the **actual** slides: source title, what a viewer already knows by this point, one takeaway, its visual evidence, notes worth retaining, and the plausible wrong reading. Keep an anchor such as the same room, object, or sample quantity across the transition when the deck provides one. If a line depends on a later page, introduce its prerequisite first or move the explanation. Explain a change with its cause, not a general promise of benefits. Preserve all relevant qualifications without carrying private presenter directions into the voice track.

## Deliverable contract

Use one H1 for the **video title**. Use one H2 per source slide: `## Slide 3: Exact source title`. Preserve source order and numbering, including deliberate skips: an omitted slide still gets an H2 with an unspoken note giving the reason unless the user requests a cut-only script. Use a descriptive title marked as supplied by the editor for an untitled slide. A slide can have multiple beats. Use two separate, consecutive fences per beat: `cue` containing valid JSON, then `spoken` containing only words for the narrator. Only the contents of `spoken` fences may reach TTS. An empty spoken fence explicitly denotes silence. Headings, metadata, pronunciation hints and private directions never enter speech or captions.

~~~markdown
# The exhibit that visitors will see

## Slide 2: Two labels, one exhibit

```cue
{"id":"s02-b01","focus":"title, then ticket 17 at left","on_words":"entry seventeen","picture":"hold the title; reveal the ticket on its printed number","delivery":"conversational; stress seventeen","pause_after_ms":350,"pronounce":{}}
```
```spoken
This ticket points to entry seventeen. The catalog beside it says nineteen.
```

```cue
{"id":"s02-b02","focus":"numbers 17 and 19, then the unchanged public label","on_words":"stay where it is","picture":"hold both numbers, then highlight the public exhibit label","delivery":"short pause before the consequence","pause_after_ms":500,"pronounce":{}}
```
```spoken
That mismatch tells the curator to stop. The label visitors see should stay where it is.
```
~~~

Use stable beat IDs for redubs and alignment. Make the `on_words` anchor verbatim in the paired speech (or null for a silent hold). Distinguish the **existing** visible element from a **proposed** highlight or reveal. Keep the title visible on entry; orient by meaning rather than reading it ceremonially. Suggested pauses are editing instructions, not measured timestamps. When absolute timecodes exist, mark them as measured or estimated. Specify pronunciation only for genuinely ambiguous terms. Place source or uncertainty notes outside spoken fences; mark private notes in a separate working document if the script will be shared.

**Format check:** match H2s to the approved source inventory; validate every cue as JSON; require unique IDs, paired cues/speech, valid word anchors, no dangling cues and no directions in spoken copy. Extract only the spoken blocks and read them consecutively. Both the voice-only story and the slide-specific guided path must make sense.
