# secure-supply-chain-ci

A **$0, near-zero-local-disk** automated software supply chain security and CI/CD hardening pipeline built on public GitHub Actions (`ubuntu-latest`), `ghcr.io`, and Sigstore keyless OIDC signing. Local tooling is limited to `pre-commit` and `gitleaks` — all SAST, IaC, container scanning, SBOM generation, signing, and verification execute in CI.

**Status:** Complete. See [SECURITY_CONTROLS.md](SECURITY_CONTROLS.md) for the threat-to-control matrix and red-team proof, and [PROGRESS.md](PROGRESS.md) for the milestone audit trail.

## Pipeline Architecture

```mermaid
flowchart TD
    A["Git Push / Pull Request"] --> B["detect-changes"]
    A --> C["gitleaks (fetch-depth: 0)"]
    A --> D["semgrep (OSS rules)"]
    A --> E["checkov (Dockerfile + Actions)"]
    B -->|Dockerfile changed| F["hadolint"]
    B -->|app/** changed| G["test (Node 24)"]
    A -->|pull_request only| H["trivy (waiver check + image scan)"]

    C & D & E & F & G -->|"push to main only (all gates pass)"| I["build-and-push (packages: write)\nBuild once -> validate .trivyignore.yaml -> Trivy scan -> push ghcr.io@sha256"]
    I --> J["sbom (packages: read)\nSyft CycloneDX JSON -> 30d artifact"]
    I --> K["sign (packages: write, id-token: write)\nCosign keyless OIDC + Rekor tlog"]
    I & K --> L["deploy-verify (packages: read)\ncosign verify exact repo/workflow@main OIDC identity"]
```

## Implemented Controls

- **Hardened Container Baseline ([app/Dockerfile](app/Dockerfile)):** Multi-stage build, `@sha256` digest-pinned `node:24-alpine`, `apk upgrade --no-cache`, unused package managers (`npm`, `npx`, `corepack`, `yarn`) stripped from runtime, non-root `USER 10001:10001`, exec-form `HEALTHCHECK`.
- **Shift-Left Secret, SAST & IaC Gates:** Local `pre-commit` + `gitleaks`, CI `gitleaks` (`fetch-depth: 0`), `hadolint`, `semgrep` OSS (`p/javascript`, `p/owasp-top-ten`, `p/security-audit`), and `checkov` (`dockerfile`, `github_actions`).
- **SCA & Expiring-Waiver Governance:** Trivy blocks fixable `HIGH`/`CRITICAL` CVEs; [.trivyignore.yaml](.trivyignore.yaml) is validated by [scripts/validate_trivyignore.py](scripts/validate_trivyignore.py) to enforce mandatory rationale and ≤90-day expiry.
- **Immutable Registry Push & SBOM:** `ghcr.io` push via short-lived `GITHUB_TOKEN` (zero PATs), exporting the immutable `@sha256` digest to `sbom` (Syft CycloneDX JSON uploaded as a workflow artifact).
- **Keyless Signing & Verification Gate:** Cosign keyless GitHub OIDC signing (`id-token: write` scoped strictly to `sign`) + read-only `deploy-verify` job verifying exact `--certificate-identity` and `--certificate-oidc-issuer`.
- **Hardened GitHub Actions:** Top-level `permissions: contents: read`, every third-party Action pinned to a 40-char commit SHA, `timeout-minutes` on every job, `concurrency` cancellation, and `env:`-passed variables to prevent script injection.

## Local Setup (Minimal Footprint)

```bash
# Install local pre-commit hook (only pre-commit + gitleaks needed locally)
pre-commit install
```

## Documentation

- [SECURITY_CONTROLS.md](SECURITY_CONTROLS.md) — Threat-to-control matrix, least-privilege permissions table, vulnerability remediation notes, and red-team PR proof (#25, #26, #27).
- [PROGRESS.md](PROGRESS.md) — Milestone-by-milestone completion checklist and verified Actions runs.
