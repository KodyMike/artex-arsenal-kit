# Research methodology

A repeatable loop that stays safe and produces a report Apple can act on. Most of it is read-only observation; the only step that touches a control is the minimal, gated PoC.

## 1. Build a safe lab

- A dedicated **throwaway VM** (or a machine you own set aside for this) at the target macOS version, with a snapshot you can revert.
- Never research on production, a work machine, or anyone else's device. Real data and third-party services are out of scope.
- Record the exact OS build (`sw_vers`), hardware/arch, and relevant versions — Apple needs them, and behavior is version-specific.

## 2. Understand the subsystem before touching it

- Read how the boundary works (`research-surface.md` + Apple docs + prior writeups).
- Inventory the entitled binaries, daemons, XPC listeners, and entitlements involved: `codesign -dvvv --entitlements -`, `otool -l`, `launchctl print`, `systemextensionsctl list`.

## 3. Instrument and observe (read-only)

- Unified log with tight predicates: `log stream --predicate '...'` / `log show`.
- File and process activity: `fs_usage`, `sc_usage`, `spindump`, and Instruments; process/XPC relationships.
- Endpoint Security / DTrace-style observation where available on the lab machine.
- The goal is to *see* how the subsystem decides and where attacker-influenced input enters.

## 4. Form a specific hypothesis

- State it testably: "if an unentitled process does X, the responsible-app attribution for TCC becomes Y, granting Z." A vague "maybe TCC is weak" is not a hypothesis.
- Predict what the instrumentation should show if you are right.

## 5. Validate minimally — gated (see hitl.md)

- Only with G1 approval, only on the lab VM: run the **smallest** action that demonstrates the boundary is crossed. Capture the evidence (logs, before/after state, a short recording).
- **Revert the snapshot** afterward. Do not iterate the PoC into a general-purpose tool, do not add persistence, do not exfiltrate anything.
- If it does not reproduce cleanly, it is not yet a report — refine the hypothesis, do not brute-force.

## 6. Triage before you write

- Confirm it is not already fixed in a newer build and not a known/duplicate issue (search Apple's recent advisories).
- Pin down affected versions and preconditions; the tighter the repro, the faster Apple can fix it.

## Discipline

- Minimal, reversible, lab-only. The research value is the *understanding of the flaw*, not a weapon.
- Keep a clean audit trail of what you ran and when.
- If you stray toward dumping real credentials, installing persistence, or evading detection, stop — that is outside this skill and outside what gets a bug fixed.
