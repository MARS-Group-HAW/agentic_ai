# Public smoke test

Start the student product on a **fresh local DB**, then:

```bash
HARBORFLOW_URL=http://127.0.0.1:8000 python -m pytest 03_TOOLS/public_blackbox -q
```

This only verifies that API, basic in-process state, and the 120-minute critical threshold work. It does **not** substitute for the independent customer reference suite, own tests or withheld instructor acceptance. Never run on production data.
