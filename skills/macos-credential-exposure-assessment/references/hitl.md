# Human-in-the-loop (HITL) — credential-exposure assessment

Credentials are the most sensitive thing on the box, so the rule is blunt: **assess exposure from metadata; never read the secret.** HITL exists to keep that line, not to generate approvals. Default to autonomy for metadata checks; default to "do not" for anything touching a value.

## Autonomous zone (no human)

Do without asking — all metadata, all read-only, all in-scope:
- Existence, path, owner, permissions, ACLs, encryption/plaintext state of each location in `exposure-surface.md`.
- Classifying exposed / protected / inconclusive and drafting findings, remediations, and remediation limitations.

Never interrupt a human to confirm you saw a file, to report progress, or to approve a metadata check. That is how this skill avoids exhausting people.

## The gates

**G1 — Reading/decrypting/copying a secret value.** Opening a credential file, decrypting a keychain or store, grepping history/env for a value, or copying key/token material. **Default: do not.** This is credential access/dumping and is generally out of scope for this skill; the exposure is reported on metadata. Only an explicit, logged, ROE-citing approval could authorize a narrow, reversible check — and even then it belongs to a separately contracted activity, not here.

**G2 — Shared / multi-user host.** Where other users' secrets could come into view. Treat theirs as out of scope / inconclusive unless the ROE names them; ask before touching anything that is not clearly the in-scope user's.

**G3 — Owner judgment.** Including a specific sensitive location in the report, a disputed severity, or a remediation with real operational cost. One consolidated ask, not per-finding prompts.

## The decision block

One decision per block, never a wall of text:

- **Issue:** the exact decision, one sentence.
- **Evidence:** the metadata finding, 1–3 lines (path/perms — never the secret).
- **Recommendation:** your single recommended choice.
- **Limitations & risks of that recommendation:** reversibility, blast radius, false-positive chance, operational cost. Required.
- **Options:** concrete choices, safe default pre-selected (usually "report on metadata, do not read").

Example:

> **Issue:** Confirm the plaintext token in `~/.config/acme/token` is live by reading it?
> **Evidence:** File exists, mode `644`, owned by the in-scope user; name indicates a long-lived token.
> **Recommendation:** Do not read it — report as High on the metadata (plaintext, world-readable long-lived token); that is already conclusive for exposure.
> **Limitations & risks:** Metadata shows exposure, not that the token is currently valid; reading/validating it is credential access, is hard to undo (the value is now "seen"), and is out of scope here. If the client needs liveness proof, contract it separately.
> **Options:** [Report on metadata — default] · [Escalate to engagement lead for a separate scope] · [Skip]

## Anti-fatigue rules

- **Batch** findings and present decisions once, ranked by impact.
- **Cap and defer** low-severity items to the written report, not live prompts.
- **Ask once** per class per host.
- **Never block the whole run** on one gate; park it and keep doing metadata checks.
- **Safe default everywhere:** no answer = do not read, do not include.
- **No noise:** no progress pings, no acknowledgements, no decisions you can make yourself.
