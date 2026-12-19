# Repository instructions

Read the personal conventions at
https://github.com/vhco-pro/docs/blob/bde4301e1da4e73f3fb564a1323dcaa6310819f0/AGENTS.md
and follow the relevant task routes there. Read coding, testing, GitHub Actions,
delivery, repository security and shared delivery before changing this pipeline.

## Product profile

This public template supplies a minimal working Rust CLI with shared CI and CD.
A consumer replaces the sample CLI and product profile with its own application.

## Local verification

- Run `bash scripts/local-verify.sh` from the repository root on Linux x86_64.
- Private repositories use `bash scripts/local-verify.sh --private` and the
  manual CI profile. The optional Semgrep report requires Docker.
- Enable the repository hook with `git config core.hooksPath .githooks` after
  installing the toolchain and check utilities.
- Keep Cargo dependencies locked and run actual fixture checks for pipeline changes.

## Repository maintenance

Use the [maintenance settings](.vh-adlc/maintenance.yaml) for `vhco-pro/template-rust-app`.
Its owner approved apply mode for the applicable GitHub security settings.
When creating a repository from this template, set its own repository identity
and use check mode until its owner approves applying settings.
