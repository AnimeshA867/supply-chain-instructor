# PROGRESS

**Current ticket:** 1.1 Target app, hardened Dockerfile, pre-commit + gitleaks
**Branch:** `1.1/Target-App-Secret-Guard`

## Workflow rule
Branch `<milestone>.<task>/<Short-Title>` from up-to-date `main` → verify → update this file → commit → push → PR → merge → `git checkout main && git pull`. No next task until the PR is merged.

## Milestone 1: Lean target app and hardened baseline
- [x] 1.1 Minimal app, hardened non-root multi-stage Dockerfile, pre-commit + gitleaks

## Milestone 2: Hardened CI workflow and shift-left gates
- [x] 2.1 Workflow skeleton (SHA-pinned actions, `permissions: contents: read`, concurrency, timeouts)
- [ ] 2.2 Gitleaks, Hadolint, Semgrep, Checkov gates

## Milestone 3: SCA, container scanning, expiring waivers
- [ ] 3.1 Trivy image scan (fail on fixable HIGH/CRITICAL)
- [ ] 3.2 `.trivyignore` with mandatory expiry + rationale

## Milestone 4: SBOM and immutable registry push
- [ ] 4.1 Push to ghcr.io with `GITHUB_TOKEN` (`packages: write` only on that job)
- [ ] 4.2 Syft CycloneDX SBOM bound to `@sha256` digest, uploaded as artifact

## Milestone 5: Keyless signing and verification gate
- [ ] 5.1 Cosign keyless signing (`id-token: write` only on signing job)
- [ ] 5.2 `deploy-verify` job: `cosign verify` against exact repo/workflow identity

## Milestone 6: Red-team PRs and evidence docs
- [ ] 6.1 Bad PRs: fake secret, `USER root` / unpinned action, unsigned image
- [ ] 6.2 `SECURITY_CONTROLS.md` + README architecture summary

## Decisions / Evidence
_(Paste links, log excerpts, and test output here as each task is verified.)_
