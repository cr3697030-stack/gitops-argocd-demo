# Agent instructions

## Repository overview

- This repository contains Kubernetes/Argo CD GitOps manifests.
- Application manifests are organized by application under top-level directories; the existing example is `nginx/`.
- The target namespace is `gitops-demo` unless a change explicitly requires another namespace.

## Editing Kubernetes manifests

- Preserve the Kubernetes API structure and indentation; use two spaces per indentation level.
- Keep Deployment labels and Service selectors consistent with the pod template labels.
- For a Deployment container port, use `containerPort` as an integer, for example `containerPort: 80`.
- For a Service, place `ports` and `type` under `spec`; use numeric `port` and `targetPort` values.
- Prefer explicit names and stable versions when changing deployments. Do not introduce a floating image tag or unnecessary resource changes unless requested.
- Keep namespace and application metadata consistent across related manifests.
- Make small, scoped changes and do not modify unrelated manifests.

## Validation

- After changing YAML, validate all manifests with:
  `kubectl apply --dry-run=client --validate=true -f nginx/`
- For a new or changed manifest outside `nginx/`, replace `nginx/` with the relevant directory or file.
- Inspect the rendered Kubernetes objects when changing labels or ports:
  `kubectl get deployments,services -n gitops-demo`
- Do not present a manifest as valid until the dry-run command succeeds.
