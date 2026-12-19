# macOS persistence / autostart surface — detect / why / remediate

Enumerate every autostart location **read-only**. For each entry record path, publisher/signature (`codesign -dvv`), owner/permissions, and whether it is known, unsigned, or user-writable. Removing or planting anything is a **G1** human-approved action, not part of this review.

---

## 1. LaunchDaemons (system, run as root)

- **DETECT:** list `/Library/LaunchDaemons` and `/System/Library/LaunchDaemons`; `launchctl print system/<label>` for loaded ones.
- **WHY:** Primary root-level persistence; an unknown/unsigned daemon is a strong implant indicator.
- **REMEDIATE:** Remove unrecognized daemons (with approval); require signed, inventoried daemons.

## 2. LaunchAgents (per-user and global)

- **DETECT:** list `~/Library/LaunchAgents`, `/Library/LaunchAgents`, `/System/Library/LaunchAgents`; `launchctl print gui/$(id -u)/<label>`.
- **WHY:** Per-user persistence that runs at login; user-writable and easy to abuse.
- **REMEDIATE:** Remove unknown agents; audit what each user has.

## 3. Login items & Background Task Management

- **DETECT:** `osascript -e 'tell application "System Events" to get the name of every login item'`; modern items via `sfltool dumpbtm` (admin) and **System Settings → General → Login Items & Extensions**.
- **WHY:** BTM is where modern macOS records login/background items; unknown entries are suspicious.
- **REMEDIATE:** Remove unrecognized items; alert on anything implant-like and preserve for IR.

## 4. cron & periodic

- **DETECT:** `crontab -l`, `sudo crontab -l`, `/etc/crontab`, `/etc/periodic/{daily,weekly,monthly}/`.
- **WHY:** Scheduled execution; legacy but still honored, often overlooked.
- **REMEDIATE:** Remove unexpected jobs; prefer managed LaunchDaemons for scheduling.

## 5. Shell & login init files

- **DETECT:** per user and system: `.zshrc`, `.zprofile`, `.zshenv`, `.bash_profile`, `.bashrc`, `/etc/zprofile`, `/etc/zshrc`, `/etc/profile`.
- **WHY:** Code here runs on every shell/login; a classic low-effort persistence spot.
- **REMEDIATE:** Review for unexpected commands/downloads; restore known-good versions.

## 6. Login/logout hooks

- **DETECT:** `sudo defaults read com.apple.loginwindow LoginHook LogoutHook 2>/dev/null`.
- **WHY:** Deprecated but still executed as root at login/logout if set.
- **REMEDIATE:** Clear any hook that is not explicitly required.

## 7. Configuration profiles

- **DETECT:** `profiles list` / `profiles -P` (admin); review payloads.
- **WHY:** A profile can install persistence, trust a CA, or relax controls — and survives user cleanup.
- **REMEDIATE:** Remove unrecognized profiles; manage via MDM only.

## 8. Authorization & security plugins

- **DETECT:** list `/Library/Security/SecurityAgentPlugins`, `/Library/Security/Authorization*`, and directory-service plugins; check signatures.
- **WHY:** Plugins loaded by the auth stack run in a privileged, early context — stealthy, powerful persistence.
- **REMEDIATE:** Remove unknown plugins; require signed, inventoried ones.

## 9. Dynamic-linker environment persistence

- **DETECT:** `launchctl getenv DYLD_INSERT_LIBRARIES`; grep shell init and launchd overrides for `DYLD_*`.
- **WHY:** An inserted library loads into processes that honor it — persistence plus code injection.
- **REMEDIATE:** Clear unexpected `DYLD_*`; rely on hardened runtime/library validation to resist insertion.

## 10. System & network extensions, kexts

- **DETECT:** `systemextensionsctl list`; `kmutil showloaded --list-only` (or `kextstat` on older OS); list `/Library/SystemExtensions`.
- **WHY:** Extensions and kexts run with high privilege and persist across reboots; an unexpected one is high-impact.
- **REMEDIATE:** Remove unrecognized extensions/kexts; require notarized, approved ones only.

## 11. emond & folder actions (legacy/edge)

- **DETECT:** `/etc/emond.d/rules/` and `/private/var/db/emondClients` (if present on the OS version); Folder Action scripts.
- **WHY:** Obscure, often-unmonitored execution paths favored precisely because defenders overlook them.
- **REMEDIATE:** Remove unexpected rules/actions; note that emond is removed on current macOS.
