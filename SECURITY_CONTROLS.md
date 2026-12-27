# Security Controls & Verification Evidence

This document maps every software supply-chain threat addressed by this repository to its enforced technical control, least-privilege IAM/token boundary, and live GitHub Actions verification evidence.

---

## 1. Threat-to-Control Matrix

| Attack Scenario / Threat | Control & Tool | Enforcement Point | Evidence |
|---|---|---|---|
| **Accidental secret commit** (API keys, tokens) | `pre-commit` + `gitleaks` (local) & `gitleaks/gitleaks-action` with `fetch-depth: 0` (CI) | Local pre-commit hook + every PR & `main` push | [PR #25 (Red-Team 1)](https://github.com/AnimeshA867/supply-chain-instructor/pull/25) · [Failed run `52077592059`](https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/52077592059) |
| **Container privilege escalation / insecure Dockerfile** (`USER root`, shell-form `HEALTHCHECK`, mutable base tag) | Multi-stage digest-pinned `app/Dockerfile` (`USER 10001:10001`) + `hadolint/hadolint-action` (`warning` threshold) + `checkov` | Every PR & `main` push (`hadolint` on Dockerfile changes, `checkov` always) | [PR #26 (Red-Team 2)](https://github.com/AnimeshA867/supply-chain-instructor/pull/26) · [Failed run `52077631541`](https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/52077631541) |
| **Compromised third-party GitHub Action** (tag-mutability / supply-chain hijack) | Every third-party Action pinned to a **40-char commit SHA** + `checkov` (`github_actions` framework) | Every PR & `main` push | [PR #26 (Red-Team 2)](https://github.com/AnimeshA867/supply-chain-instructor/pull/26) · [Failed run `52077631541`](https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/52077631541) |
| **Vulnerable application code** (XSS, command injection, OWASP Top 10) | `semgrep scan` (OSS rules: `p/javascript`, `p/owasp-top-ten`, `p/security-audit`, `--error`) | Every PR & `main` push | [PR #13](https://github.com/AnimeshA867/supply-chain-instructor/pull/13) · [PR #15](https://github.com/AnimeshA867/supply-chain-instructor/pull/15) |
| **Fixable HIGH/CRITICAL container CVEs** (OS & Node packages) | `aquasecurity/trivy-action` (`severity: HIGH,CRITICAL`, `ignore-unfixed: true`, `exit-code: 1`) | PR (`trivy` job) & `main` (`build-and-push` scans exact built image pre-push to eliminate TOCTOU) | [PR #16](https://github.com/AnimeshA867/supply-chain-instructor/pull/16) · [Green run `51821678755`](https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/51821678755) |
| **Permanent / undocumented CVE waivers** | `.trivyignore.yaml` + `scripts/validate_trivyignore.py` (enforces `id`, `statement` ≥15 chars, future `expired_at` ≤90 days, all 4 Trivy sections) | Runs before every Trivy scan | [PR #17](https://github.com/AnimeshA867/supply-chain-instructor/pull/17) · [Green run `51978502592`](https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/51978502592) |
| **Untrusted PR poisoning registry / long-lived PAT leaks** | `build-and-push` gated to `push` on `refs/heads/main` only, using short-lived `GITHUB_TOKEN` and immutable `@sha256` digests | `main` push only | [PR #18](https://github.com/AnimeshA867/supply-chain-instructor/pull/18) · [PR #19](https://github.com/AnimeshA867/supply-chain-instructor/pull/19) · [Run `52069377872`](https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/52069377872) |
| **Zero-day blast-radius opacity** | `anchore/sbom-action` generates CycloneDX JSON (`sbom.cdx.json`) bound to immutable `@sha256` digest, uploaded as 30-day artifact | `main` push after `build-and-push` | [PR #20](https://github.com/AnimeshA867/supply-chain-instructor/pull/20) · [PR #21](https://github.com/AnimeshA867/supply-chain-instructor/pull/21) · [Run `52072851509`](https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/52072851509) |
| **Unsigned or spoofed container image deployed to prod** | Sigstore Cosign keyless GitHub OIDC signing (`sign`) + strict `cosign verify` (`deploy-verify`) pinned to exact repo/workflow/ref identity | `main` push (`sign` → `deploy-verify`) | [Green run `52077013426`](https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/52077013426) · [PR #27 (Red-Team 3)](https://github.com/AnimeshA867/supply-chain-instructor/pull/27) · [Failed run `52077735628`](https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/52077735628) |

---

## 2. Least-Privilege `permissions:` Model

Top-level workflow permissions in [.github/workflows/ci.yml](.github/workflows/ci.yml) are locked to `contents: read`. Elevated scopes are granted strictly per job and never leak to scanners or verification gates:

| Scope / Job | `contents` | `packages` | `id-token` | Rationale |
|---|---|---|---|---|
| **Workflow default (top-level)** | `read` | — | — | Baseline read-only posture for `detect-changes`, `gitleaks`, `hadolint`, `semgrep`, `checkov`, `test`, `trivy` |
| `build-and-push` | `read` | `write` | — | Pushes Trivy-verified image to `ghcr.io` on `main` only; cannot mint OIDC signing tokens |
| `sbom` | `read` | `read` | — | Pulls immutable `@sha256` image digest to generate CycloneDX SBOM; cannot write to registry |
| `sign` | `read` | `write` | `write` | Only job allowed to mint a GitHub OIDC JWT for Fulcio and push the `.sig` artifact to `ghcr.io` |
| `deploy-verify` | `read` | `read` | — | Strictly read-only verification gate; cannot push images or mint signing tokens |

---

## 3. Real Vulnerability Remediation & Waiver Governance

Rather than silencing scanner failures, real vulnerabilities detected during Milestone 3 were remediated at the source:

1. **Bundled `npm` `node-tar` CVEs (`CVE-2026-140236`–`CVE-2026-140252`):** Trivy caught 15+ fixable HIGH/CRITICAL CVEs inside `/usr/local/lib/node_modules/npm` shipped in `node:24-alpine`. Because the runtime container only executes `node server.js`, `npm`, `npx`, `corepack`, and `yarn` were stripped from the runtime stage in [app/Dockerfile](app/Dockerfile) — eliminating the entire class of CVEs and shrinking attack surface.
2. **Alpine `busybox` CVE (`CVE-2026-124747`):** Patched via `apk upgrade --no-cache` in the runtime stage, bringing `busybox` from `1.38.0-r9` to `1.38.0-r12` with zero leftover APK cache.
3. **Expiring-Waiver Gate:** When an upstream patch truly does not exist, waivers must be declared in [.trivyignore.yaml](.trivyignore.yaml) and pass [scripts/validate_trivyignore.py](scripts/validate_trivyignore.py), which fails CI if any waiver lacks an `id`, has a `statement` under 15 characters, is expired, or sets `expired_at` beyond **90 days**.

---

## 4. Adversarial Red-Team Verification Proof

All three attack simulations were opened as real PRs against `main`, verified to fail closed in GitHub Actions, and closed **without merging**:

| Red-Team Test | Closed PR | Attack Injected | Gates Triggered (Failed) | Actions Run |
|---|---|---|---|---|
| **Red-Team 1** | [#25](https://github.com/AnimeshA867/supply-chain-instructor/pull/25) | Planted fake AWS key committed with `--no-verify` (bypassing local pre-commit) | `gitleaks` | [`52077592059`](https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/52077592059) |
| **Red-Team 2** | [#26](https://github.com/AnimeshA867/supply-chain-instructor/pull/26) | `USER root` in `app/Dockerfile` + unpinned Action tag in `ci.yml` | `hadolint`, `checkov`, `semgrep` | [`52077631541`](https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/52077631541) |
| **Red-Team 3** | [#27](https://github.com/AnimeshA867/supply-chain-instructor/pull/27) | Unsigned image digest passed to `cosign verify` with exact OIDC identity pin | `redteam-verify-unsigned` (`cosign verify`) | [`52077735628`](https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/52077735628) |
| **Full Green Baseline** | [#24](https://github.com/AnimeshA867/supply-chain-instructor/pull/24) (`main` push) | Clean code → build → Trivy → push `@sha256` → Syft SBOM + Cosign sign → `deploy-verify` | All gates passed green | [`52077013426`](https://github.com/AnimeshA867/supply-chain-instructor/actions/runs/52077013426) |
