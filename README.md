# When Hindsight Overstates the Value of Early Stopping in Model Evaluation

**Model evaluation certificate complexity · SELF-EDIT Paper 1**

*A theory-led investigation of exact proxy exclusion, sequential label acquisition, and the gap between hindsight certificates and attainable online savings.*

[Research question](#research-question) · [Theory](#mathematical-framework) · [Results](#empirical-results) · [Reproduction](#reproduce-the-results) · [Evidence](#repository-guide) · [Limitations](#scope-and-limitations)

> **Research artifact · manuscript in preparation.** The original practical efficiency hypothesis failed its frozen independent-archive test. The current study investigates mathematical reasons for that failure. Proofs, executable code, negative results and replay evidence are retained for scrutiny. This repository does not represent an accepted paper or institutional endorsement.

## Research question

Auxiliary signals can reduce the variance of estimators of model-update behavior, but determining whether those signals are useful may itself require expensive evaluation. We study the inverse problem: **when can an auditor soundly exclude a predefined family of proxy estimators without observing all reference outcomes?**

Finding a small certificate with complete hindsight does not imply that a sequential auditor can discover it cheaply. We formulate an exact finite-panel certificate, analyze its discovery complexity, and investigate the gap on archived language-model evaluations.

| Research scale | Key finding |
| --- | --- |
| 12 DataDecide panels · 26,652 paired rows | Frozen practical targets failed: 3.58% macro label savings |
| 240 frozen reveal-order replays | 0 observed false exclusions; 7/12 panels excludable at census |
| 960 exploratory policy replays | Best tested adaptive ordering: 5.96% macro savings |
| Constructed panels of arbitrarily large size | Hindsight saves a constant fraction; optimal expected online savings are Θ(1) labels under stated assumptions |

Rows reuse benchmark items across training trajectories. Reveal orders share the same outcomes; these counts are not independent trial counts.

![Exact one-sided proxy-audit workflow](figures/01_certificate_workflow.svg)

**Figure 1.** The joint certificate tests every compatible completion of unread outcomes. It excludes only the specified estimator family, not the model checkpoint or its deployment.

## Mathematical framework

Let a fixed panel contain old and new binary correctness labels. Old correctness and a fixed partition nested within it are available without additional cost. Define the two-dimensional outcome

$$
Y_i=(\mathrm{new}_i-\mathrm{old}_i,\;\mathrm{old}_i(1-\mathrm{new}_i)).
$$

Its coordinates capture net correctness change and regressions. In old-correctness stratum $h\in\{0,1\}$, let cell $j$ have size $n_j$ and flip count $z_j$. Let $H_h$ denote the stratum size and $t_h=\sum_{j\in h}z_j$ its total flips. Within-cell and stratum-level scatter are

$$
W_h=\sum_{j\in h}\frac{z_j(n_j-z_j)}{n_j},\qquad B_h=\frac{t_h(H_h-t_h)}{H_h}.
$$

The reference design samples directly within the two old-correctness strata, with proportional allocation and the recorded integer rounding. For $d=\lfloor N/2\rfloor$ and a joint variance target $\rho=0.9$, the rescaled gap is

$$
G(z)=\sum_{h=0}^{1}(1+h)(W_h-a_h B_h),
$$

where $a_h$ is determined by the finite-population sampling design. The exact coefficients, estimator class and separate loss-variance guard are specified in the [mathematical appendix](replay/astra_final/Mathematical_appendix.md).

A partially observed transcript induces integer intervals for the flip counts. For the joint predicate, exclusion is justified if and only if the minimum of $G$ over all compatible completions is strictly positive; zero ties do not exclude. Full-panel cell means provide an oracle lower bound on residual variance, not a score learned without access to outcomes.

### Theoretical contributions

| Result | Statement and scope | Primary proof / code |
| --- | --- | --- |
| Exact exclusion | Concavity gives a corner minimum when $0\leq a_h\leq1$. Dynamic programming supports arbitrary fixed cells and the separate loss-variance guard. | [Theory](replay/s10c/THEORY.md) · [Verification](replay/s10c/verify.py) |
| Hindsight–online separation | A four-cell family has guaranteed hindsight savings approaching at least $2/7$ of the panel; optimal expected online savings are $\Theta(1)$ labels under uniform within-cell locations and unrestricted logical completions. | [Proof D](reviews/SELF-EDIT_Paper1_Proofs%281%29.pdf#page=4) · [Family replay](replay/astra_final/families.py) |
| Matching rates | A related family parameterized by distance $s$ from the decision boundary has $\Theta(s)$ optimal expected online saved labels. For $s=o(N)$ the online fraction vanishes while hindsight retains a constant fraction. | [Proof E](reviews/SELF-EDIT_Paper1_Proofs%281%29.pdf#page=5) |
| Finite-panel bounds | Exact optimum over recorded within-cell queues and a rational tangent / optimal-stopping relaxation for independent random queues. | [Queue optimizer](replay/astra_final/queues.py) · [Expected-bound code](replay/astra_final/online.py) |
| General approximation | Uniform random choice of the last of $K$ fixed queues achieves at least $\mathrm{OPT}/K$ expected saved cost for a monotone certificate. | [Proof G](reviews/SELF-EDIT_Paper1_Proofs%281%29.pdf#page=6) · [Replay](replay/astra_final/last_cell.py) |

![Analytic hindsight and online bounds on the constructed family](figures/02_asymptotic_separation.svg)

**Figure 2.** Analytic bounds, not measured performance. A deterministic auditor can be forced to query the complete panel on an adversarial placement. Under the specified random-location model, the expected online saved fraction vanishes even though hindsight can save a constant fraction. This is a separation in **labels saved**, not an unbounded ratio of total costs. See [the proof appendix](replay/astra_final/Mathematical_appendix.md) for the precise assumptions.

## Empirical results

### Independent-archive validation (S9C)

We used archived instance-level raw cloze predictions from [AI2 DataDecide](https://huggingface.co/datasets/allenai/DataDecide-eval-instances), pinned to revision `23f3b2e186ca6c39026e3efa00e4af397680c075`. Common training steps were selected across the three seeds within each size before inspecting later-checkpoint outcome statistics.

| Model size | Seeds | Earlier → later step | Benchmarks |
| --- | --- | --- | --- |
| 150M | 2, 14, 15 | 18,750 → 37,500 | ARC Challenge, BoolQ |
| 750M | 2, 14, 15 | 13,750 → 27,500 | ARC Challenge, BoolQ |

Each trajectory contributes 1,172 ARC Challenge and 3,270 BoolQ items. Six trajectories yield 26,652 paired rows. The later steps are common saved checkpoints, not necessarily each trajectory's final checkpoint.

| Frozen acceptance criterion | Observed | Outcome |
| --- | ---: | --- |
| Valid panels | 12/12 | Pass |
| Incorrect exclusions observed | 0 | Pass |
| Macro savings ≥ 15% | 3.5841% | **Fail** |
| Increment over separate bounds ≥ 10 percentage points | 2.8965 pp | **Fail** |
| Positive incremental savings across both tasks and both sizes | All four marginal groups | Pass |

No replay stopped by halfway. Unresolved runs are charged their full census cost. [Frozen protocol](replay/s9c/protocol.json) · [S9C summary](replay/s9c/summary.json).

### Hindsight versus attainable savings

![Macro label savings for policies and mathematical benchmarks](figures/03_savings_comparison.svg)

**Figure 3.** Solid bars show replayed policies. Outlined bars denote mathematical benchmarks with different information-access assumptions; they are not deployable baselines. Macro averages give every panel equal weight.

| Method / benchmark | Macro label savings | Interpretation |
| --- | ---: | --- |
| Separate bounds | 0.69% | Baseline |
| Random ordering | 3.58% | Frozen validation |
| Balanced ordering | 3.54% | Exploratory |
| High-gap ordering | 3.90% | Exploratory |
| Random last-cell policy | 4.64% | Retrospective control |
| Adaptive ordering | 5.96% | Exploratory |
| Optimal interleaving of recorded queues | 10.90% | Exact hindsight optimum for those queues |
| Independent random queues | ≤12.2511% | Certified upper bound in expectation (rounded upward) |
| Unrestricted hindsight | 16.7539%–16.7783% | Certified range, not online performance |

The recorded-queue optimum and the fresh random-queue expectation bound both fall below the original 15% target. This limits the value of further queue-interleaving heuristics within those restrictions; it does not rule out additional informative item-level signals. The expectation bound is not a bound on the probability of passing a finite 20-order test.

![Panel-level savings and mathematical limits](figures/04_panel_savings.svg)

**Figure 4.** Five panels remain nonexcludable even at census. The remaining seven exhibit hindsight-to-online gaps. Purple intervals are certified hindsight bounds, not statistical confidence intervals.

[Panel table](replay/astra_final/panel_table.csv) · [Adaptive replay](replay/s10b/summary.json) · [Exact queue results](replay/astra_final/queues.json) · [Rational bound certificates](replay/astra_final/online_bounds.json) · [Figure provenance](figures/README.md).

### Earlier evidence and negative results

The original study investigated presentation and scoring sensitivity. In the S7E development pilot, direct-answer accuracy changed from 57/64 to 58/64. The selected single-view proxy had 4.35215× direct-evaluation variance at its chosen allocation; the best affordable fixed single-view and four-view allocations had ratios 1.63463× and 3.31104×. The subsequent 36-panel external regression analysis covered 62,586 archived paired rows, with 12,178 gains and 3,671 losses; all 35 improving panels still contained losses. These are developmental and motivational findings, not a novel discovery of correctness churn or causal evidence of controlled interventions.

The [claim ledger](EVIDENCE_MAP.md), [S9A reassessment](reviews/SELF-EDIT_Paper1_S9A_Reassessment%281%29.pdf) and [historical archives](history/local_inputs/) retain the failed approaches and their original acceptance thresholds.

## Reproduce the results

### 1. Core mathematical and statistical replay (CPU)

Python 3.11+ with assertions enabled; the recorded release environment used Python 3.13.5. Use an isolated environment. From a fresh clone:

```sh
git clone https://github.com/miheer-smk/model-evaluation-certificate-complexity.git
cd model-evaluation-certificate-complexity
python -m venv .venv
# POSIX: source .venv/bin/activate
# PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -B reproduce.py --out repro-output/final
```

The full replay verifies the release manifest, recomputes the asymptotic family, last-cell guarantee, evidence audit, online expectation bound, exact queue optima and independent mathematical checks. `--quick` skips the expensive full queue optimization. Use a fresh output directory per run. No GPU, checkpoint download or model inference is required after dependencies are installed. Original evidence ZIPs remain byte-preserved.

The recorded local release run passed the full mathematical and historical replay: [replay status](provenance/local_verification/replay_status.json). Its raw-source flag is false because raw-data regeneration is a separate checker (step 3), whose own report passed.

### 2. Earlier external-data replay

The original S9A review archive is under `history/local_inputs`; the S8 draft is in `evidence/review_packages`. Obtain the external results outside the release repository:

```sh
# From the repository root; keep this checkout beside the artifact.
git clone https://github.com/jiashengsally/llm-regression-signals.git ../llm-regression-signals
git -C ../llm-regression-signals checkout ce974d7bedebe3b12af6ba354b0eebabc9d3dd28
python -B reproduce.py --out repro-output/history --quick --history --external-results ../llm-regression-signals/results
```

Historical replay checks the source CSV identities, including CRLF normalization. Some earlier raw DOVE and blinded-review inputs remain restricted; the old historical snapshot is not completely reproducible from this release alone.

### 3. Raw DataDecide → paired rows

The [raw-source verification report](provenance/local_verification/raw_source.json) records **12/12 matched panels and all 26,652 paired rows reproduced** in the local release run. Retrieve the 5,117,565,111-byte archive and both request files from the pinned revision:

- [dclm-baseline.tar.gz](https://huggingface.co/datasets/allenai/DataDecide-eval-instances/resolve/23f3b2e186ca6c39026e3efa00e4af397680c075/models/dclm-baseline.tar.gz)
- [arc_challenge-requests.jsonl.gz](https://huggingface.co/datasets/allenai/DataDecide-eval-instances/resolve/23f3b2e186ca6c39026e3efa00e4af397680c075/requests/arc_challenge-requests.jsonl.gz)
- [boolq-requests.jsonl.gz](https://huggingface.co/datasets/allenai/DataDecide-eval-instances/resolve/23f3b2e186ca6c39026e3efa00e4af397680c075/requests/boolq-requests.jsonl.gz)

Keep these raw files outside Git. The archive SHA-256 is `772d4cf75f058820e01809e1221cb7b710665a742309f8e66c70c072b7fcd87e`. Request hashes are in the [download manifest](provenance/request_download_manifest.json). Allow disk space for the source archive and temporary selected nested archives.

```sh
python -B verify_raw_datadecide.py --archive /path/to/dclm-baseline.tar.gz --requests /path/to/requests --out repro-output/raw_source.json
```

Create the output parent directory first. The checker verifies source and nested archive identities, requests, stored raw argmax/correctness, old gaps, IDs, partitions and all saved pairs. The historical frozen runner under `replay/s9c` contains Windows-specific paths and needs adaptation for direct execution on another machine. Exact ordered option text cannot be independently recovered from the prediction records; the result is conditional on the upstream mapping.

### 4. Regenerate the figures (optional)

```sh
python -B figures/generate.py --check
python -B figures/generate.py
```

The figure generator uses the Python standard library and committed result tables. It needs no new data, packages or inference. [Figure inputs and interpretation](figures/README.md).

## Repository guide

| Start with | Contents |
| --- | --- |
| [Evidence map](EVIDENCE_MAP.md) | Claim-to-file ledger and experimental status |
| [Final scientific review](reviews/SELF-EDIT_Paper1_Final_Review%281%29.pdf) | Independent assessment, bibliography and interpretation |
| [Proofs PDF](reviews/SELF-EDIT_Paper1_Proofs%281%29.pdf) · [editable appendix](replay/astra_final/Mathematical_appendix.md) | Statements, constructions and derivations |
| [replay/](replay/) | Implementations, numerical results and mathematical checks |
| [evidence/](evidence/) | Original immutable evidence archives |
| [history/](history/) | Development experiments and historical snapshot |
| [provenance/](provenance/) | Source identities, local verification and replay environment |
| [figures/](figures/) | Vector graphics, regeneration code and figure provenance |
| [RELEASE_SCOPE.md](RELEASE_SCOPE.md) | Original release policy, withheld inputs and sharing considerations |

**Integrity and history.** The [release manifest](RELEASE_SHA256SUMS.txt) and [handover manifest](HANDOVER_SHA256SUMS.txt) cover the current presentation and evidence. The [original sealed handover commit](https://github.com/miheer-smk/model-evaluation-certificate-complexity/tree/38e923254ce0125cc0ebba3c1bcf7625e9a2e3a5) remains available with its original manifests. The [earlier SELF-EDIT snapshot](https://github.com/miheer-smk/Self-Edit/tree/438035a959c8a511515746fec163811095738575) is also preserved. The presentation update changes no original proof, experiment code, result or evidence archive.

## Scope and limitations

- Exact exclusion concerns the declared estimator family and sampling comparator, not arbitrary proxies. The separate loss guard is about **variance of estimated loss**, not a cap on actual regressions.
- The random-queue bound assumes independently and uniformly ordered cells and no extra within-cell predictive information about unrevealed labels. Counts used in proofs are not a logical promise available to the auditor.
- The 12 panels share benchmarks and trajectories. S10A/B/C and later analyses reuse S9C outcomes and are retrospective or theoretical, not new independent confirmation.
- Savings are measured against an equal-unit-cost full proxy-validation census. They do not establish wall-clock savings, deployment safety, or lower total cost than ordinary half-panel direct estimation.
- Raw extraction and archived mathematical replay passed the recorded local checks. Upstream correctness judgments, exact ordered option text, historical access chronology, mathematical priority and independent human proof scrutiny remain limitations.

## Research context and attribution

The closest research areas include prediction-powered and stratified inference, auxiliary-signal evaluation, multifidelity estimation, deterministic curtailment, decision-tree/certificate complexity, and stochastic Boolean function evaluation. The [final review's bibliography](reviews/SELF-EDIT_Paper1_Final_Review%281%29.pdf) and [initial source list](replay/astra_initial/sources.csv) identify the prior work. The contribution under investigation is the **specific variance-exclusion formulation and its mathematical and empirical limits**, not the generic novelty of concavity, dynamic programming or certificate complexity.

This is a research artifact rather than a published citation record. Cite the original datasets and upstream work when reusing results, identify the repository commit, and specify the information-access model. Source-specific rights and historical withholding restrictions remain applicable; no blanket license or institutional endorsement is assigned. AI-assisted scientific and mathematical reviews are retained for provenance and human scrutiny.
