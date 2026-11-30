# HansePack – Factory brief Session 8: change CR-02, shipping rule HP-V2 (customer task)

Customer: HansePack Handelsgesellschaft (fictional) · Project config: `projects/quotation-02-t8.json` · Task ID `CUST-002` · Change CR-02, customer issue #8
Source: client brief `task sheets/session-06-08/Client_Brief_HansePack_en.md` ("Announced change CR-02"), task sheet S8 section 1, HP-AC08.

## Task for this run

Change **`quotation/pricing.py`** in the product checkout `client-02-quotation` from rule version HP-V1 to **HP-V2**.
Only this file is written. Everything in it that is not named under "What changes" stays exactly as it is.

## Customer change (verbatim)

> From now on, shipping costs EUR 15.00 below EUR 400.00 goods net after discount, and is free from exactly EUR 400.00. Discounts, rounding, items and validation remain unchanged.

## What changes

1. Shipping: **1500 cent** if the goods net after discount is **below 40000 cent**, otherwise **0 cent**.
   The threshold is checked on the goods net after discount and before shipping; exactly 40000 cent is free.
2. Total = goods net + shipping (formula unchanged, only the shipping value is new).
3. Rule version **HP-V2**: the returned quote has `"rule_version": "HP-V2"`, the default of the `rule_version`
   parameter of `calculate_quote` is `"HP-V2"`, the CLI `main()` defaults to `"HP-V2"`, and only `"HP-V2"` is accepted.
   Any other rule version (including `"HP-V1"`) raises `QuoteError`. The runtime does not need a V1/V2 selector;
   HP-V1 stays available in Git (tag `HP-V1`).

## What must not change

- Line values: unit price, list amount, discount tiers, discount (ROUND_HALF_UP), line net, goods net.
- Validation E01–E10 and its error messages, no type coercion, no SKU aggregation.
- Catalogue loading through `quotation.catalog`, function names and signatures, keys and key order of the returned dict.
- Imports, `QuoteError`, the CLI behaviour apart from the default rule version, and the module/function docstrings
  (update only the words that name the rule version).

## Rules

1. Integer cents only, no float, no euro conversion.
2. Standard library and `quotation.catalog` only. No file access to `fixtures/HansePack_Referenzfaelle.json`, no network, no LLM, no imports from the Factory.
3. Do not hard-code customer case IDs or expected values.

## Checks (by the team, not by the agent)

`python -m pytest tests -q` in `client-02-quotation`. The HP-V2 tests were written before this run (product PR #14):
on the input state they give 138 failed / 58 passed, because the current code rejects `"HP-V2"`. After the change all
tests must pass, including `test_hp_ac08_lines_and_discounts_unchanged_from_hp_v1` (lines identical to HP-V1) and
`test_hp_ac08_validation_unchanged_under_hp_v2` (E01–E10). The human gate explains at least Q06, Q10 and Q11:

| Case | Goods net after discount | Shipping HP-V2 | Total HP-V2 | Why it matters |
|---|---|---|---|---|
| Q06 | 45000 (list 50000, 10 % discount) | 0 | 45000 | threshold after discount |
| Q09 | 36000 (list exactly 40000) | 1500 | 37500 | list at threshold, goods below |
| Q10 | 40000 | 0 | 40000 | exactly at the new threshold |
| Q11 | 38750 | 1500 | 40250 | just below the new threshold |