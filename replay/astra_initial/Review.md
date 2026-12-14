# SELF-EDIT | Paper 1 | 7 December 2026
## Can we trust a measured improvement?
> **REVISE before GPU work.** The archive shows how a model can change while its accuracy stays fixed. It contains no prospective comparison showing that the proposed evaluator makes better decisions on unseen updates. I would reject a main-track methods submission in its present form.

The most informative intervention is a single, externally chosen Qwen matrix ablation. One fitted answer-letter offset predicted 91 of 96 edited choices when each source group was held out in turn. Two of the three apparent losses after averaging margins were ties. A simpler explanation survives nearly every headline diagnostic.

**The central question worth funding** is whether extra presentations improve estimates of actual gains and regressions enough to justify the gold answers they displace. Use direct, paired, independently scored responses as the target. Make the proposed layout statistics earn their cost as auxiliary measurements.

| Proposed contribution | Decision | What the record supports |
| --- | --- | --- |
| Intervention case study | GO | Publish the exact bounded observation with ties, model identity and the simple offset control. |
| DOVE covariance | REVISE | Useful external score analysis. Distinguish shared variation from uncertainty in the difference. |
| Exceptional residual share | NO-GO | H3 did not survive the reference comparisons. |
| Semantic scorer validation | NO-GO | The AI review left 161 of 192 judgments unresolved. |
| Cyclic crossing as novelty | NO-GO | Additive cancellation is cheaper. Existing work directly challenges rotation. |
| Update verification method | REVISE | Freeze one executable estimator, one deployment target and an equal-cost comparison. |
| Mechanism, self-repair or RSI | NO-GO | A reversible intervention establishes no autonomous diagnosis, repair or improvement. |

**Current novelty is low for the method and modest for the forensic case study.** Future potential is meaningful if a prospective result survives strong alternatives, or if the work identifies reproducible conditions under which extra evaluations waste compute. Neither assessment predicts acceptance.

---
# 01   /   Intervention evidence
## One lesion, two very different readings
The Stage 17A and 18B plans use Qwen2.5-1.5B-Instruct, revision 989aa7980e4cf806f80c7fef2b1adb7bc71aa306. In both archives only the recorded layer 21 MLP down projection changes. Its during-state digest matches 13,762,560 BF16 zeros. All 340 registered state records return to baseline. Each of the 192 original float32 logit vectors differs under intervention and is byte-identical after restoration. [1]

**Figure summary.** The A-minus-B margin increased on average for 23 of 24 source groups. Exact values appear in Stage18B.group_shifts in results.json.

**Stage 17A.** The four-option score stays at 95/96 with no legal argmax changes. Mean conditional negative log likelihood falls by 0.02291 nats, although 54 views worsen and 42 improve. Omitting case 9 reverses the mean to a 0.00211 increase. Keep case 9. This sensitivity is consistent with ceiling effects and one large confidence change. Stable top choices give little information about broader competence.

**Stage 18B.** There are 24 source groups, each with two variants and two layouts. The variants may ask substantively different questions. Strict accuracy is 70/96 in each state, with 64 stable hits, 20 stable misses, six gains and six losses. Thirteen choices change, including three transitions involving a tie. All ten direct letter switches are B to A. When A is correct, hits rise from 27 to 33 of 48. When B is correct, they fall from 43 to 37.

**Resolution.** Twenty groups have zero net change. Two gain and two lose one view each. A descriptive 20,000-draw source-group percentile bootstrap for the net change spans −4.17 to +4.17 percentage points. This describes resampling of a reused panel. Fully correct groups rise from six to seven, even as pooled-margin wins fall. Both summaries reweight threshold crossings. The independent intervention count is one. Neither a null net difference nor byte restoration demonstrates safety on other questions.

---
# 02   /   New retrospective diagnostics
## A one-number baseline explains most switches
For each view let x be the original A-minus-B logit gap and y the edited gap. Fit y = x + b on the other 23 source groups and predict the held-out group. Repeat for every group. The offset uses edited observations on other questions from the same lesion. It cannot forecast a never-observed intervention without calibration.

| Diagnostic from the archived vectors | Offset only | Affine, y = a x + b |
| --- | --- | --- |
| Exact edited choice, including ties | 91/96 | 91/96 |
| Actual changes flagged | 10 of 13 | 10 of 13 |
| All changes predicted | 11 | 11 |
| Reduction in squared shift error versus predicting zero shift | 54.33% | 71.27% |

Predicting the original choice unchanged gets 83/96. The full-sample mean shift is +1.327 logits. A preference for A, first position, or a joint formatting cue is sufficient to make an accurate prediction on many views. The additional affine improvement is compatible with altered confidence. Neither fit identifies a mechanism. The diagnostic and its selection were retrospective.

### What the 37 to 34 result hides
All 48 pairs of archived margins agree with the S4 replay. In 35 pairs the two target-oriented changes have opposing signs. RMS of the mean change is 0.7035 and RMS of the half-difference is 1.6296. The mean-margin rule has 37 positive, zero tied and 11 negative margins before, then 34 positive, three tied and 11 negative after.

The three lost wins are +0.3125 to 0, +0.3125 to −0.3125, and +0.1875 to 0. One prior negative also reaches 0. Giving ties half credit changes the net decline from three to 1.5 of 48. Counting only unambiguous sign reversals leaves one positive-to-negative reversal. Predeclare the operational tie rule and publish the entire transition matrix.

**Interpretation.** Selecting a random layout and taking the sign after pooling logits implement different prediction policies. They need not agree. A semantic repair or a decline in reasoning does not follow from either count. BF16 discretization is a plausible contributor to ties. The saved float32 outputs cannot reconstruct higher-precision counterfactual logits.

---
# 03   /   Evaluation failures and provenance
## What independently scored answers would add
**Stage 20A3.** The two sets of 12 thinking-enabled traces differ on every token sequence pair. All 24 outputs exhaust 2,048 tokens without closing the thinking block. Strict scores are 0/12 in both conditions. Mean repeated four-token window fractions are 58.76% and 62.93%, higher after editing on ten pairs. Legitimate repetition, censoring and decoding behavior compete with a looping explanation.

**Stage 20A4.** With thinking disabled and a 128-token cap, all 24 paired output sequences match exactly. Each side produces 20 valid formats and 11 strict hits. A more lenient manual reading can credit two additional answers on each side. Retain the original endpoint. Different instructions, limits and item mix make a causal thinking-mode contrast impossible. Identical greedy paths can coexist with changed probabilities. The checkpoint manifest referenced by the runner is missing. Neither run settles the linked weight-space result. In a separate audit Yang et al. report that disabling thinking recovered 93% of the gain they reproduced. That supports a decoding control, with no transfer of that number to these runs. [2, 3]

### The scoring audit reaches a different limit
N4H reports agreement of stored scores with the stored closest-answer versus key comparison across 1,528,800 rows. Recomputing equality after extraction cannot validate the extraction itself. The raw Parquets are absent. These are Llama 3.2 1B/3B on abstract algebra and formal logic, distinct from N5.

| Single AI review, after unblinding | Published 0 | Published 1 |
| --- | --- | --- |
| Judged correct | 0 | 12 |
| Judged incorrect | 16 | 3 |
| Unresolved | 80 | 81 |

I verified 192 response hashes and rebuilt the table. Removing nine reference-flagged pairs leaves two determinate disagreements. The 96 pairs cover 35 and 38 unique questions, with 12 pairs sampled per joint-score stratum per task. Neither 3/192 nor 3/31 estimates the population extraction-error rate. Ambiguity, reference defects, truncation and adjudicator mistakes remain viable explanations.

**Custody.** Keep this report and the replay output away from future blinded reviewers. For claims about semantic validity, independently solve the questions, obtain two blinded human judgments, adjudicate disagreements, retain unresolved cases and use known sampling weights with question-level uncertainty. A solver-only main paper can omit this extension.

---
# 04   /   External evidence and falsification
## The covariance survives. The ratio does not.
N5 compares Mistral-7B-Instruct-v0.3 and OLMoE-1B-7B-0924-Instruct on DOVE Lite. Each panel contains 100 questions by 3,822 configurations. There is no common parent model or assigned weight intervention here. The data support analysis of published decisions under a specific configuration distribution. [4]

Let A and B be the two correctness arrays, D = B − A, and R(X) remove row and column means and add back the grand mean. H1 averages within-row covariance. H2 averages R(A)R(B). H3 is Var[R(D)] / Var[D]. H1 equals H2 plus the covariance of column means. Two positive statistics are partly the same evidence.

| Reconstructed quantity | Professional law | School chemistry |
| --- | --- | --- |
| H1 | 0.008851 | 0.009356 |
| H2 and question bootstrap 95% interval | 0.007474 [0.00422, 0.01070] | 0.007497 [0.00447, 0.01054] |
| H3 and fitted R2 reference mean | 0.79674 / 0.79699 | 0.83462 / 0.83240 |
| H3 upper tail, R2, raw / Holm | 0.576 / 1.000 | 0.022 / 0.132 |
| H2 excess after removing ten largest contributors | 0.002901 | 0.003401 |

**N6.** Against independent Bernoulli, within-row random pairing and independent additive-logit fits, H1 and H2 exceed every saved reference draw. Across 18 upper-tail tests, 12 adjusted values are 0.018. No H3 comparison survives. Even pure exchangeable noise gives a residual-to-total expected sum-of-squares ratio of (99 × 3,821)/(382,200 − 1), approximately 0.990. A 0.5 threshold hardly constrains this large table.

**N7.** The top ten questions supply 63.5% and 57.9% of net H2. All single-question and eligible single-level deletion checks remain positive for excess. Within the law Roman-enumerator slice, excess is negative (−0.001252). The profile tests have Holm 0.002 each. These checks weaken a one-outlier account. Shared distractor cues, benchmark artifacts, extraction errors and model similarities all survive.

---
# 05   /   New finite-grid calculations
## Shared variation can cancel in a comparison
The N7 map is a complete 6 × 7 × 7 × 13 product of enumerator, separator, order rule and instruction. I projected the double-centered scores onto each factor subset, subtracting lower-order terms. For covariance, each orthogonal component contributes the average product of its two model projections. For gap variance it contributes the squared difference. The 15 terms sum back to each reported total.

| Post hoc, uniform stored configurations | Law | Chemistry |
| --- | --- | --- |
| Order alone, share of H2 | 80.11% | 14.38% |
| Enumerator × order alone, share of H2 | 6.57% | 42.30% |
| All terms involving order, share of H2 | 90.87% | 68.64% |
| Order alone, share of residual gap variance | 13.98% | 9.64% |
| All terms involving order, share of residual gap variance | 76.57% | 74.02% |
| H2 excluding both correct-first and correct-last | 0.008893 | 0.008758 |

All terms above interact with question identity. Covariance shares can be negative. An order rule sorts content and can change the correct position, adjacency or prompt length. It is not a randomized label treatment. Different configurations may render the same string. The weights describe stored columns, with duplicates receiving their stored mass.

### A same-cost comparison already available in the archive
Both models receive the same configuration on each of the 100 questions. With one common uniformly drawn configuration across questions, the pooled B-minus-A gap is reversed on 1,185/3,822 law columns and 1,123/3,822 chemistry columns. Drawing a configuration independently for each question reduces reversal probability from 31.00% to 24.43% and from 29.38% to 26.06%. I computed these probabilities by exact convolution of the empirical −1, 0, +1 row distributions, with ties separate.

**Sensitivity.** Excluding the two answer-aware orders gives 31.39% to 29.51% and 25.71% to 21.43%. These are design probabilities relative to the finite-grid mean. This comparison holds view count fixed. Token costs can differ. Deployment may require a fixed interface. Randomization changes the question being answered in that setting. There is no evidence here of false approvals of real edits.

---
# 06   /   Closest work on measurement
## Which contributions are already taken?
The relevant competition includes both the design of the questions and the decision made from them. A result can be new for a particular intervention while the evaluation rule remains standard. These are the most consequential overlaps I found through 7 December 2026.

| Closest work | Existing contribution | Implication for Paper 1 |
| --- | --- | --- |
| Yuan & Yuan, Rotation Is Not Enough [5] | Characterizes what cyclic averaging and audits miss. Compares reversal-closed, adjacency-balanced Williams designs at the same pass count. | Highest priority design competitor. Their reader and judge results do not establish effects on paired edits. Test that distinction directly. |
| Nowak et al., ABCD [6] | Separates label, position and few-shot effects. Uses uniform markers, generated answers and similarity matching. | Claiming first separation or robust evaluation is untenable. Charge generation and matching. |
| PriDe, SCOPE, GPS [7–9] | Estimate option priors, probe null-input bias, or select permutations to improve decisions. | Re-estimate priors per state. GPS changes the policy, so distinguish its accuracy from estimating a random-layout mean. |
| DOVE, PromptEval, Evaluation Scaling Law [4, 10, 11] | Factorial perturbations, sparse estimation across prompts, and diverse template allocation. | Compare sparse schedules that buy more independent questions. A dense grid alone has little novelty. |
| Brittlebench, worst-prompt analysis, Ok et al. [12–14] | Decompose variation, characterize tail performance, and separate instability from directional skew. | A single variance statistic or churn table cannot carry the contribution. Test incremental decision value. |
| Flaw or Artifact?, My Answer is C, Answer Matching, Hanna & Feng [15–18] | Scoring, first-token choice, label-free response and open-answer protocols can diverge. | Use a prespecified operational target and measure transfer. No protocol gets automatic authority over latent reasoning. |

**Publication status matters.** The November 2026 rotation result is a recent preprint. Its exact empirical scope needs independent reproduction before adopting its effect sizes. Its design challenge already applies mathematically to S4. The papers above study different targets. Match the target before declaring a baseline beaten.

---
# 07   /   Closest work on accepting an update
## A lower-bound gate is already a baseline
| Research line | Overlap | Remaining opportunity |
| --- | --- | --- |
| BRIDGE [19] | Uses cross-fitting and a lower bootstrap bound to screen false improvements. Includes a post hoc equal-acceptance comparison. | Measure added value of presentation information under a prospectively fixed budget. BRIDGE concerns a broader update setting. |
| Zhang, Wu & Qian [20] and Learn then Test [21] | Separate search from paired certification, test non-regression and fall back to the incumbent. | Compete against a genuine non-inferiority gate. A failure to find harm is a weak comparator. |
| Chen & Li [22] | Exact paired update auditing after incumbent selection under specified assumptions. | Use a clean paired test. If reusing selected incumbent scores, justify the selection model or split independently. |
| MUSCLE and Sheng & Lu [23, 24] | Negative flips, compatibility and incremental prediction of sample-level regressions over confidence or model drift. | Require gains over baseline margin, entropy, KL and likelihood drift on held-out updates. Sample risk and release risk are different. |
| Editing and locality studies [25–28] | Capability regression, realistic edit tests, locality and separate accounting of acquisition and retention. | Test targeted updates and non-target harm. An MLP lesion supplies a useful stress control only. |
| PPI, PPI++, judge and ranking extensions [29–32] | Correct a cheap proxy with sampled high-quality labels and estimate uncertainty. | Treat the estimator below as established methodology. Novelty must come from paired intervention evidence or a new allocation result. |

**Novelty judgment.** I did not establish an exact published duplicate combining paired weight interventions, randomized presentation, direct-answer correction and prospective cost-matched release decisions. That conjunction alone is too weak for a first-method claim. The defensible contribution would be a reproducible, quantitatively predicted boundary between useful and wasteful presentation measurement, with actual consequences for update decisions.

**Evidence standard.** I inspected accessible primary records and selected methods text. Some late-2026 comparisons rely on indexed abstracts or sections. The source ledger flags arXiv records. This review does not establish universal priority or full-code equivalence.

---
# 08   /   Mathematical audit of P1-S4
## Four views can remove additive effects
Use content-aligned, within-view centered legal logits z. For a fixed question write the paired change as D(c,p,l) = C(c) + H(p) + B(l) + I(c,p,l,context). Use zero-sum contrasts for the three main effects. If I is zero, any schedule taking each content once through each position and each label recovers C by averaging. Even tying label to position works for that limited purpose.

| Four-option schedule | Views | Rank of main effects out of 9 | Distinct directed neighbors out of 12 |
| --- | --- | --- | --- |
| Tied cyclic | 4 | 6 | 4 |
| Orthogonal four | 4 | 9 | 8 |
| Williams, tied labels | 4 | 6 | 12 |
| Williams, varying labels | 4 | 9 | 12 |
| Doubled Williams block | 8 | 9 | 12 |
| S4 crossed cyclic | 16 | 9 | 4 |

**Explicit comparator.** Encode content and view as two-bit integers c and i from 0 to 3. Let p = c XOR i and l = c XOR a(i), with a = [0,2,3,1]. All three factor pairs are balanced across the 16 answer rows. The nine centered main-effect columns have full rank. The four outputs from a single prompt remain correlated. This design cannot separate arbitrary interactions.

**What 16 buys.** Each content visits each position-label pair once. This cancels any content-independent joint nuisance g(p,l) in the centered linear average. Four additive-balanced views do not guarantee that. Neither schedule identifies a content-dependent interaction mean separately from C. Adding any zero-sum h(c) to C and subtracting it from I leaves all predictions unchanged. Even complete permutation coverage requires a definition of the effect.

**A concrete blind spot.** A target gains one logit only when immediately preceded by a particular distractor. Across cyclic orders the event occurs in 3/4 or 0 of views, versus 1/4 under a uniform order. All label rotations preserve this. A Williams block formed by adding 0, 1, 2 or 3 modulo four to [0,1,3,2] covers every directed neighbor once. This fixes this example only. [5]

### A finite design constraint verified in this review
Among all 24 Latin position squares normalized by content relabeling, six admit an orthogonal label square. All six cover only eight directed neighbors. All six squares covering twelve lack an orthogonal mate. Four views therefore cannot meet both exact balance goals under these assumptions. Full rank is weaker and achievable.

**Explicit schedules.** Read each four-digit row by content ID, with zero-based values. Use position rows 0132, 2013, 3201, 1320 and label rows 0123, 1032, 3210, 2301. For eight views repeat the position block and add two modulo four to each label in the second block. Now each position-label pair and each ordered neighbor occurs twice. Each content still sees only eight of 16 joint cells. This construction is a comparator. No combinatorial priority is claimed.

---
# 09   /   What the experiment can identify
## Choose a deployment policy first
S4 observes 16 of 24 × 24 possible order and label permutations per item. Random initial content order can make the marginal order uniform across randomizations. It leaves one cyclic orbit per item. Cyclic label shifts do not sample all label arrangements. For a uniform target, independently randomize the initial content and label mappings with full support, then freeze them. For a fixed product interface, keep that interface primary. Unnatural label orders are stress tests.

**Averaging is a policy choice.** With more than two answers, target minus the average distractor logit is linear. Target minus the strongest distractor, probability, strict accuracy and the sign of an averaged margin are nonlinear. A zero mean shift need not preserve any of them. Specify whether the product draws one layout, pools before deciding, or generates an answer. Measure the other policies separately. Report full-vocabulary legal mass, contextual tokenization, duplicated choices, ties, length and invalid outputs. Never pool raw logit scales across checkpoints.

### Operational endpoints
For update u and independently generated problem q, let Y0 and Y1 indicate solver-verified correctness of a fixed, no-options deployment response before and after. Fix the prompt, answer parser, decoding, maximum length and behavior on refusal before sampling. Count actual deployment timeouts as failures when that is the contract. Preserve a separate reason code. Broken references are a different problem.

Define gain G = (1 − Y0)Y1, loss L = Y0(1 − Y1), net effect D = G − L and churn G + L. Report gross loss per all questions and conditional loss among old hits, with their denominators. A high overall gain can coexist with unacceptable regressions on a protected slice.

**Unresolved outcomes.** For a well-defined binary latent endpoint with bounds [l0,u0] and [l1,u1], the difference lies in [l1 − u0, u1 − l0]. Loss lies in [l0(1 − u1), u0(1 − l1)]. These are identification bounds. Add sampling uncertainty separately. Keep ungradable references outside the binary construct with frozen handling and worst-case sensitivity. Do not silently change denominators across methods.

> A no-options response provides a reference for that deployment contract. It cannot certify semantic understanding. An intervention that helps multiple choice alone can be a genuine improvement for a multiple-choice product.

---
# 10   /   Proposed replacement for the feature list
## Measure the value of a second presentation
> **Primary hypothesis.** At the same measured cost, presentation features reduce joint mean-squared error for net change and gross loss on unseen updates by at least 10% against the strongest prespecified alternative. This is a proposed practical hurdle, independent of any safety tolerance.

S4 leaves feature selection, combination, scoring scale and threshold open. A proxy-only decision cannot identify a different response endpoint without a transfer assumption. Two interventions can have identical legal-label logits and different open generations. Anchor the proxy with a random subset of gold responses. Apply the following standard two-phase difference estimator separately to D and L. [29–32]

**Design.** Fix a finite panel of N questions. Draw n uniformly without replacement for cheap measurements. Uniformly subsample m of those n for paired deployment answers. For either outcome Y, let f be a fixed proxy that requires no gold labels from this panel. Use the average f over n plus the average of Y − f over m. Conditional on fixed records and frozen layouts, the estimator is design-unbiased. The residual term corrects systematic proxy bias.

**Exact variance.** Write S² for finite-population variance with denominator N − 1. The sampling variance is
**V = (1/n − 1/N) S²(Y) + (1/m − 1/n) S²(Y − f).**
The first term comes from the conditional mean over the first sample. The second is the mean conditional variance of the residual correction. For stratified draws, sum stratum variances with squared stratum weights. Require fresh units or a valid dependence-aware derivation if this design changes.

**Fair test.** If the same money buys d direct gold pairs, direct variance is (1/d − 1/N) S²(Y). A proxy helps only if its residual variance ratio is below (1/d − 1/n)/(1/m − 1/n), for m < n. With N = n = 128, d = 64 and m = 48 the ratio must be below 0.60 to break even, or 0.54 for a 10% improvement over direct. These are illustrative counts. With cheap short outputs a direct census can dominate immediately.

**Boundary.** This addresses estimation on the panel. It does not by itself control false approvals, characterize unseen items or prove a mechanism. The next two tests separate those questions.

---
# 11   /   Minimum decisive test of the estimator
## Spend the first budget on falsification
**Freeze one candidate.** Use the orthogonal four with independent randomized starting maps. Form per-view paired strict correctness. Set the proxy vector to one half the mean of (net change, gross loss) over the four views. This fixed shrinkage is a deliberately simple starting choice. A fixed intercept cancels in the estimator. Use the same coefficient for competing schedules. Any learned shrinkage or logit model must be fitted on separate development updates and frozen before evaluation.

| Design element | Minimum diagnostic panel | What invalidates the test |
| --- | --- | --- |
| Items | 128 fresh, independently sampled problems per update from a frozen mixture of two solver families, e.g. integer constraints and finite-set logic. One wording per independent instance. | Template or instance overlap with development, ambiguous distractors, or adapting after seeing outcomes. |
| Updates | Six independently drawn temporary deltas, two per stratum. Use attenuation, norm-matched perturbation and previously frozen task-directed changes. Exclude active selection by test performance. | Treating six scales of one delta as independent. If no targeted change is available, restrict conclusions to stress tests. |
| Scores | Collect the full paired gold reference once for the research comparison. Isolate it from proxy builders. Freeze one cost point with d = 64 direct pairs, then price feasible n,m using disjoint timing data. | Cost chosen using held-out errors, reference leakage, repeated labels counted as new items or failed states discarded. |
| Decision | Compare J = V(net) + V(loss) to direct and the strongest eligible simple alternative per update. Require J at most 90% of the best rival, strictly smaller, with no larger loss variance than direct. | If direct variance is zero there is no room to win. Record a non-win, report event counts and label the sensitivity limit. |

Calculate J from full frozen panel moments, with predictions committed first. Choose integer allocations on development data only. The full reference is a research expense shared by the comparison, never free input to a simulated method. Every simulated method pays for the gold pairs it actually sees. This screen tests a necessary economic premise of the proposed replacement. Release performance is a separate claim.

---
# 12   /   What would decide the original question
## Test false approvals on independent updates
The six-update screen can kill a costly estimator early. A win on all six, with independent draws and a fixed win definition, has probability at most 1/64 if the average success probability is at most one half. This follows by multiplying the six probabilities and using the arithmetic–geometric mean inequality. Power is only 26% at a common 80% win probability. A mixed result is weak evidence. Shared fitted parameters, hand-picked deltas or clustered edits invalidate a naive binomial interpretation unless independence holds conditionally.

### Smallest direct challenge I would trust as a screen
**Use 12 independent pairs of candidate updates.** Each block shares a baseline and task mix. Sample both candidates under a frozen rule, blind their order, and require each evaluator to nominate one. The reference uses separately generated solver items, a fixed deployment contract and no input to the nomination. One choice per pair fixes approval rate at 50%. Predeclare the simple comparator on development data. No post hoc choice of rival, operating point or favorable pairs.

**Freeze the outcome.** A reference-good update must exceed the minimum gain and stay below the gross loss ceiling. A reference-bad update demonstrably violates at least one. Others are indeterminate. Score each nomination on this reference. Both-good, both-bad and identical nominations convey no directional advantage. Keep them in the ledger. Bound the result by assigning each unresolved nomination its feasible best and worst value consistently across methods.

**Readout.** For exactly 12 determinate discordant blocks, at least 10 wins gives one-sided exact sign p = 0.0193 under an exchangeable equal-win null. With fewer discordances use the actual count and the exact tail, never divide by all 24 candidates. Require a one-sided p below 0.05 and at least two fewer bad picks out of 12 even under adverse resolution. Test adverse assignments for both criteria. Freeze the 12 blocks without extending until significant. Reverse advantage rejects the proposed superiority. Low discordance or unstable reference classification is inconclusive.

This tests **ranking at a matched quota**, with no real deployment. It is the smallest direct screen recommended here, not a certified release test. Use already scored candidates only if they remain genuinely untouched for this protocol. A useful negative paper would explain when direct paired scoring wins and predict that result out of sample.

---
# 13   /   Decision validity and uncertainty
## Approval needs its own operating point
**Choose the tolerances before outcomes.** Let g be the owner’s minimum worthwhile gain and r the maximum gross loss. A defensible illustrative stress specification is g = 0.02 and r = 0.05, both absolute fractions. These are proposals, not measured noise levels. If such tolerances are infeasible, report the detectable range or keep the task exploratory. Do not relax the limits after examining the held-out cases.

**Absolute decision.** For a single fixed update, approve only if a valid one-sided lower bound for net effect exceeds g and an upper bound for gross loss is below r on every required slice. Reject if a complementary bound demonstrates a violation. Otherwise abstain and retain the incumbent. An intersection-union approval test can use level 0.05 for each required condition for one fixed conjunction. Simultaneous reporting, selecting among many updates and repeated looks require additional control. Use independent selection data and Holm or a prespecified sequential design.

**Reference standard.** On independent, equally weighted solver items, invert exact binomial bounds for gain and loss counts with a simultaneous error allocation. Subtract opposite endpoints to bound net change conservatively. Use the corresponding finite-population hypergeometric bounds when sampling a fixed bank. Treat both directions of the independent reference decision jointly. For proxy estimates require valid design-based bounds, e.g. separate bounded without-replacement bounds for the proxy and residual means with a split error budget. A low variance estimate alone cannot justify release.

**Power reality.** Zero regressions in 32 independent questions gives an 8.94% one-sided 95% upper bound. Zero false approvals in three independent approvals gives 63.2%. Even perfect records need 29 and 59 approvals to put that bound below 10% and 5%, respectively. These examples assume identical independent Bernoulli trials. Clusters, multiple slices and subgroup coverage can raise the requirement.

**Report every denominator.** Separate bad approvals per approval, approvals per bad update, bad approvals per candidate, false rejections among good updates and abstentions. Coverage is the fraction decided. It differs from the approval rate. Always-reject achieves no useful approvals and has undefined conditional risk. Show risk at matched approval rate, matched decision coverage, and expected loss under fixed owner costs. Keep the quota test separate from the absolute decision.

---
# 14   /   Baselines, ablations and costs
## Give the simplest evaluator a fair chance
| Priority | Competitor or ablation | What it rules out |
| --- | --- | --- |
| Mandatory | Direct paired solver scoring on as many distinct questions as the budget permits. Add a stratified direct allocation by baseline difficulty when that information is affordable. | Extra layouts displacing more useful answers. Include all baseline scoring and stratum construction costs. |
| Mandatory | Single canonical, one independently randomized view per question, tied cyclic four, Williams four, orthogonal four, four random orders. | Effects of averaging, adjacency and crossing. Use the same content IDs, context and shared layouts across states. |
| Mandatory | Raw paired gains and losses, simple margin or entropy, held-out affine shift, likelihood and KL drift, equal-cost uncertainty gate without layout features. | Generic confidence and response priors already account for the signal. Fit the affine model on paid calibration observations. |
| Cost permitting | Eight balanced views, S4 cyclic 16, 16 independently sampled layouts, Williams × label rotations. Compare matched item sets and matched budgets separately. | Added interaction coverage justifying the extra passes. Use noncyclic orders and paraphrases unseen during fitting. |
| External methods | PriDe, ABCD, SCOPE, GPS and sparse PromptEval where applicable. Add incumbent fallback and BRIDGE-style screening for update selection. | Distinguish replicated methods from adaptations. A different response policy is a separate deployment comparator. |
| Diagnostic | Remove logit features, label crossing, loss constraint or abstention individually. Shuffle alignment as a deliberate negative control. | Identifies which component changes decisions. Invalid mappings are sanity checks, never the flagship baseline. |

**Budget.** A budget of 512 paired MCQ views can buy 512 × 1, 128 × 4 or 32 × 16. For independent questions with random layouts, variance of an average is approximately (L times between-question variance plus within-question variance) divided by the number of views, when L views are used per question. Repetition can lose precision. Balanced allocation or shared setup can change the comparison.

Record paired prefill tokens, generated tokens, padding, GPU seconds, wall time, failed attempts, evaluator costs and any annotation minutes. Price cached and uncached incumbents separately. Sample layout schedules once before observing either state. For nonlinear timing, use measured complete batches. Enforce the same cap, with no free calibration.

---
# 15   /   Research roadmap and feasibility
## Stop when the evidence cannot improve
**1. Revise the protocol now.** Freeze the deployment contract, costs, tolerances, candidate sampling law, independence units, development splits and decision rules. Keep all current evidence exploratory. Require a verifier to reconstruct every choice from frozen inputs. Stop if there is no operational use for open answers or no independent update family. If the real target is MCQ, use withheld layouts sampled from that deployment distribution instead.

**2. Check whether the extra measurements can pay for themselves.** Only after authorization, price one paired short answer and the competing paired MCQ schedules using disjoint development prompts. A full proxy census costing the entire direct budget is ineligible. For other allocations require at least two gold pairs and n > d. Verify contextual label tokenization, exact no-op and restoration, finite logits, BF16 effective deltas and all unrelated state. Stop on any integrity failure. Record zeros, timeouts and no-effect cases. Do not search for a stronger lesion on test outcomes.

**3. Test the predictor and decision separately.** Use the six-update screen and the fixed nomination challenge on independent draws. Only expand a predictor if it clears its cost criterion consistently. For an ambiguous screen report the uncertainty and plan a new study only if power and cost justify it. Do not convert previously used data into confirmation. The proposed 4,096-view pilot has no open-answer comparator and cannot determine the false-approval claim.

**4. Confirm only a surviving result.** Freeze the estimator and compare with the strongest development-selected rival on an entirely withheld checkpoint family, a new intervention family and disjoint question generators. Include genuine targeted changes, locality items and negative controls. Report each family separately. Require the direction to hold on both families and a prespecified paired confidence bound on the pooled practical advantage. Simulate joint power for the primary outcome and all required gates using development event rates and plausible cluster dependence. Target at least 80% joint power before fixing sample size.

**Feasibility.** For the six-update screen, a four-view census on 128 items per update costs 6,144 MCQ state views plus 1,536 direct generations before controls, baselines or reuse. These are counts, not measured GPU time. Use the existing laptop sequentially, short contexts and minimal batches. Only consider larger checkpoints on the Spark with separate capacity and service headroom. No result here depends on Spark availability.

---
# 16   /   Scientific scope and publication
## What could make this paper distinctive?
**Mechanistic route.** On held-out questions, test whether the change in the clean down-projection output predicts the signed next-token shift. Compare a fixed readout along the A-minus-B unembedding direction with an intercept, baseline margin and layer-norm controls. A direct logit projection omits downstream computation. Test necessity and rescue with a separately authorized, randomized activation control and a matched unrelated layer. A full exact restoration is an integrity check. It is not mechanistic mediation.

**Predictive route.** Separate zero-post-edit prediction using baseline activations and a known delta from cheap post-edit screening, and both from retrospective explanation. Use scoring rules for probability estimates, calibration curves and the cost of each signal. Hold out entire update mechanisms. If a simpler calibration removes the advantage, drop the incremental claim. Keep weight interpretation as a separate research program.

**Cross-model route.** Begin with the archived dense 1.5B family only if locally verified. A 0.5B sibling tests capacity within Qwen. It cannot establish cross-family replication. Use a distinct dense family for that claim. Defer MoE until the measurement survives. Distinguish routed exposure, changed capacity and changed evaluation cost if MoE is eventually studied. Use fixed or operator-applied reversible deltas throughout.

### Titles matched to the evidence
**Current case study** — “Equal Accuracy, Different Answers After a Transformer MLP Ablation.” Suitable for an evaluation or interpretability workshop after provenance cleanup. Avoid a generic new-metric claim.

**Preferred prospective paper** — “When Do Extra Prompts Help Verify Language Model Updates?” A strong ACL or EMNLP submission would establish operational validity, an informative negative boundary and independent replication. Findings or TMLR fit a narrower rigorous study. NeurIPS Evaluations & Datasets would require a reusable, well-licensed multi-update resource or broadly validated protocol. ICML or ICLR needs a general methodological or mechanistic advance beyond applying a known estimator.

**Calendar, verified 7 December 2026.** ICLR 2027 paper submissions closed 25 September. ACL 2027 lists 4 January for ARR. ICML 2027 lists 14 January for abstracts and 22 January for papers, AoE. I would skip a deadline that forces premature confirmation. TMLR uses rolling submissions and lists 4 January 2027 for reopening after its December pause. Use the NeurIPS 2026 track as a scope guide only. Recheck future calls, anonymity, artifact rules and disclosure requirements before submission. [33–37]

---
# 17   /   Evidence ledger
## What was verified and what is still missing
**Scope.** I read the package index and S4 design first, then inspected the evidence and source. The public repository snapshot at 345011aad1e84c73dad27b5898f370975369bc38 covers earlier stages. I matched the two public Stage 17A and 18B runner hashes to the recorded plan source hashes. The public release is narrower than the attached records. The S4 replay checks ZIP integrity and internal agreement but only reports the archive digest. It does not require an external digest match. Several checks use Python assertions. For a release evaluator, require anchored digests and fail closed even under optimized Python. I used the supplied original vectors and their plans for the replay. The weight-space blog describes an external agent and a different evaluation protocol. [1–3]

**Independent calculations.** The companion script verifies the compact package digest, 141 inventoried members plus the index and manifest by whole-archive hash, both 295-entry original manifests and plan approval digests. It reads all 576 saved vectors, checks selected state transitions and scores, reconstructs the Stage 20 strict outcomes, reconciles the blinded-response hashes and replays the N5 question intervals. I recomputed the N6 tail and Holm values from the supplied 999-draw reference arrays. I did not regenerate N6 simulations. I refit N7 probabilities and regenerated the two 999-draw profile permutations. I checked S4’s archived margins and independently enumerated layout designs.

**Recovered supplemental material.** In addition to the supplied files I located prior copies of N4D, N4H and the N4I sensitivity archive that the package index marked unavailable. N4H matches the listed archive digest. Both input digests match those embedded in the N4I script. Recalculation gives 8,532 and 915 favorable individual bit changes to tie the model rankings, and lower bounds of 9,481 and 14,325 changes to erase positive within-question covariance. If all tie-making errors lay in the 00 stratum, 12 draws miss all with probabilities 63.50% and 95.28%. These are hypothetical sensitivities, with no observed error rate implied.

**Limitations.** No source Parquets, independently verified raw generator-to-score mapping, complete checkpoint bytes, signed time history, independent human adjudication or prospective S4 outcomes were established here. Hash consistency does not prove chronology, model execution, question validity or absence of adaptive choices. Aggregate replay code contains no private key, response text or raw model files. Do not share the unblinded report with future adjudicators.

---
# 18   /   Technical notes for the coordinator
## Which numerical claims travel?
**Paired precision.** For the same independently sampled configuration per question in both models, the variance of the sample-mean difference drops by 2 H1 / Q relative to independently drawing one configuration for each model. On these grids that is a 6.02% reduction for law and 5.55% for chemistry. Shared covariance is useful here. It does not imply high power to detect an edit. For a single configuration shared across questions, additional cross-question covariance terms enter. These two kinds of pairing are easy to confuse.

**Exact finite-grid calculation.** In law the uniform mean gap is −3.135 points. Its standard deviation is 8.90 points with one shared column and 5.26 with independent per-question columns. Chemistry gives −3.110, 9.46 and 5.64 points respectively. Shared-column ties occur on 190 and 197 columns. Independent-column ties have probabilities 6.35% and 6.06%. The convolution makes no distributional assumption about correctness beyond the specified sampling of stored columns. Generalizing beyond that population does require assumptions.

**Reference diagnostics.** N6 random pairing destroys shared format structure. R0 and R2 use fitted probabilities, so simulated tail areas depend on model adequacy and nuisance fitting. N7 compares whole-question profiles within 4 × 4 joint accuracy bins. Matching difficulty coarsely does not ensure exchangeability. Questions can differ in distractors, template susceptibility or answer positions. The full-grid excess subtracts the covariance of fitted projections from the observed covariance. The profile statistic instead multiplies the two projected residuals after fitting. Cross terms differ. Never report them as duplicate estimates.

**Verification frontier.** Request the precise DOVE input shards, revision, hashes, scorer and matching code before claiming upstream reproduction. Check duplicated rendered prompts, order aliases, reference validity and answer-aware ordering. For the external checkpoints recover the referenced file manifest, tokenizer, generation configuration and original-to-edited tensor diff. These requests should not block a solver-only design with separate evidence.

**Immediate action.** Replace the S4 feature list with a frozen one-page decision specification. Decide which interface is being protected, price its paired gold answers and adopt the break-even inequality before allocating a single confirmatory view. If direct verification wins, retain that negative result. Page 20 gives a draft specification. No inference, training, checkpoint download, weight mutation, source modification or external submission was performed for this review.

---
# 19   /   Proposed decision specification
## A cost-matched test of update verification
> **Draft for owner and coordinator review. No execution authorized.** The values below are assumptions that make the proposed test falsifiable. Freeze or replace them before collecting outcomes.

**Product.** A deterministic, solver-verified short answer without options. Commit the question generators, difficulty mix, solver, two independently checked implementations for disputed keys, output grammar, generation cap and decoding settings. Fix ordinary format errors, refusal and truncation as deployment failures. Quarantine defective references under a frozen rule and publish bounds. Separate the source group, update recipe, target and random seed across development and confirmation.

**Candidate.** For each paired four-option layout use strict unique legal argmax after mapping back to content. Report ties separately. Use the four-view orthogonal schedule on page 9, with independently seeded initial content and label maps. For both net change D and gross loss L set f to half the per-item mean MCQ outcome across the four views. Estimate each endpoint by mean(f on n) plus mean(Y − f on m randomly nested gold items). Freeze the integer allocation before scoring held-out outcomes. Use the same evidence budget and proxy shrinkage rule across schedules.

**Comparators.** Choose one strongest rival by development error from direct solver, one random view, tied cyclic four and Williams four, adding other eligible controls from page 15 before freeze. Compare every eligible method descriptively. Use complete paired timing inclusive of setup, retries, tuning and generation. An unaffordable method cannot be the winner. Compare with direct gold even if a different rival wins development.

**Screen.** In six independent update panels test the exact finite-panel variance criterion on page 12. Six wins advance the method. Mixed outcomes are inconclusive. If every eligible proxy allocation is dominated on all six panels, stop this version. Treat zero-event panels as uninformative and retain them. Do not top up the series after inspecting outcomes.

**Decision challenge.** Use 12 new independent two-update blocks. Set illustrative g = 0.02 and r = 0.05. Nominate the candidate with the larger minimum of estimated D minus g and r minus estimated L. Break exact ties with a committed fair coin shared across methods. Apply the same rule to the rival. Use independently generated paired gold items for reference classification, simultaneous bounds over all reference decisions and adverse handling of indeterminate cases. Apply the directional test on page 13. No candidate is deployed.

**Before freeze.** Record the target-update population, generator and checkpoint digests, transaction scope, seeds, hardware cap, allocations, reference size, numerical tolerances and independent custody. If reference precision is unaffordable, drop the release claim. Preserve all no-effects, invalidations and failed attempts.

---
# 20   /   Linked reading list
## Evidence, design and response validity
The links below distinguish research articles, preprints and primary project records. Venue labels refer to proceedings inspected or supplied by the publisher. An arXiv link identifies the version consulted and does not exclude subsequent publication. Select a row to open its source.

### Project records and independent context
- [1. SELF-EDIT · Pinned public tree and historical runners](https://github.com/miheer-smk/Self-Edit/tree/345011aad1e84c73dad27b5898f370975369bc38)
- [2. RikiyaT · Weight-space programming, primary project article](https://rikiyat.github.io/blog/weight-space-programming/)
- [3. Steering Out of the Loop · Weight-space programming and reasoning · arXiv 2611.38097](https://arxiv.org/abs/2611.38097)
- [4. DOVE · Large-scale multi-dimensional predictions · Findings of ACL 2025](https://aclanthology.org/2025.findings-acl.611/)
### Presentation design and limited budgets
- [5. Yuan & Yuan · Rotation Is Not Enough · arXiv 2611.40896](https://arxiv.org/abs/2611.40896)
- [6. Nowak et al. · ABCD, All Biases Come Disguised · ICML 2026](https://proceedings.mlr.press/v306/nowak26a.html)
- [7. Zheng et al. · Large Language Models Are Not Robust Multiple Choice Selectors · ICLR 2024](https://arxiv.org/abs/2309.03882)
- [8. SCOPE · Stochastic and Counterbiased Option Placement · arXiv 2507.18182](https://arxiv.org/abs/2507.18182)
- [9. Guided Permutation Scoring · Findings of EMNLP 2026](https://aclanthology.org/2026.findings-emnlp.1290/)
- [10. Polo et al. · Efficient multi-prompt evaluation of LLMs, PromptEval · arXiv 2405.17202](https://arxiv.org/abs/2405.17202)
- [11. The Evaluation Scaling Law · EMNLP 2026](https://aclanthology.org/2026.emnlp-main.62/)
- [12. Brittlebench · Quantifying LLM robustness via prompt sensitivity · arXiv 2603.13285](https://arxiv.org/abs/2603.13285)
- [13. On the Worst Prompt Performance of Large Language Models · arXiv 2406.10248](https://arxiv.org/abs/2406.10248)
- [14. Ok et al. · One Bias Score, Two Factors · arXiv 2610.20993](https://arxiv.org/abs/2610.20993)
### Scoring and construct validity
- [15. Flaw or Artifact? Rethinking Prompt Sensitivity in Evaluating LLMs · EMNLP 2025](https://aclanthology.org/2025.emnlp-main.1006/)
- [16. My Answer is C · First-token probabilities and text answers · arXiv 2402.14499](https://arxiv.org/abs/2402.14499)
- [17. Answer Matching Outperforms Multiple Choice for Language Model Evaluation · arXiv 2507.02856](https://arxiv.org/abs/2507.02856)
- [18. Hanna & Feng · Accuracy and Order Sensitivity Diverge Under Label-Free Strategies · arXiv 2608.11947](https://arxiv.org/abs/2608.11947)

**Search scope.** Targeted searches covered option-order designs, multiple-choice scoring, prompt sampling, evaluation under fixed budgets, model editing, negative flips and update certification. Claims of absence would require a broader systematic search. Recheck late preprints and exact implementations at protocol freeze.

---
# 21   /   Linked reading list
## Update decisions and statistical methods
### Acceptance, risk and prediction
- [19. Sunaryono · BRIDGE, an acceptance gate to block false improvements · arXiv 2610.29515](https://arxiv.org/abs/2610.29515)
- [20. Zhang, Wu & Qian · Certifying Model Upgrades with Slice-Wise Non-Regression · arXiv 2609.13714](https://arxiv.org/abs/2609.13714)
- [21. Angelopoulos et al. · Learn then Test · arXiv 2110.01052](https://arxiv.org/abs/2110.01052)
- [22. Chen & Li · When the Winner’s Curse Protects · arXiv 2611.41071](https://arxiv.org/abs/2611.41071)
- [23. MUSCLE · A Model Update Strategy for Compatible LLM Evolution · Findings of EMNLP 2024](https://aclanthology.org/2024.findings-emnlp.430/)
- [24. Sheng & Lu · No Universal Signal Predicts Sample-Level LLM Regression · arXiv 2608.13607](https://arxiv.org/abs/2608.13607)
### Model editing and locality
- [25. Should We Really Edit Language Models? · NeurIPS 2024](https://proceedings.neurips.cc/paper_files/paper/2024/hash/370fa2e691f57eb319bc263a07dad4a5-Abstract.html)
- [26. The Mirage of Model Editing · Revisiting Evaluation in the Wild · ACL 2025](https://aclanthology.org/2025.acl-long.745/)
- [27. Are We Evaluating the Edit Locality of LLM Model Editing Properly? · arXiv 2601.17343](https://arxiv.org/abs/2601.17343)
- [28. Beyond Update Counts · A Control Map for Evaluating Test-Time Model Updates · arXiv 2610.36109](https://arxiv.org/abs/2610.36109)
### Auxiliary labels and statistical efficiency
- [29. Angelopoulos et al. · Prediction-Powered Inference · arXiv 2301.09633](https://arxiv.org/abs/2301.09633)
- [30. Angelopoulos et al. · PPI++, Efficient Prediction-Powered Inference · arXiv 2311.01453](https://arxiv.org/abs/2311.01453)
- [31. Efficient Inference for Noisy LLM-as-a-Judge Evaluation · ICML 2026](https://proceedings.mlr.press/v306/chen26cq.html)
- [32. Statistically Reliable LLM-Based Ranking Evaluation via Prediction-Powered Inference](https://arxiv.org/abs/2606.05308)
### Venue policies and dates as of the review
- [33. ACL 2027 · Main conference call](https://2027.aclweb.org/calls/main/)
- [34. ICML 2027 · Call for papers](https://icml.cc/Conferences/2027/CallForPapers)
- [35. ICLR 2027 · Call for papers](https://iclr.cc/Conferences/2027/CallForPapers)
- [36. Transactions on Machine Learning Research · Journal and current notices](https://jmlr.org/tmlr/)
- [37. NeurIPS 2026 · Evaluations & Datasets call, historical scope](https://neurips.cc/Conferences/2026/CallForEvaluationsDatasets)

**Review status.** Internal scientific advice for the owner and coordinator. The unblinded aggregates make this unsuitable as an instruction sheet for independent annotators. Prospective choices in this review are recommendations. None has been preregistered or run.
