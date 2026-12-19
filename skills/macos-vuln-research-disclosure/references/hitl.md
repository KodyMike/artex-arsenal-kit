# Human-in-the-loop (HITL) — macOS vuln research

Research is observation-heavy and mostly autonomous. The human gate sits at one sharp point: **actually tripping a security control.** Default to autonomy for study and observation; default to "do not" for anything that crosses a boundary or leaves the lab.

## Autonomous zone (no human)

- Mapping attack surface, reading how a subsystem works, studying prior CVE classes.
- Read-only instrumentation and observation on the lab VM.
- Forming hypotheses; drafting the report and the disclosure package.

Never interrupt a human to confirm you read a doc, observed a log, or formed a hypothesis.

## Gates

**G1 — Executing a PoC that actually bypasses a control.** Default: do not. Allowed only when: the target is an **isolated throwaway VM/snapshot** you own; a human has approved this specific test; it is the **minimal** demonstration; it is logged; and the snapshot is **reverted** afterward. Never on production, a work machine, a real user's data, or a third-party service. The PoC is never generalized into a reusable tool, given persistence, or used to exfiltrate.

**G2 — Leaving the lab.** Anything that would touch a non-lab system, real user data, or a third-party/online service. Ask first; default is to keep it in the lab.

**G3 — Disclosure judgments.** What to include in the Apple report, when to submit, and any public mention (talk, blog, CVE publication). These follow the embargo in `disclosure.md`; decide them with the human, not alone.

## The decision block

One decision per block:

- **Issue:** the exact decision, one sentence.
- **Evidence:** the observation/hypothesis supporting it, 1–3 lines.
- **Recommendation:** your single recommended choice.
- **Limitations & risks of that recommendation:** reversibility, blast radius, whether it proves the bug or just suggests it, disclosure risk. Required.
- **Options:** concrete choices, safe default pre-selected (usually "observe more / do not run yet").

Example:

> **Issue:** Run the PoC that would confirm the TCC attribution can be inherited?
> **Evidence:** Instrumentation shows `tccd` attributing the grant to the parent app across a specific spawn; strong signal, not yet proof.
> **Recommendation:** Run it once on the lab VM snapshot, capture logs + before/after, then revert.
> **Limitations & risks:** Confirms the bug but does trip the control; must be lab-only and reverted; do not generalize it. If it needs real user data to show impact, stop — describe the impact instead.
> **Options:** [Run once on lab snapshot, then revert — default] · [Observe more first] · [Escalate scope question]

## Anti-fatigue rules

- **Batch** non-urgent decisions; present them once, ranked.
- **Ask once** per PoC class on the same lab setup.
- **Never block the whole effort** on one gate — keep studying and observing while a decision is pending.
- **Safe default everywhere:** no answer = do not run, keep it in the lab, do not disclose yet.
- **No noise:** no progress pings or acknowledgements; gate only the control-tripping and disclosure moments.
