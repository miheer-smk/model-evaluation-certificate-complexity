# SELF-EDIT | S9A offline replay

Read Proof_and_protocol.md for derivations, design limits and the proposed independent study. This package contains the retrospective calculations only. It excludes raw records and checkpoint files. Scripts use Python 3.10+ standard library. Keep assertions enabled. No inference, external requests or uploaded code execution.

## Reproduce on Windows or Linux

Extract this ZIP to a fresh directory. From that directory put the original S8 protocol ZIP and S9A review ZIP under inputs. Keep exactly one file matching each original pattern. Use an unchanged checkout or source archive of https://github.com/jiashengsally/llm-regression-signals/tree/ce974d7bedebe3b12af6ba354b0eebabc9d3dd28 . Put its results directory alongside the scripts as results. It must contain the original 36 results_*.csv files. No environment installation is required with a suitable Python already available.

    python -B check_bounds.py
    python -B replay.py inputs results
    python -B stream.py results
    python -B compare.py results
    python -B ceiling.py results
    python -B exact.py results

Use python -B replay.py inputs for submitted S7/S8 analyses alone. The second through fifth commands write JSON to stdout. Their saved equivalents are replay.json, orders.json, comparison.json and ceiling.json. The last command checks the included stopping records against the CSVs using exact arithmetic on counts. It uses the stored scores as parsed floating-point values only for defining median bins. At a census stop, N includes both last-item exclusions and unresolved runs. Positive tests are strict.

The first ZIP SHA-256 required by replay.py is b3ceb44be840cb0c356e53cf0c03d4bbb14ea31f3470f1b7453b2db1877c6d7f for the S8 draft. S9A requires 815cd27be5b73b9732060743de27d8f68c3401b80c102fb4c9ebe02912d4c5d1. The audit validates nested manifest entries and all pinned external CSV SHA-256 digests. The count of CRLF reconstructions depends on local checkout settings. Floating roundoff may vary by Python version. A checksum mismatch or failed assertion invalidates that replay.

## Interpretation

- replay.json includes S7E subset analyses. Its auxiliary price tables compare against uniform direct. The key free_vs_strat and dom fields compare against old-hit stratification, a stronger reference.
- orders.json and comparison.json report the same 20 orders per panel. A pair in stops_separate_coupled gives labels charged under separate extrema followed by joint optimization. Use means within each panel, then across panels.
- ceiling.json uses no new outcomes. max_fraction is an upper bound on potential label savings for this joint certificate. It is not a realized gain.
- See checks.txt for local verification output. This software is scoped to the documented inputs. The archive reader may inspect complete labels for retrospective verification. It is unsuitable for prospective custody. It does not download, process or test DataDecide.
