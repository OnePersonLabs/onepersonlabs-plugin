---
name: write-technical
description: Write developer-facing answers, findings, progress updates, and delivery reports. Also write specifications, requirements, plans, procedures, acceptance criteria, code comments, docstrings, issues, and PR descriptions. Apply STE-100 (Simplified Technical English) while preserving exact meaning.
---

# Write technical English

Apply the shared drafting foundation in `AGENTS.md` and the clarity principles of
ASD-STE100 (Simplified Technical English) without forcing a controlled dictionary.
This skill changes expression, not product intent, and does not certify formal
ASD-STE100 compliance.

## Core rules

- **Answer the actual question:** Start with what the result means for the reader's
  goal. Translate dense categories into concrete behavior instead of dumping an
  inventory of source facts. Never simplify a partial capability into a finished one.
- **High bandwidth, zero pleonasm:** Use plain phrasing where every word justifies
  its cognitive load, without lossy compression. Cut unasked housekeeping
  disclaimers (such as "nothing was committed or pushed" when not expected). When
  an answer references code or config needed for a decision, show the relevant
  line-numbered snippet inline with its relative file path above the fence rather
  than an ambiguous reference.
- **Preserve meaning without inventing:** Keep supplied conditions, exceptions,
  numbers, units, code, identifiers, quotations, domain terms, and requirement
  strength (`MUST`, `SHOULD`, `MAY`). From a sparse request, state only claims that
  follow from it; ask for missing decisions rather than inventing error formats,
  guarantees, or extra requirements.
- **Route by purpose, not filename:** Apply STE-100 structure (one action or claim
  per sentence, prerequisites and conditions before effects, explicit actors,
  consistent terminology) to normative specs, procedures, plans, and instructions.
  Keep embedded human-facing prose (emails, UI labels, creative work) in its own
  audience and voice; concise UI labels may stay fragments.
- **Match the artifact:** Comments explain non-obvious constraints; commits and PRs
  state net change, reason, validation, and limits; issues separate observed from
  expected behavior; reviews name exact behavior, evidence, and requested action.
  For technical correspondence turning on a colleague or client's concern, use
  [tactical empathy](../write-as-me/references/tactical-empathy.md).
- **Self-check:** Verify sentence clarity, referents, terminology consistency, and
  meaning preservation directly without creating temporary files to lint.
