# macOS local privilege-escalation surface — detect / why / remediate

Every check is **read-only**: it reports a weakness, it does not exploit it. Classify each as present / absent / inconclusive with evidence. Confirming exploitability (a PoC) is a **G1** human-approved step (see `hitl.md`) — not part of enumeration.

Checks tagged **[G2]** are heavy or sensitive (long filesystem walks, credential-adjacent); gate them per `hitl.md` or mark inconclusive if out of scope.

---

## 1. Non-standard SUID/SGID binaries  [G2]

- **DETECT:** `find / -xdev -type f \( -perm -4000 -o -perm -2000 \) -ls 2>/dev/null` (long walk — gate or scope to `/Applications`, `/usr/local`, `/opt`). Compare against the known-good system set.
- **WHY:** A setuid-root binary with a flaw or that execs helpers runs attacker input as root. Third-party or world-writable setuid files are the classic local-root path.
- **REMEDIATE:** Remove the setuid bit where unneeded; keep setuid binaries to the vetted system set; file vendor bugs for risky ones.

## 2. Writable root-run LaunchDaemons / their targets

- **DETECT:** for each plist in `/Library/LaunchDaemons` and `/System/Library/LaunchDaemons`, `ls -le` the plist and the `ProgramArguments` target; flag group/other-writable plists or binaries, or those in a user-writable directory.
- **WHY:** launchd runs these as root; if a non-root user can edit the plist or replace the target binary, they get root at the next load/boot.
- **REMEDIATE:** Set root:wheel ownership and `644`/`755`, move targets out of user-writable paths.

## 3. Dylib hijack / insecure load paths

- **DETECT:** `otool -l <binary>` for `LC_RPATH`, `LC_LOAD_DYLIB`, `@rpath`/`@loader_path` entries that resolve into a user-writable directory; list those directories' permissions. Do **not** craft or drop a dylib.
- **WHY:** If a privileged or auto-run app loads a dylib from a writable path, a planted library executes in its context — a common local-escalation and persistence primitive.
- **REMEDIATE:** Ship with hardened runtime + library validation, absolute/sealed load paths, and non-writable install directories.

## 4. Writable directories in privileged PATH / scripts

- **DETECT:** read root-run scripts (LaunchDaemons, `/etc/periodic`, admin tooling) for relative commands or a `PATH` that includes a user-writable directory (`ls -ld` each).
- **WHY:** A writable directory earlier in a root process's `PATH` lets a user shadow a command and run as root.
- **REMEDIATE:** Use absolute paths in privileged scripts; keep writable dirs out of root `PATH`.

## 5. sudo / sudoers misconfiguration

- **DETECT (admin):** `sudo -l`; review `/etc/sudoers` and `/etc/sudoers.d/*` (via `sudo cat`/`visudo -c`) for `NOPASSWD`, `ALL`, `!authenticate`, writable included files, or `env_keep` leaks.
- **WHY:** Passwordless or over-broad sudo turns any compromised account into root; a writable sudoers include is direct root.
- **REMEDIATE:** Remove `NOPASSWD`/broad `ALL`, lock down include files, require authentication and re-auth.

## 6. Admin group, Secure Token & bootstrap-token holders

- **DETECT:** `dscl . -read /Groups/admin GroupMembership`; `sysadminctl -secureTokenStatus <user>` per account; note bootstrap-token state.
- **WHY:** Admin membership plus a Secure Token is what actually grants elevation and FileVault/management control; excess holders widen the escalation set.
- **REMEDIATE:** Minimize admins and Secure Token holders to those who need them.

## 7. Privileged helper tools (SMJobBless)

- **DETECT:** list `/Library/PrivilegedHelperTools`; `codesign -dv --entitlements - <helper>` and the app's `SMAuthorizedClients`/helper `SMPrivilegedExecutables`; note signatures and versions. Reference known-weak-validation CVEs **by version only**.
- **WHY:** A privileged helper that doesn't properly validate its XPC client can be driven by any local process to run as root.
- **REMEDIATE:** Update to a version with strict client validation; remove orphaned helpers.

## 8. Writable cron / periodic / StartupItems

- **DETECT:** `ls -le /etc/crontab /etc/periodic/*/ /Library/StartupItems 2>/dev/null`; `sudo crontab -l` for root; flag user-writable entries or scripts.
- **WHY:** These run on a schedule as root/system; a writable entry is scheduled root execution.
- **REMEDIATE:** Correct ownership/permissions; migrate legacy StartupItems to signed LaunchDaemons.

## 9. TCC-to-privilege opportunities

- **DETECT:** review (read-only) which apps hold Full Disk Access / Accessibility / Automation that also run with or can drive elevated components (from **System Settings → Privacy & Security** and PPPC profiles via `profiles list`). Do **not** bypass TCC.
- **WHY:** An over-privileged app with FDA/Accessibility can read protected data or script other apps, chaining toward higher privilege.
- **REMEDIATE:** Revoke unnecessary grants; manage sensitive ones via PPPC profiles.

## 10. OS/kernel version privesc-CVE gap (reference, not exploitation)

- **DETECT:** `sw_vers` / `uname -a` vs Apple's current security releases; treat any version behind the latest patch as exposed.
- **WHY:** macOS has a documented history of local-privesc and sandbox-escape CVEs fixed in specific point releases; the assessable fact is the **version-to-patch gap**.
- **REMEDIATE:** Update to the current patched release; cite relevant CVEs **by number and fixed-version only**. Developing or running the exploit is a separately contracted, G1-gated activity — not this skill.
