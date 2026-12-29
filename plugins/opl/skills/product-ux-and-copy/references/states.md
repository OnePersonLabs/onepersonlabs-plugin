# Design across states and surfaces

## Turn an action into a contract

Follow one object across entry, edit, commit, exit and return. Track identity,
selection, pending work, focus, scroll or playhead, and what is durable.
Inspect only relevant transitions. Try a slow response after navigation,
repeated input, cancellation, expired access, partial success, offline
restart or a conflicting edit. Decide which result can still update the view.

| A recording session | What the person sees | What must be true |
| --- | --- | --- |
| Comparing two takes | Both take names, active source and playhead | Audition switches the source without losing the comparison. |
| Local save succeeds while upload fails | “Saved on this device. Upload failed.” and “Retry upload” | The draft survives a relaunch. Retry sends the same revision once. |
| The second take disappears | Name the missing take and offer “Choose another take” | The first take and its notes remain. Never silently substitute another recording. |

Use a different term when the consequence changes. “Remove from set” and
“Delete recording” cannot share a vague confirmation. For empty states,
distinguish no data, filtered results, unavailable data and denied access.
Show the action that can resolve the actual condition.

## Derive a system from two different screens

Use the same semantic roles on a quiet screen and a dense one. Map type
roles, spacing, color, materials and elevation to meaning. Show how a
component behaves when idle, focused, selected, unavailable, pending or
invalid. Specify accessible name, value, action, focus return, long text
and compact behavior. Keep local exceptions when they express the product.

Choose a characteristic visual move from the activity, such as aligning
annotations to the waveform they describe. Test the relationship when
columns collapse, text expands, themes change or color disappears. A
generic card grid can obscure sequence, comparisons or spatial meaning.

Animate a change of state with a clear origin and destination. Define what
happens on rapid reversal. Preserve meaning with motion reduced. Use static
labels or position when motion would otherwise carry the only explanation.

## Observe the delivered surface

- **Web.** Start from a deep link. Exercise back, forward, refresh and
  interrupted loading. Check narrow layout, zoom, touch, keyboard order,
  focus visibility and the accessibility tree. Confirm hydration preserves
  selections and the active explanation.
- **Native.** Launch the built app. Check platform back or escape, menus,
  shortcuts, assistive names and actions, text scaling, window resizing,
  suspend and resume. Close the process with disposable data, reopen and
  verify the exact objects and working position. Distinguish an in-memory
  preview from durable recovery.
- **Across both.** Test at least one credible adverse state. Use real
  strings, units, long names and the supported writing directions. Trace
  what the person can see, what assistive technology can reach and what
  the next action actually changes. Report emulation separately from
  physical-device or assistive-technology use.
