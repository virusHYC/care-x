# CI Checks

The repository is designed to run these offline-safe checks:

```powershell
python -m py_compile care_x\*.py scripts\*.py
python scripts\run_fixtures.py
python scripts\run_benchmark.py --skip-report
python -m unittest discover -s tests -v
python scripts\leak_scan.py
```

An active GitHub Actions workflow is not committed in the first public push because the initial token used for publishing did not have GitHub's `workflow` scope. Add `.github/workflows/ci.yml` later with a token that has that scope.

Suggested workflow:

```yaml
name: CI

on:
  push:
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - name: Compile
        run: python -m py_compile care_x/*.py scripts/*.py
      - name: Run fixtures
        run: python scripts/run_fixtures.py
      - name: Run benchmark
        run: python scripts/run_benchmark.py --skip-report
      - name: Run tests
        run: python -m unittest discover -s tests -v
      - name: Leak scan
        run: python scripts/leak_scan.py
```
