# SELF-EDIT Paper 1 | Independent mathematical replay
14 December 2026. The review PDF gives the scientific decisions and 23 source links. Mathematical_appendix.md gives the exact arguments. No model, network access or graphics hardware is required. No code from the evidence ZIPs runs inside the independent scripts. No data ZIPs are redistributed.

## Verification

Extract this package. Place the four original evidence ZIPs, still zipped, together in an inputs subdirectory. Keep exactly one Paper1-S9C*, Paper1-S10A*, Paper1-S10B* and Paper1-S10C* ZIP there. Run these commands from the extracted directory. Use Python 3.11+ with assertions enabled. The scripts print JSON to standard output and progress to standard error. No checkpoint, installation or historical rerun is required.

    python -B families.py
    python -B online.py inputs saved_cuts.json
    python -B queues.py inputs
    python -B last_cell.py inputs
    python -B audit.py inputs

The first command is self-contained. Commands 2–4 require only the original S9C ZIP. Command 5 requires all four ZIPs and NumPy. All others use the standard library. The optional search.py requires NumPy and SciPy if you want alternative tangent multipliers. The bounds checker is independent of that solver. Leave the original saved_cuts.json file intact. If searching for alternative multipliers, save them under another name as UTF-8 and pass its path to online.py. In Windows PowerShell 5.1 avoid the default UTF-16 output redirection when saving JSON for reuse.

## Files and claims

- families.py and families.json check 1,000 values of t, 5,119 (t,s) settings and five exact finite decision problems under the random-deck rule. The small comparisons allow knowledge of totals for planning only and use a range of valid, deliberately simple tangent weights. These checks supplement the analytic proofs.
- online.py verifies saved_cuts.json on the supplied empirical counts. Compare with online_bounds.json. The upper_percent field is authoritative for the online relaxation. The prophet field grants per-cell future knowledge in a relaxed problem. The mean-path field is a search diagnostic only. It is invalid as an online bound. The 162 small checks compare scaled Bellman values to direct Fraction recursion and the exchangeable maximum formula to exhaustive order averages.
- queues.py recomputes all fixed-order optima and prefix witnesses in queues.json. For nonexcluded panels it charges N based on the census status independently checked by audit.py. last_cell.py verifies the simple approximation inequalities and emits last_cell.json. It averages over the four potential last-cell choices. No empirical repetitions are added.
- audit.py checks the four input digests, manifests, old/new table consistency, alignment ID digests, census statistics, pilot regression results, S9C boundaries, joint-plus-loss feasibility, S10A primal and dual certificates, S10B traces and S10C stop comparisons. It uses the included queues.json to verify feasibility of the optimal tuples and the per-policy upper inequalities. Recomputing their optimality requires queues.py. Results are in audit.json. The pilot fit uses double precision and a 1e-9 relative / 1e-12 absolute tolerance. Certificate decisions use exact integers or rationals. panel_table.csv is a convenience summary in fraction units. The pinned SHA-256 digests in audit.py identify the original inputs, without reliance on names or individual machine paths.
- supplied_runs.txt records the additional executions of the included original programs in an isolated directory. The historical S9C extraction, freeze and custodian were not run. Raw source prediction archives are absent. These files establish reproducibility conditional on submitted rows, not authenticity of upstream labels, chronology or external attestation.

## Interpretation

The original thresholds and their failure are unchanged. The new fixed-queue benchmark is conditional on each recorded within-cell order. The probability bound assumes independent uniform queues and no preview of item-level predictive information. Both concern strict joint exclusion and a census charge for unresolved cases. Randomization is a cost model. A valid exclusion still has to withstand every compatible binary completion. Reusing labels across replays, restricting the logical completion set to known counts, inserting a new stopping predicate or ranking individual items can invalidate the comparison. Distinct orders have shared observations. No real-time savings have been measured.

SHA256SUMS.txt covers every other package member. The ZIP's own SHA-256 is external to it.
