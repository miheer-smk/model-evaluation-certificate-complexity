# SELF-EDIT Paper 1 independent audit

Internal review dated 7 December 2026. This contains unblinded aggregate results. Keep the whole package and its output away from future blinded reviewers. No checkpoint, raw responses, key, adjudicator packet, proposal source, model runner, or uploaded evidence archive is distributed here.

## Contents

- Review.md contains the full report in editable form. The paginated PDF is supplied separately.
- Decision_specification.md is the proposed single-page design for review before authorization. Page numbers refer to the PDF.
- audit.py reads existing archive bytes, never imports their code, and emits one JSON object to standard output. It has no model or network dependency.
- results.json records the executed replay including the optional supplemental inputs.
- design_check.py enumerates the four-view constraints and verifies the explicit schedules. It also checks the two-phase variance identity on all 210 nested samples from a seven-unit fixed panel. design_results.json is the executed output.
- sources.csv contains the linked reading list. SHA256SUMS.txt covers all other files in this ZIP.

## Offline replay

Use an existing Python 3.10+ environment with NumPy 2.x. The reviewer used Python 3.12.16 and NumPy 2.3.5 on CPU. Do not enable optimized Python or disable assertions. Extract this audit ZIP in its own directory. Place the three original evidence ZIPs unopened in an inputs subdirectory, with no duplicate matches. The script verifies the expected bytes. These are the exact filenames used in review.

- SELF-EDIT_Paper1_Astra_Review_Package(1).zip
- SELF-EDIT_Stage17A_Evidence29.zip
- SELF-EDIT_Stage18B_Evidence29.zip

From the audit directory run the following optional read-only replay. These commands write the numerical output to the terminal. They launch no inference, install nothing and contact no services.

```powershell
$ErrorActionPreference = 'Stop'
$env:OPENBLAS_NUM_THREADS = '1'
python .\design_check.py
if ($LASTEXITCODE -ne 0) { throw 'Design check failed' }
python .\audit.py .\inputs
if ($LASTEXITCODE -ne 0) { throw 'Replay failed' }
```

Use the verified interpreter for your current environment if python does not point to it. A successful replay prints JSON and returns exit code zero. The optional extras object is absent in a three-archive replay. To reconstruct the separate N4I sensitivity checks, supply one copy each of P1-N4D_Evidence_20261207-101840.zip, P1-N4H_Evidence_20261207-104536.zip and Paper1_P1-N4I_scoring_sensitivity.zip in a directory named extra, and append --extras ./extra to the audit command. Earlier owner-supplied copies were used for that check. On this system the main numerical results agreed exactly with and without those archives. Allow ordinary floating-point roundoff across BLAS implementations.

## Interpretation and scope

Each decision object uses the stored configuration distribution for a fixed 100-question panel. Independent means an independent column draw across questions, shared between the two models on each question. The covariance and squared-gap components are distinct. H1 to H3 are in that order. Input archive checks do not establish provenance beyond the stated hashes. Raw DOVE Parquets, original checkpoint manifests and new prospective data were not reconstructed.

For the Stage 18B choice diagnostic, label +1 means A, −1 means B, and 0 is a tie. The leave-one-group-out offset and affine fits use edited answers on other questions from the very same intervention. They are alternative explanations, not tests of future-edit generalization. The script verifies the plan source digests against constants recorded during the separate GitHub inspection. It does not fetch repository files. In the PDF, “gold” denotes solver-scored paired responses under the selected deployment contract.

The proposed estimator, approval thresholds, timing plan and candidate experiments are research recommendations. None was executed. The public repository and original artifacts were unchanged.
