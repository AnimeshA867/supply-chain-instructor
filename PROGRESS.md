# PROGRESS

**Current ticket:** Complete (All Milestones 1.1–6.2 Verified)
**Branch:** `6.2/Security-Controls-And-Docs`

## Workflow rule

Branch `<milestone>.<task>/<Short-Title>` from up-to-date `main` → verify → update this file → commit → push → PR → merge → `git checkout main && git pull`. No next task until the PR is merged.

## Milestone 1: Lean target app and hardened baseline

- [x] 1.1 Minimal app, hardened non-root multi-stage Dockerfile, pre-commit + gitleaks

## Milestone 2: Hardened CI workflow and shift-left gates

- [x] 2.1 Workflow skeleton (SHA-pinned actions, `permissions: contents: read`, concurrency, timeouts)
- [x] 2.2 Gitleaks, Hadolint, Semgrep, Checkov gates

## Milestone 3: SCA, container scanning, expiring waivers

- [x] 3.1 Trivy image scan (fail on fixable HIGH/CRITICAL)
- [x] 3.2 `.trivyignore` with mandatory expiry + rationale

## Milestone 4: SBOM and immutable registry push

- [x] 4.1 Push to ghcr.io with `GITHUB_TOKEN` (`packages: write` only on that job)
- [x] 4.2 Syft CycloneDX SBOM bound to `@sha256` digest, uploaded as artifact

## Milestone 5: Keyless signing and verification gate

- [x] 5.1 Cosign keyless signing (`id-token: write` only on signing job)
- [x] 5.2 `deploy-verify` job: `cosign verify` against exact repo/workflow identity

## Milestone 6: Red-team PRs and evidence docs

- [x] 6.1 Bad PRs: fake secret, `USER root` / unpinned action, unsigned image
- [x] 6.2 `SECURITY_CONTROLS.md` + README architecture summary

## Decisions / Evidence

- **Milestone 2.2:** PR #13 merged (`https://github.com/AnimeshA867/supply-chain-instructor/pull/13`), PR #15 parallelized gates + digest-pinned base image (`https://github.com/AnimeshA867/supply-chain-instructor/pull/15`). Green CI run (Gitleaks, Hadolint, Semgrep OSS, Checkov, `npm test`): `https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/51731592063/job/159921665240`. Hadolint caught `DL3025` (shell-form `HEALTHCHECK`) and `DL3066` (non-numeric `USER`), both resolved in `app/Dockerfile`.
- **Milestone 3.1:** PR #16 merged. Green CI run (all 6 parallel jobs including Trivy): `https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/51821678755`. Trivy initially caught fixable HIGH/CRITICAL `node-tar` CVEs (`CVE-2026-140236`–`CVE-2026-140252`) in bundled `npm` (resolved by stripping unused `npm`/`npx`/`corepack`/`yarn` from the runtime stage) and `CVE-2026-124747` in Alpine `busybox` (resolved via `apk upgrade --no-cache`).
- **Milestone 3.2:** PR #17 merged. Fixed `detect-changes` fail-open output bug (`steps.filter.outputs.*`), added `.trivyignore.yaml` + `scripts/validate_trivyignore.py` enforcing `id`, `statement` (>=15 chars), future `expired_at` (<=90 days), and all 4 Trivy sections. Green CI run: `https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/51978502592`; verified validator returns exit 0 on clean `.trivyignore.yaml` and exit 1 on `2099-12-31` / short rationale.
- **Milestone 4.1:** PR #18 & #19 merged. Added `build-and-push` job (runs on `push` to `main` after all gates pass, builds once locally, scans with Trivy before pushing to eliminate TOCTOU, pushes to `ghcr.io` with `GITHUB_TOKEN` and job-scoped `packages: write`, exports immutable `@sha256` `image_digest`). Green `main` push run: `https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/52069377872`.
- **Milestone 4.2:** PR #20 & #21 merged. Added `sbom` job (`needs: build-and-push`, `if: always() && needs.build-and-push.result == 'success'`, `permissions: contents: read` + `packages: read` only) running `anchore/sbom-action` against `needs.build-and-push.outputs.image_digest` to produce `sbom.cdx.json` (CycloneDX JSON) and upload as a 30-day workflow artifact. Green `main` push run: `https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/52072851509` (artifact: `sbom-0e807e5ca03ec292b665625069260bc73a67bf6a`, 26,988 bytes).
- **Milestone 5.1:** PR #22 merged. Added `sign` job (`needs: build-and-push`, `permissions: packages: write` + `id-token: write` scoped strictly to `sign`, zero static keys) signing `needs.build-and-push.outputs.image_digest` with keyless GitHub OIDC (`cosign sign --yes "$IMAGE_DIGEST"`). Green `main` push run: `https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/52074979443`.
- **Milestone 5.2:** PR #23 & #24 merged. Added read-only `deploy-verify` job (`permissions: contents: read` + `packages: read`) running `cosign verify` pinned to exact `--certificate-identity` (`https://github.com/AnimeshA867/supply-chain-instructor/.github/workflows/ci.yml@refs/heads/main`) and `--certificate-oidc-issuer` (`https://token.actions.githubusercontent.com`). Full green end-to-end `main` push run: `https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/52077013426`.
- **Milestone 6.1:** Red-team PRs proved all gates fail closed (all closed without merging): PR #25 fake AWS key → `gitleaks` failed (`https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/52077592059`); PR #26 `USER root` + unpinned Action → `hadolint`, `checkov`, `semgrep` failed (`https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/52077631541`); PR #27 unsigned image → `cosign verify` failed (`https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/52077735628`).
- **Milestone 6.2:** Created `SECURITY_CONTROLS.md` (threat-to-control matrix, least-privilege permissions table, remediation/waiver governance, red-team proof) and updated `README.md` with Mermaid pipeline architecture diagram and links.
