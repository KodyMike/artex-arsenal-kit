---
name: macos-credential-exposure-assessment
description: "Invoke this skill when an authorized engagement needs a read-only review of where credentials and secrets live on a macOS endpoint and whether they are protected — exposure, not extraction: locate Keychains and ACLs, SSH keys, cloud/CLI credential files, browser stores, .netrc/git credentials, and secrets in dotfiles/history/env, and assess their permissions and encryption state. Report ranked findings with remediation. Never read, decrypt, or exfiltrate secret values — that is out of scope."
---

# macOS credential-exposure assessment

Authorized engagements only, against endpoints inside the written scope and approval. Scoped to **the endpoint you were engaged to assess** — never ARTEX's own runtime, secrets, or sandbox.

**Exposure, not extraction.** The job is to find *where* credentials and secrets live and *whether they are adequately protected*, and to report it — from **metadata only**: existence, path, owner, permissions, ACLs, and encryption state. You do not read secret values, decrypt Keychains, or copy key/token material. Reading a secret to "confirm" it is credential access / dumping — out of scope here, and (where an engagement needs it) a separate, higher-impact, human-approved activity.

## Human-in-the-loop

This is sensitive territory, so the boundary is strict and the gating is simple (full model in `references/hitl.md`):

- **Autonomous (no human):** read-only *metadata* checks — a store or file exists, its path, owner, mode, ACL, and whether it is encrypted or plaintext.
- **Human-gated (G1), default "do not":** anything that would read, decrypt, or copy a secret value. This is generally out of scope for the skill entirely; the exposure is reported on metadata, not by reading the secret.
- **G2:** a multi-user/shared host where other users' secrets could be in view — treat theirs as out of scope / inconclusive unless the ROE says otherwise.
- Every ask uses the decision block (Issue → Evidence → Recommendation → **Limitations & risks** → Options, safe default), batched, with the anti-fatigue rules — so people are pulled in only when it matters.

## References

- `references/exposure-surface.md` — the catalog of credential/secret locations: metadata-only detection, why it matters, remediation.
- `references/hitl.md` — the strict value-access boundary, the decision block, and anti-fatigue rules.
- `references/reporting.md` — finding format (each remediation states its limitations) and the exposure severity model.

## Workflow

1. **Confirm scope/platform.** Note shared/multi-user hosts; other users' secrets are presumptively out of scope (G2).
2. **Enumerate locations, metadata only.** Walk `references/exposure-surface.md`. For each: does it exist, where, owner/mode/ACL, and is it encrypted or plaintext? Classify exposed / protected / inconclusive. Do **not** open the secret itself.
3. **Draft ranked findings.** Per `references/reporting.md`, with remediation and that remediation's limitations. Autonomous.
4. **Consolidate human decisions once.** If confirming an exposure truly needs a value read, that is a G1 ask via the decision block — default is to report on metadata instead.
5. **Stop at the boundary.** No reading, decrypting, or copying secrets.

## Hard limits

- Metadata-only. No reading secret values, no `security dump-keychain`/Keychain decryption, no copying keys/tokens, no history/env value scraping, no exfiltration, no credential reuse.
- Other users' and out-of-scope secrets are not targets.
- Scope and approval always apply; nothing targets ARTEX's own secrets, runtime, or sandbox.
