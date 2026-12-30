# Testing

Use Python 3.11 or newer for the version checker and install PyYAML for
the manuscript tests. The site workflow uses Python 3.12 and PyYAML 6.0.3.
From the repository root in a virtual environment, run the following commands.

```bash
python3 -m pip install pyyaml==6.0.3
python3 -m unittest discover -s tests -v
```

CI in `.github/workflows/` invokes the test suite. Keep tests deterministic,
offline, and based on real files or crafted temporary fixtures.
