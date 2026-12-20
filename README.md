# secure-supply-chain-ci

A $0 automated software supply chain security and CI/CD hardening pipeline: public GitHub repo, free `ubuntu-latest` runners, `ghcr.io`. Local tooling is limited to `gitleaks` and `pre-commit`.

**Status:** In progress. See [PROGRESS.md](PROGRESS.md).

## Planned controls
- Secret scanning: pre-commit and CI (Gitleaks)
- SAST and IaC/Dockerfile linting: Semgrep, Hadolint, Checkov
- SCA and image scanning: Trivy, with expiring waivers
- SBOM: Syft (CycloneDX), tied to image digest
- Signing: Cosign keyless (GitHub OIDC), plus a verify gate
- Hardened workflows: SHA-pinned actions, least-privilege `permissions:`

_Architecture diagram and evidence links will be added in Milestone 6._
