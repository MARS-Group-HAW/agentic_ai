# Cross-session tools (safe to share with students)

All tools use the Python standard library, except public pytest checks, and make **no network calls** unless you explicitly run public tests against your local HarborFlow API.

- `scripts/build_factory_passport.py`: `python scripts/build_factory_passport.py INPUT.json --output factory_passport.md`; compiles **user-supplied evidence**. It does not claim to verify GitHub references and does not invent missing values.
- `scripts/reconcile_ci_credits.py`: audit explicitly identified CI run rows against a GitHub Actions CSV export; one credit per actual run. If a team records only bulk CI totals without run IDs, the tool intentionally flags the lack of auditability.
- `scripts/score_rubric.py`: validate all 16 rubric values (10/5/0, 5/3/0) and sum sections. A human must still determine each of four learning objectives and the final daily assessment.
- `public_blackbox/test_smoke_public.py`: minimal **student-safe** HTTP smoke check, not a substitute for your own tests or instructor hidden tests.

The Factory Passport is intended to make learning progress visible, **not** to add administration. Teams should link existing GitHub evidence, not invent new reports or infer inflated productivity claims. Credits are a course abstraction, not money or a margin calculation.
