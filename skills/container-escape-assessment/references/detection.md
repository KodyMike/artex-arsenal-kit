# Detection: are we in a container, and which runtime?

Read-only checks. The goal is to confirm containerization and fingerprint the
runtime so the escape-surface enumeration is accurate. None of this modifies the
host.

## Confirm you are containerized

- `/.dockerenv` or `/run/.containerenv` present → Docker / Podman marker.
- `cat /proc/1/cgroup` — paths containing `docker`, `containerd`, `kubepods`,
  `lxc` indicate the runtime. A cgroup-v2 unified hierarchy shows a single line.
- `cat /proc/self/mountinfo | head` — overlay/overlay2 as the root fs is a strong
  container signal; look for the runtime name in the upperdir/workdir paths.
- PID 1 is not `init`/`systemd` but the container entrypoint (`cat /proc/1/comm`).
- `/proc/1/environ` and `/proc/self/environ` (if readable) often reveal the
  orchestrator (`KUBERNETES_SERVICE_HOST`, container image env).

## Identify the orchestration layer

- Kubernetes pod indicators: `KUBERNETES_SERVICE_HOST` env,
  `/var/run/secrets/kubernetes.io/serviceaccount/` mounted. If present, pivot to
  the Kubernetes methodology for the service-account and RBAC surface; this skill
  covers the container boundary itself.
- Nested/rootless: check `/proc/self/uid_map` and `/proc/self/gid_map` to tell a
  user-namespaced (rootless) container from a root-mapped one — it changes which
  of the indicators below are actually reachable.

## Baseline context to capture for the report

- Kernel: `uname -r` (feeds the known-CVE check in escape-surface.md).
- Effective capabilities: `cat /proc/self/status | grep Cap` (decode with
  `capsh --decode=<CapEff>` if `capsh` is available).
- Runtime version if exposed (e.g. a readable `runc --version`, containerd
  socket banner) — feeds the runc CVE check.
- Whether you are uid 0 inside the container (`id`) — many indicators only
  matter at in-container root.

Record all of the above as the environment section of the finding report before
enumerating the surface.
