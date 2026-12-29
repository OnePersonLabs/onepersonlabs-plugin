# Audit a rendered interface

Use the user's chosen browser and the project's available tools. Limit the
review to the requested screen or path. For a single state, inspect that
state. For a flow, follow the user's task through each consequential action.

## Match evidence to the step

Number the steps. Record the action, expected result and observed state.
Inspect the rendered frame before citing it. Check the actual content against
the intended step, even when the app reports readiness. Reject stale, blank,
cropped or wrong-state frames. Recapture after the expected change. Keep a
loading or blocked frame only as evidence of that condition. If the target
state remains unavailable, report where the path stopped.

## Check access where it matters

- When an accessibility scanner is available, run it on the relevant state.
  Inspect each reported element in context. Record the rule, affected control
  and observed consequence. Check uncertain results manually.
- Compare the visible sequence with the accessibility tree and keyboard order.
  Check names, roles and states against what the controls show and do. If only
  the DOM is available, identify that limit. Flag order differences that change
  meaning or impede the task.
- Use Tab and Shift+Tab. Track the focused element and visible indicator at
  each transition. Check that ordinary controls allow keyboard exit. For a
  modal, check entry, containment in both directions, keyboard dismissal and
  return to the opener or the next logical control. Distinguish browser focus
  from focus on a background control.

## Report and recheck

For each finding, cite the step, state, element and evidence. Explain the user
impact and give a concrete repair. Link the inspected frame or identify the
observed key sequence. State which checks were unavailable. A screenshot or
automated scan alone cannot establish accessibility compliance.

After a repair, repeat the affected action and the next transition. Confirm the
result with the same evidence that exposed the problem.
