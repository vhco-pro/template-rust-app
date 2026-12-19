# Rust application template

Start a Rust application with CI, native binary release workflows and the VH & Co
engineering conventions already configured. This repository is a GitHub template
and includes a minimal working CLI so the first verification run exercises real
code.

## Start a project

1. Select **Use this template** on GitHub and create your repository.
2. Clone it and rename the package in `Cargo.toml`, `tests/cli.rs` and `release.toml`.
   Adjust the Rust imports in the CLI and regenerate `Cargo.lock` if needed.
3. Run `cargo run --locked -- --version` to exercise the starter.
4. Set `repository` in `.vh-adlc/maintenance.yaml` to your own `OWNER/NAME` and
   set `security_settings: check` until you approve enabling repository settings.
5. Open a pull request or push a branch. The first public CI run needs no release credentials.

The Rust version and required components live in [`rust-toolchain.toml`](rust-toolchain.toml).
The included application uses a stable, exact version, with strict Clippy and unsafe-code
checks enabled in Cargo's lint configuration.

## Verification

[`rust-ci.yml`](.github/workflows/rust-ci.yml) invokes the released Rust CI action
for every branch push and pull request. The checks include Rustfmt, Clippy, locked
resolution, Cargo feature builds, dependency advisories/licenses/sources,
unused dependencies, Cargo and Nextest tests, LLVM line coverage (80% by default),
documentation and builds, GitHub workflow/script lint, Gitleaks and a CycloneDX SBOM.
The coverage and SBOM are retained as workflow artifacts.

Linux AMD64 developers can run the exact same released components locally:

```bash
bash scripts/local-verify.sh
git config core.hooksPath .githooks
```

Python 3.11+, Git, Bash and a Rust-compatible native linker are needed locally.
The script installs the verified toolchain and pinned tools under ignored `.tools/`.
It reads the CI and setup action pins from their checked-in workflow/action metadata.

## Releases

GitVersion calculates a version after CI succeeds. Fresh repositories calculate in
dry-run mode. Existing release settings and secrets are never copied by GitHub.

To enable automatic release tags and signed publication, configure these repository
variables and secrets with an approved release identity:

| Kind | Name |
| --- | --- |
| Variable | `RUST_RELEASE_ENABLED=true` |
| Variable | `RELEASE_APP_CLIENT_ID` |
| Secret | `RELEASE_APP_PRIVATE_KEY` |
| Variable | `RELEASE_SIGNING_FINGERPRINT` |
| Secret | `PGP_PRIVATE_KEY` |

Protect exact release tags, and publish the signing public key for users to verify
release checksums. The release App should be scoped to the consumer repository.

[`rust-cd.yml`](.github/workflows/rust-cd.yml) calls the shared release workflow
for an exact `vMAJOR.MINOR.PATCH[-PRERELEASE]` tag. The caller pins the workflow
implementation at the same commit as its reusable workflow reference. Keep those
two pins aligned when updating the release component. CI verifies the pair before running the language checks.
The four-repository design keeps the release implementation with its reusable
workflow. The normal separate release action would require another repository.

The default [`release.toml`](release.toml) builds Linux and macOS binaries for
AMD64/ARM64 and a Windows AMD64 executable. It tests and builds on native runners,
checks the binary's embedded Git tag version, packages the native archives and
creates a checksum manifest with a dependency SBOM. Configured publication signs
the checksums and publishes one GitHub Release with Conventional Commit notes.
A canary tag without configured publication still rehearses the native build and
retains artifacts.

## Repository profiles

Public repositories keep automatic hosted checks, CodeQL and Scorecard.
Private repositories use `profiles/private/` for the manual CI workflow, automatic
publication trigger and vh-adlc verification settings. Copy the hidden `.github/workflows/` and `.vh-adlc/` overlay directories
into the root of your new repository. Remove the public CodeQL and Scorecard workflows when GitHub-hosted security
features are unavailable in the private repository, and follow the visibility
conventions linked in `AGENTS.md`.
`bash scripts/local-verify.sh --private` adds a pinned Semgrep CE source scan.
Its findings are report-only, while scanner errors and missing coverage fail.

License: Apache-2.0.
