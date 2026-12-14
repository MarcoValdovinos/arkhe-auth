# Contributing to ARKHE-AUTH

We want to make contributing to this project as easy and transparent as possible.

## Our Development Process

ARKHE-AUTH uses Git and GitHub for version control and collaboration. All changes go through Pull Requests with mandatory review and 4 required status checks before merge.

## Pull Requests

We welcome your pull requests.

1. Fork the repo and create your branch from `main`.
2. If you've added code that should be tested, add tests.
3. If you've changed APIs, update the documentation.
4. Ensure the test suite passes (`pytest -v tests/`).
5. Make sure your code lints.
6. Sign your commits with GPG (`git commit -S`).

## GPG-Signed Commits

All commits MUST be signed with GPG. This is enforced by branch protection. See [GPG setup guide](https://docs.github.com/en/authentication/managing-commit-signature-verification).

## Issues

We use GitHub issues to track public bugs. Please ensure your description is clear and has sufficient instructions to reproduce the issue.

For security bugs, please use [GitHub Security Advisories](https://github.com/MarcoValdovinos/arkhe-auth/security/advisories/new) instead of filing a public issue.

## Coding Style

* Python 3.10+ with type hints where practical
* 4 spaces for indentation (Python standard)
* 88 character line length (ruff default)
* Run `ruff check .` before committing

## License

By contributing to ARKHE-AUTH, you agree that your contributions will be licensed under the MIT License in the root directory of this source tree.

## Code of Conduct

All contributors must follow our [Code of Conduct](CODE_OF_CONDUCT.md).
