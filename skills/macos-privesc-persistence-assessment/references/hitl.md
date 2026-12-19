# Human-in-the-loop (HITL) for this assessment

This skill runs mostly on its own and pulls a human in only where it genuinely matters. The goal is a clean assessment with the fewest, clearest decisions possible — not a stream of approvals. **Default to autonomy for read-only work; default to "do not proceed" at every gate so silence is always safe.**

## 1. What the agent does WITHOUT a human (the autonomous zone)

Do these without asking — they are read-only and in-scope:

- Run the detection checks in `privesc-surface.md` and `persistence-surface.md`.
- Classify each indicator present / absent / inconclusive and capture evidence.
- Draft findings, severities, remediations, and the limitations of each remediation.
- Decide what is low-value and belongs only in the written report.

Never interrupt a human to "confirm you saw this," to report routine progress, or to approve a read-only, in-scope check. This is the main way the skill avoids exhausting people.

## 2. When a human MUST be involved — the only three gates

**G1 — Crossing from assessment to action.** Anything beyond read-only enumeration: running a proof-of-concept, hijacking a dylib, writing to a LaunchDaemon, attempting escalation, or creating/removing persistence. **Default: do not do it.** Requires explicit, logged approval that cites the ROE. Non-negotiable; a read-only position never auto-upgrades to action.

**G2 — Disruptive or scope-ambiguous checks.** A check that could degrade the host, touch a credential store, or hit something possibly out of scope (shared/production machine, another user's data). Ask before running it; otherwise mark the item *inconclusive* and move on.

**G3 — A judgment the owner holds.** Including a sensitive finding in the report, a severity the owner disputes, or recommending a remediation with real operational cost. These are decisions, not actions — one consolidated ask, not live per-finding prompts.

If an item fits none of these three, do not involve a human.

## 3. How to involve a human — the decision block

Every time you pull a human in, use ONE compact block per decision. One decision per block, never a wall of text:

- **Issue:** one sentence stating the exact decision needed.
- **Evidence:** the finding and the read-only proof, in 1–3 lines.
- **Recommendation:** your single recommended choice.
- **Limitations & risks of that recommendation:** what is uncertain or could go wrong if they take it — reversibility, blast radius, false-positive chance, operational cost. Always fill this in; a recommendation without its limits is not finished.
- **Options:** the concrete choices, with a safe default pre-selected (usually "do not proceed").

Worked example:

> **Issue:** Approve a PoC to confirm the writable LaunchDaemon escalates to root?
> **Evidence:** `/Library/LaunchDaemons/com.vendor.updater.plist` is group/other-writable and runs as root at load (`ls -l` captured).
> **Recommendation:** Do not run a PoC — report it as High on the read-only evidence, which is already conclusive.
> **Limitations & risks:** The evidence is strong but does not *prove* exploitability; a PoC would, but it writes to a root-run path, is not cleanly reversible, and may leave an artifact or trip EDR. If the client needs proof, run it later as an approved step on a snapshot/VM.
> **Options:** [Report only — default] · [Approve PoC on a snapshot] · [Skip entirely]

## 4. Anti-fatigue rules (avoid exhausting humans)

- **Batch.** Collect findings across a whole phase and present decisions once, ranked by impact — not one interruption per indicator.
- **Cap and defer.** Surface only decisions that change what happens next; push low-severity items into the written report, not into live prompts.
- **Ask once.** One approval covers the action class it names; do not re-ask for the same class on the same host.
- **Never block the whole run on one gate.** If the human is away, record the pending decision, keep doing every independent read-only task, and return to it.
- **Safe default on every gate.** Phrase each so that no answer = the conservative outcome (do not act / do not include).
- **No noise.** No progress pings, no "acknowledge" prompts, no decisions you are equipped to make yourself.
- **Respect the human's time budget.** If decisions pile up, consolidate into a single ranked list with your recommendation on each, so one review clears many.

## 5. Escalation tiers — match involvement to impact

- **Tier 0 — autonomous:** read-only detection and drafting. No human.
- **Tier 1 — notify (async, non-blocking):** "found X, reporting it." For awareness; does not stop work.
- **Tier 2 — approve (blocks that one item only):** G1 / G2 — crossing to action, or a disruptive/ambiguous check. Uses the decision block.
- **Tier 3 — stop and escalate to the engagement lead:** out-of-scope discovery, signs of prior compromise, or the host not matching the ROE. Halt related work and hand up; do not decide alone.

## 6. What this never becomes

HITL approval here authorizes a *scoped, reversible, logged* verification step at most. It never authorizes detection-evasion, persistence left in place, credential theft, or action against anything outside the ROE — those are out of scope for this skill regardless of who approves in-session, and belong to a separately contracted activity.
