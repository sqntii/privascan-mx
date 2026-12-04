# Contributing / Contribuir

Thanks for your interest! / ¡Gracias por tu interés!

1. Fork the repo and create a branch: `git checkout -b feat/my-check`
2. Install dev dependencies: `pip install -e ".[dev]"`
3. Add your check in `privascan/checks.py` as a pure function that returns a `Finding`, and register it in `run_all`.
4. Add tests in `tests/` using HTML strings (tests must not hit the network).
5. Run `pytest` and open a Pull Request describing the legal or ISO reference for your check.

Issues and PRs are welcome in English or Spanish.
