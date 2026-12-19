# Reporting — macOS credential-exposure findings

One finding per exposed location. Protected/absent locations are noted briefly as "assessed, protected" so coverage shows. Impact is **described from metadata**, never demonstrated by reading the secret.

## Finding format

- **Title** — the exposed secret and its weakness, e.g. "Plaintext AWS credentials, world-readable".
- **Location** — which item from `exposure-surface.md`, and the path (not the value).
- **State** — exposed / protected / inconclusive (say why if inconclusive — e.g. a shared-host G2 you did not touch).
- **Evidence** — the metadata: existence, owner, mode, ACL, encryption/plaintext state. Never the secret itself.
- **Impact** — what an attacker with the stated access *could* obtain if this is not fixed; described, not performed.
- **Severity** — per the model below.
- **Remediation** — the concrete fix and who applies it.
- **Remediation limitations & risks** — required: what the fix might break, what it does not cover, its operational cost, residual risk.

## Every recommendation carries its limitations

- "Move cloud keys to SSO/short-lived tokens." → *Limitation:* requires tooling/workflow change; long-lived keys already exposed should be rotated regardless.
- "Switch git to the `osxkeychain` helper and delete `~/.git-credentials`." → *Limitation:* existing tokens in the file may already be compromised — rotate them; CI/automation using the file must be reconfigured.
- "Passphrase-protect SSH keys." → *Limitation:* breaks unattended automation that relied on an unencrypted key; pair with an agent; an already-exposed key should be rotated, not just encrypted.
- "Exclude secret paths from iCloud/Time Machine." → *Limitation:* reduces convenience/recoverability; past backups may still hold the plaintext secret and need purging.

## Severity model

- **Critical** — a plaintext, broadly-readable, long-lived high-value secret (cloud root/admin keys, an unencrypted SSH key with wide access).
- **High** — plaintext or weakly-protected reusable credentials (API tokens in dotfiles, `.git-credentials`/`.netrc`, world-readable key).
- **Medium** — exposure needing another condition (secrets in shell history, env-var secrets, a never-locking keychain).
- **Low** — hygiene gaps with limited direct impact.
- **Info** — inventory and assessed-protected stores.

## Note on liveness/validity

Metadata proves **exposure**, not that a credential is currently valid. Do not read or test the value to prove validity — say in the finding that validity was not tested and why (out of scope / G1), and recommend rotation of anything exposed regardless of whether it is still live.
