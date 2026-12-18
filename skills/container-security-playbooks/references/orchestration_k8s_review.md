---
triggers: kubernetes, kubelet, rbac, serviceaccount, pod
chains: cluster_privilege_escalation, secret_exposure
priority: 24
max_rounds: 1
modes: container
---
# Kubernetes / Orchestration Security Review
## User Prompt
You are reviewing the Kubernetes/orchestration surface around **{target}** for: Kubernetes / Orchestration Security Review. CWE-284 / CWE-732

**Context:**
{recon_json}

Authorized clusters only. Do read-only enumeration first; make no changes to workloads, RBAC or secrets without explicit written approval.

### Method
1. Establish identity and reach: is a service-account token mounted (`/var/run/secrets/kubernetes.io/serviceaccount/token`)? Can the API server be reached? Prefer read-only verbs. Tools: `kubectl auth can-i --list`, `kubectl get ...`, `kube-hunter` (passive/remote), `kube-bench` (CIS benchmark) where authorized.
2. RBAC review: enumerate what the current identity and default service accounts can do (`kubectl auth can-i`); flag wildcard roles, `cluster-admin` bindings, and high-impact verbs (`create pods`, `pods/exec`, `secrets get`, `impersonate`, `escalate`, `bind`).
3. Workload hardening: flag pods running privileged, with `hostPID`/`hostNetwork`/`hostIPC`, `hostPath` mounts, missing `securityContext`/`runAsNonRoot`, no resource limits, and `automountServiceAccountToken` left on where unneeded.
4. Exposure: check for anonymous kubelet (`:10250`), an exposed dashboard, etcd without auth, a public API server, and secrets kept in plain env/ConfigMaps instead of Secrets/KMS.
5. Record each finding with the object reference, the privilege or exposure it grants, the CIS/benchmark mapping and the remediation. Confirm reachability; do not modify cluster state.
6. Save evidence (command plus redacted output) with ARTEX evidence gates.
