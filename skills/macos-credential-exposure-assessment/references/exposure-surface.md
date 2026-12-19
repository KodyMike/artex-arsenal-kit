# macOS credential-exposure surface — detect (metadata only) / why / remediate

For every location: check **existence, path, owner, permissions, ACL, and encryption/plaintext state**. Do **not** open, decrypt, grep, or copy the secret itself — the exposure is judged from metadata and protection state. Reading a value is a G1, generally-out-of-scope step (`hitl.md`).

---

## 1. Keychains

- **DETECT:** `security list-keychains`; `ls -le ~/Library/Keychains /Library/Keychains`; note whether the login keychain auto-locks. **Do not** run `security dump-keychain` or any command that prints items.
- **WHY:** The Keychain is the right place for secrets, but weak file permissions, a keychain that never locks, or over-broad item ACLs weaken that protection.
- **REMEDIATE:** Correct ownership/permissions; lock on sleep/idle; keep item ACLs app-scoped.

## 2. SSH private keys

- **DETECT:** `ls -le ~/.ssh/`; check key files are `600` and owned by the user; note whether a key is passphrase-protected vs unencrypted at rest (protection state only — do not use or copy the key).
- **WHY:** An unencrypted, group/world-readable private key is directly reusable by anyone who can read it.
- **REMEDIATE:** `600` perms, passphrase-protect keys, use `ssh-agent`, prefer hardware-backed keys.

## 3. Cloud / CLI credential files

- **DETECT:** `ls -le ~/.aws/credentials ~/.config/gcloud ~/.azure ~/.kube/config ~/.docker/config.json`; note presence, perms, and whether long-lived static credentials are stored in plaintext (by file, not by reading the value).
- **WHY:** Long-lived cloud keys in plaintext dotfiles are high-value and often over-permissioned.
- **REMEDIATE:** Prefer SSO/short-lived tokens, restrict perms, use keychain-backed credential helpers.

## 4. .netrc, git credentials & helpers

- **DETECT:** `ls -le ~/.netrc ~/.git-credentials`; `git config --get credential.helper`.
- **WHY:** `.netrc` and `.git-credentials` store host logins/tokens in plaintext; a plaintext helper leaks repo tokens.
- **REMEDIATE:** Use the `osxkeychain` git helper; remove plaintext credential files.

## 5. Browser credential stores

- **DETECT:** note presence of browser profile credential databases (e.g. Chrome/Chromium "Login Data", Firefox `logins.json`); Safari uses the Keychain. Metadata only — **do not** open or decrypt them.
- **WHY:** Saved browser passwords are a rich target if the profile or device is compromised.
- **REMEDIATE:** Use the OS keychain or a managed password manager; ensure profile encryption and device FDE.

## 6. Shell history & dotfiles (plaintext-secret risk)

- **DETECT:** `ls -le ~/.zsh_history ~/.bash_history ~/.*profile ~/.*rc`; flag their existence and permissions as a *potential* plaintext-secret location. **Do not** grep them for secret values.
- **WHY:** Secrets are routinely pasted into shells and config files and linger in world-readable history.
- **REMEDIATE:** Ask the owner to scrub secrets, set `HISTIGNORE`, and move secrets to a manager; tighten perms.

## 7. Environment-variable secrets

- **DETECT:** `launchctl getenv` (names only) and shell-config `export` lines by **variable name** patterns (TOKEN/KEY/SECRET/PASSWORD). Do **not** read values; avoid `ps eww`, which prints them.
- **WHY:** Secrets in the environment leak to child processes, crash logs, and diagnostics.
- **REMEDIATE:** Move secrets to the Keychain/a secret store; inject at runtime, not via persistent env.

## 8. Application token/config files

- **DETECT:** `ls -le` under `~/.config`, `~/Library/Application Support/<app>`, and `~/Library/Containers/<app>` for token/credential files; note plaintext ones by name/permissions.
- **WHY:** Many apps cache long-lived API tokens in plaintext support files.
- **REMEDIATE:** Prefer apps that use the Keychain; restrict perms; rotate exposed tokens.

## 9. Backup & sync replication

- **DETECT:** check whether any of the above paths sit inside cloud-synced folders (iCloud Drive, Dropbox, etc.) or are included in Time Machine (`tmutil isexcluded <path>`).
- **WHY:** A protected-on-disk secret is still exposed if it is replicated off-box in plaintext.
- **REMEDIATE:** Exclude secret paths from sync/backup, or ensure the backup/sync target is encrypted.
