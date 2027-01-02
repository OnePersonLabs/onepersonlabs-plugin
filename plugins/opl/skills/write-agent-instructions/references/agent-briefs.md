# Agent-to-agent briefs and CLI dispatch prompts

Use this reference for parent-to-subagent prompts, peer agent messages, and
out-of-process CLI agent launch prompts (`codex exec`, `claude -p`, headless
workers). Session-to-session continuation documents belong in `$opl:handoff`.

## Fresh-context assumption

Never assume an un-forked subagent or out-of-process CLI process can see parent
chat history, implicit constraints, or prior tool results. Include every item
needed to finish the assignment cleanly in one self-contained brief:

1. **Objective and finish condition:** State the exact deliverable and how the
   worker knows it is done.
2. **Authority and scope:** Name owned paths, read-only vs. single-writer
   boundaries, and forbidden mutations (for example no push, no global config
   edits, no edits outside assigned files).
3. **Pass-through anchors:** Inline verbatim identifiers, error strings, exact
   paths, relevant line-numbered snippets, and non-negotiable constraints. Link
   large files instead of pasting them when the worker has filesystem access.
4. **Verification and return contract:** Name the exact check command(s) to run
   and the compact output structure to return (changed paths, check results,
   unresolved blockers).

## Peer messages and follow-ups

- Send only deltas, decisions, or new constraints when continuing an already
  briefed worker.
- Keep questions concrete and answerable in one round-trip.
- Do not include the parent's verdict when asking an independent reviewer to
  audit a diff, plan, or proposal.

## Boundary with `$opl:handoff`

- **Use this reference** when dispatching, steering, or messaging an active
  subagent, peer agent, or CLI worker process.
- **Use `$opl:handoff`** when packaging dirty worktree state, commit
  checkpoints, failed hypotheses, and recovery instructions for a fresh root
  session taking over the project.
