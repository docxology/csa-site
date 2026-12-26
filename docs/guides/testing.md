# Testing

Tests live under `tests/` and run with:

```bash
python3 -m unittest discover -s tests -v
```

CI in `.github/workflows/` invokes the test suite. Keep tests deterministic,
offline, and based on real files or crafted temporary fixtures.
