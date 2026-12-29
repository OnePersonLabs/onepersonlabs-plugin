# Experience design for web, native apps and games

Research handoff, 29 December 2026. Use this when a team has a brief and a target device but has yet to choose a visual direction or interaction model. The examples below come from maker accounts, product notes and award records. The exercises and acceptance criteria are proposals. I reviewed published material and did not run the products or test audience reactions.

## Build one complete encounter first

Ask the person commissioning the work to name a moment worth remembering and a task someone must finish under pressure. For a field-recording archive, those might be hearing a city change as dawn breaks and finding yesterday's recording before a train leaves. Give both moments the same subject, vocabulary and visual identity. Give them different amounts of time.

Build two alternatives around the same content and constraints. One might let the listener explore the city by dragging a moving line of sunlight across a map. The other might arrange recordings in a chronological strip with a hand-drawn skyline. In both, let someone find a named recording, inspect it, save a selection, leave and recover it. Include a failed save. Review the actual transitions at phone size and on the intended desktop or game device.

Ask a fresh participant to find the recording without coaching. Later ask what they remember about the experience. If the map wins on recall and the strip wins on retrieval, test a single shared selection with two entrances. If the map obscures the time or costs too much on the weakest device, keep the moving light as a brief, optional preview. Test the revised design against the original strip before expanding it.

## What to borrow from outstanding work

The [CSS Design Awards 2025 results](https://www.cssdesignawards.com/blog/2025-website-of-the-year-winners/430/) name Daybreak Studio's Dropbox Brand the overall and UX winner and Exat Typeface the UI winner. The judges also ranked The Symphony of Vines and Bruno's Portfolio in the top five. Use those distinctions to choose different questions for a study. A jury score cannot establish whether a customer completes a task or whether a design works on a particular device.

- **Bruno Simon's portfolio.** Driving turns a list of projects into a place visitors can explore. The author also publishes an HTML portfolio. Borrow the correspondence between a physical journey and a body of work. Give a visitor with a specific destination a direct route. Check whether the two routes expose the same essential information and contact options. The existence of the HTML page alone says nothing about discoverability or accessibility. [Interactive portfolio](https://bruno-simon.com/) · [HTML portfolio](https://bruno-simon.com/html/)
- **The Symphony of Vines, Unseen Studio.** The team framed abstract sequences with recognizable places and built a live camera preview inside its scene editor. This let the artist work from a second viewpoint while seeing the audience's shot. Give the art director a way to adjust framing against real content. Check each cut for a recognizable landmark and a readable subject. Test the closing shot with a reduced scene budget before committing to the opening spectacle. [Production notes](https://unread.unseen.co/the-symphony-of-vines-dev-insights-c284cc4e8aa0)
- **Linear's 2026 refresh.** The team reduced the visual weight of the sidebar and desktop tabs, then used an agent-built palette editor to experiment inside the running product. Give an agent a bounded task to expose theme roles in a development preview. Compare a busy work view, a blank one and one with several warnings. Keep enough contrast to find the current location and the next action. [Design team's account](https://linear.app/now/behind-the-latest-design-refresh)
- **Nova for Mac.** Panic exposes build, run and clean tasks through both toolbar buttons and keyboard shortcuts. Pair an obvious first-use action with a quick repeat path. Invoke both during an active job and check that they honor the same availability, cancellation and result rules. [Panic's product tour](https://nova.app/)
- **Crouton.** Devin Davies puts the current step, quantities, conversions and timers together while someone cooks. Design around the physical activity outside the screen. A recorder's next step might need the remaining storage and input level beside the record button. Interrupt the user, then see whether they can resume with one glance. [Developer interview](https://developer.apple.com/news/?id=9x75y43e)
- **Rytmos.** Drawing a route solves a puzzle and each completed level adds to a growing composition. Let a player hear or see a lasting consequence of mastery. Make it possible to identify the contribution with sound muted or from a later save. [Apple Design Awards 2024](https://developer.apple.com/design/awards/2024/)
- **Hades.** Supergiant added a way to inspect an Olympian's available boons from both the Codex and the moment of choice. Its update notes also document controller navigation refinements and decorative themes. Put knowledge at the point of commitment. Check that closing the reference restores the exact choice and that a theme change preserves the meaning of every indicator. [Supergiant's update history](https://www.supergiantgames.com/blog/hades-updates/)
- **The Last of Us Part II.** Accessibility presets configure multiple options together. The team also documented camera comfort and navigation assistance. Offer a useful starting configuration and let players adjust individual settings. Show which values will change before applying it. Test that a custom override survives a restart. The search excerpt was available, but the full article failed to open during this review. [PlayStation feature announcement](https://blog.playstation.com/2020/06/09/the-last-of-us-part-ii-accessibility-features-detailed/)

**Awwwards coverage limit.** The live gallery was inaccessible. Its published mobile guidance surfaced in search, including visible search and support for swiping through images. Inspect both on a narrow device and provide buttons for people who cannot swipe. Treat this as historical guidance and use current measurements for performance decisions. [Awwwards mobile guidance](https://www.awwwards.com/mobile-excellence-guidelines.pdf#page=1) · [Web Vitals](https://web.dev/articles/vitals)

## Give the whole product a recognizable face

Start with a visual proposition that can survive a change of screen. For the archive, imagine a field notebook whose ruled lines become sound waves. Use a dark ink silhouette for the city, a slender copper stroke for the current time and broad, quiet margins around the listening area. Give location names a generous editorial face. Use compact, aligned numerals for time and duration. Reserve the most intricate illustration for the moment a listener discovers a place.

Make a contact sheet from the same real data in three treatments. Change the silhouette, rhythm and relationship between type and imagery. Keep the actions and words fixed. Include a cover, a crowded list, a narrow detail view, an error and a quiet return visit. Ask the art director to point to one choice that makes the work recognizable without a logo. If the answer is a color, test the same sheet in grayscale. If the identity disappears, work on composition or typography before adding effects.

Define the style system from the chosen sheet.

| Layer | What the team decides | What to inspect |
| --- | --- | --- |
| Composition | Reading order, dominant subject, alignment, useful negative space, crop and density | At thumbnail size, does the subject win? At full size, can someone scan a dense list? |
| Type and imagery | Display and reading faces, numeric alignment, fallback fonts, icon stroke and illustration rules | Compare a long translated title, missing font and unfamiliar icon. Check that an icon retains a readable label where needed. |
| Palette | Base swatches mapped to roles such as canvas, reading ink, selection, focus, warning and disabled text | Inspect every foreground against its actual background, including a moving scene and a selected row under focus. |
| Components | Anatomy, content slots, hit area, interaction, accessible name and state transitions | Show two instances with different content. Check hover, focus, press, loading, selected, disabled and failure in combination. |
| Motion and sound | Which event starts each cue, what it communicates, when it stops and the quiet alternative | Repeat the action rapidly, interrupt it halfway, mute audio and enable reduced motion. |

Keep light, dark, high contrast, density and reduced motion independently adjustable. Use semantic roles in components so a change to a decorative theme cannot silently change what a warning means. Use a second cue such as an outline plus a label for the current selection. When two tools need to exchange values, test one role through both tools and back before adopting a shared token format. The [Design Tokens Community Group resolver](https://www.designtokens.org/tr/2025.10/resolver/) describes resolving tokens in different contexts. It is a community specification, with tool support to verify separately.

## Design paths through the product

Inventory the objects people recognize, the decisions they make and the places where a mistake costs them work. Sort sample destinations with representative users. Ask them to find one item using only the proposed labels. A useful first map for the archive is **Explore**, **Recordings** and **Saved clips**. A recording can appear in several places. Its identity and saved status must agree across them.

Draw paths for first use, repeat use, a direct link, an interruption and a return after a change. For every transition name its trigger, what changes, where focus lands, what Back does and what survives closing the app. Include the empty library, no matching results, missing permission, unavailable media, stale data and an interrupted operation. Give every recoverable state a next action.

- **Web.** Give destinations stable links and preserve search, selection and scroll position on return. Use ordinary links for site navigation and disclosure buttons for expandable groups. Reserve application menu behavior for a genuine command menu. Test keyboard traversal, Escape, refresh, direct entry and the browser's Back button. [W3C navigation example](https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/examples/disclosure-navigation/)
- **Desktop.** Keep frequent actions near the work. Put broader commands in the platform's menu structure, with shortcuts where useful. Scope contextual actions to the object under the pointer or keyboard focus. Try a second window, a narrow window, a shortcut while typing and an open menu after the selection disappears. [Windows menus](https://learn.microsoft.com/en-us/windows/apps/develop/ui/controls/menus) · [GNOME menus](https://developer.gnome.org/hig/patterns/controls/menus.html)
- **Mobile.** Keep primary destinations reachable when the keyboard is open and preserve selection when the layout changes. Android's adaptive navigation offers a bottom bar in compact windows and a rail in expanded ones. Check split screen, rotation, large text, system Back and a one-handed path. Ask for device access when the person invokes the feature that needs it. [Android adaptive navigation](https://developer.android.com/develop/ui/compose/layouts/adaptive/build-adaptive-navigation)
- **Games.** Draw the route from launch through settings, play, pause, inventory, a choice, failure and resume. Include a way to change accessibility settings before demanding input. Specify initial focus, directional neighbors, wrapping and the return target for each overlay. Test a disconnected controller, remapped confirm and cancel, switching input devices mid-menu and closing a panel while a button is held. In a live multiplayer session, state whether the world keeps running.

For a player, a diegetic control can make a place feel real. A battered radio dial might tune a signal beautifully. Give it an immediate, readable frequency and a precise adjustment path. Judge it in the busiest encounter, at couch distance and with the camera facing away from the prop. If crucial information disappears, surface it in the HUD too.

## Worked example with real state boundaries

Design exercise. A listener selects 12 seconds of **Harbor at dawn**. The app can store a clip locally and publish it later through a separate action. A local commit survives restart. A remote request can finish after the connection drops. An operation identifier allows the app to check its result without publishing twice.

Use the waveform as the central image. A copper bracket marks the selection. Put its start and end fields below it for precise editing without dragging. Bind the list, map and detail view to one recording identity. Give the listener a clear way back to the original results and keep the clip in the same place when the side panel becomes a full-screen view.

| Situation | Visible words and actions | Behavior to demonstrate |
| --- | --- | --- |
| No recordings yet | “Record your first sound” · “Start recording” | Ask for microphone permission only on action. If declined, explain how to enable it on that platform. |
| Search finds nothing | “No recordings match ‘harbor’.” · “Clear search” | Keep the query editable. Clearing it restores the previous list. |
| Selection exceeds the limit | “Choose up to 30 seconds.” · “Trim to 30 seconds” | Keep the original range until the user accepts the change. Keep the limit beside the fields. |
| Valid selection | “Harbor at dawn · 12 seconds” · “Save clip” | Preview the exact range. A second activation during a write cannot create a duplicate. |
| Local write in progress | “Saving clip…” | Keep the selected range visible. Announce the change without moving focus. |
| Local write fails | “Couldn’t save the clip. Your selection is still here.” · “Try again” | Use this wording only while the range is retained. If storage is full, name that cause and give a way to free space. |
| Local commit confirmed | “Saved on this device” · “View clip” · “Publish…” | Reopen after restart and verify the range. A local save grants no publication permission. |
| Audience choice | “Publish Harbor at dawn?” · “Anyone with the link can listen.” · “Publish clip” · “Cancel” | Name the actual audience. Cancel returns to the clip with focus on the original trigger. |
| Remote result unknown | “Checking whether your clip was published…” · “Check status” | Reconcile the original operation. Do not offer a fresh publish while its result is unknown. |
| Publication confirmed | “Published” · “Copy link” | Only show the link after the service confirms publication. Test the link as a permitted listener. |

For a game adaptation, make the same waveform a clue the player can pin to a case board. Use “Pin to case” and “View case” for a reversible choice. If transmitting the signal spends the last battery charge, show “Transmit signal” beside “Uses your last charge.” Let the character say “One spark left.” Keep the consequence explicit in the control. Test whether a player can predict the cost before committing and can tell whether their decision took effect after a reload.

Give the writer the real screen, the event that produces each message and the actions actually available. Ask for a short label and a longer explanation only where a decision warrants it. Read the words with the artwork hidden, then with the full scene and sound. An agent can flag inconsistent nouns and unsupported promises. A customer or player must judge tone, timing and clarity.

## Direct motion as part of the interaction

For each action, sketch the before image, the point where the change becomes clear and the settled image. Decide what should remain stationary. When a clip opens, the waveform can expand from its row while the title stays anchored. Start with a 160 ms expansion and a 90 ms selection cue as trial values. Let the user reverse direction immediately. A long operation needs progress tied to work or an indeterminate indicator, never a theatrical completion before the result arrives.

Check the same event at normal speed, slowed down, on the weakest supported device and with reduced motion. A still outline and a persistent title can carry the same information as a moving camera. Pause decorative loops when hidden. Suppress repeated celebration for frequent actions. Keep errors and critical outcomes legible after the motion finishes. [Chrome animation inspection](https://developer.chrome.com/docs/devtools/css/animations) · [Reduced motion preferences](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/prefers-reduced-motion)

## Pilot and sign-off

**High value.** Start with the complete encounter, two visual directions and a review on the target device. Use the existing runtime for a working slice. Use [Penpot](https://penpot.app/) for an open-source layout and interaction study if the team needs one. Use a local fixture with deterministic content, delays and failures. Give the agent a way to switch cases without changing real data. Compare the two directions under the same conditions.

**Medium value.** After the team chooses a direction, expose the palette, spacing, type and motion controls in a development preview. Capture the chosen values in the project's own style system. Compare the same scene across themes. Keep the tool if designers can make a meaningful change and see its consequences in less time than editing and rebuilding.

**Low value until proven.** Delay a general-purpose design editor, an automatic beauty score and a universal component library. A second product or platform should demonstrate a repeated need before the team abstracts it. A one-off signature scene can remain a local composition.

Run a focused review with the following evidence.

| Reviewer | Exercise | Reason to revise |
| --- | --- | --- |
| Art director | Compare unlabeled contact sheets and a normal-speed recording of the whole journey. Identify the signature idea and the emotional peak. | The opening looks distinctive but the working screens could belong to any product. |
| Customer or player | Find a named item, explain the next action, recover from an interruption and return later. Record mistakes, hesitation and requests for help. | The participant needs coaching, predicts the wrong consequence or loses their place. |
| Accessibility reviewer | Complete the path using keyboard or controller, screen reader where supported, enlarged text, reduced motion and muted sound. Check focus, reading order and escape routes. | A gesture, color, motion or sound is the only way to operate a control or understand the outcome. |
| Engineer | Exercise double activation, a late response, a failed write, restart, resize and input switching. Compare durable state with the visible claim. | Duplicate effects, lost edits, stale feedback or missing focus. |
| Performance reviewer | Record cold launch, first interaction and repeated navigation on the weakest target. Inspect frame pacing and input delay during the peak scene. | A visible hitch, delayed control or degraded fallback hides the task or its result. |

For web work, use [WCAG 2.2](https://www.w3.org/TR/WCAG22/) as the accessibility reference. Check AA text contrast of 4.5:1 for ordinary text and 3:1 for large text, the 24 CSS pixel minimum target criterion with its exceptions, and whether author-created overlays completely hide keyboard focus. These checks cover only part of conformance. For web field performance, assess LCP, INP and CLS at the 75th percentile separately for mobile and desktop. A lab run identifies faults but cannot establish that field result. [Web Vitals](https://web.dev/articles/vitals)

Send the decision owner the two alternatives, a playable path, the chosen direction, the observed failures and any unresolved device or audience coverage. Record the exact build and content used for approval. Ask the owner to sign off on the experience and name any accepted trade-off. Reopen the affected decision if later work breaks the signature moment, the task path or an accessibility alternative.
