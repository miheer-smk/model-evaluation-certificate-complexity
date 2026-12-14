# SELF-EDIT Paper 1 | Technical companion to the reassessment

14 December 2026. Sections 1–4 use existing evidence and fixed-panel mathematics. Section 5 proposes a separate test. It has not run. The two new bounds are candidate contributions for independent scrutiny. No claim of priority is established.

## 1. Scope of the negative result

Let Y = (new − old, old × (1 − new)) for binary hits. T is the trace of the sample covariance (denominator N−1). Each loss contributes to both coordinates. This is a choice of utility. A trace improvement need not improve each coordinate or any particular linear combination. Report loss variance separately. All probabilities in the design calculation concern random item sampling on a fixed, fully specified panel.

Draw a simple random sample of n items without replacement. Draw m items uniformly inside it. Estimate mean Y by the n-item mean of f(X) plus the m-item mean of Y−f(X). Conditional on the larger sample the expectation is its Y mean. The expected within-sample covariance of Y−f(X) equals its panel covariance. Total variance gives

    J = (1/n − 1/N)T + (1/m − 1/n)U ,   U = trace Cov(Y−f).
    Jdirect = (1/d − 1/N)T ,   budget n×price + m ≤ d.

Fixed f and fixed sample sizes matter. Fitting or choosing a proxy on these outcomes can invalidate that design argument. Taking realized mean price as a constant ignores variable tokens and overhead. The S7E tables price each paired view incrementally. Strictly positive incremental price forces m<d. If U≥T, J≥(1/m−1/N)T. The strict worsening needs T>0. If price≥1 then n<d and even U=0 fails. Zero direct loss variance requires constant loss residual for m<n. Equality of zero joint variances cannot count as an improvement.

For fixed cells X, decompose residual scatter into within-cell scatter plus scatter of cell residual means. The first term is unchanged by f and the second has minimum zero at the cell means. These means use unavailable labels. They give an optimistic lower bound. They do not authorize adaptive fitting on the evaluation sample. With one gain in a cell of k, within scatter is 1−1/k and total is 1−1/N. Hence Umin/T = N(k−1)/[k(N−1)]. At S7E k=39 or 5. In the four-view case enumerate d<n≤64 and m≤32, taking the largest (32−m)/n at which J≤0.9 Jdirect. It is 1/54 at (54,31). All 15 nonempty subsets have oracle J above direct at recorded prices. No assertion extends to unlabeled logit gaps, free text, different bins or stratified sample designs.

S7E checks pairwise balance of content, label and position. Cyclic shifts preserve circular neighbors even under relabeling. The old S4 design remains a diagnostic for specific nuisance effects. It cannot identify changes in an unobserved direct endpoint without a transport assumption. The earlier two-phase correction remains design-valid. Its chosen signal failed. Near-ceiling arithmetic, the one-event panel, tied low-precision scores, formatting, task changes and noisy costs are all alternatives to general proxy failure.

## 2. Exclusion against a competitive direct design

The archived analysis uses a different signal. Suppose old hits and confidence are already available for all items at zero incremental price, and each new score costs one. Fix d=floor(N/2). Split by old hit h. Stratum size is H_h, written H locally. Use d1=floor(d H1/N+1/2), d0=d−d1 and independent simple random sampling without replacement within strata. Require H≥2 and 1≤d_h≤H. The new confidence feature is the indicator that **old** confidence exceeds the median within its old-hit stratum. Median ties go low. Cell membership must be known before new labels. The original external signal is conf_old. This is a conditional cost scenario, not a finding about the S7E direct-answer task.

In a cell of size n_j let z_j count flips, and z_h sum over the stratum. Write

    W_h = Σ_j z_j(n_j−z_j)/n_j
    B_h = z_h(H−z_h)/H
    C = 1/d − 1/N
    J* = C Σ_h (1+h) W_h/(N−1)
    Js = Σ_h (H/N)² (1/d_h−1/H) (1+h) B_h/(H−1).

Each flip has vector (1,0) for h=0 and (−1,1) for h=1. Thus the trace weights are 1 and 2. The loss-only analog uses weights 0 and 1. J* gives the proxy a free census, optimal fixed cell values and m=d direct observations. This minimizes the nested uniform oracle variance even among nonnegative prices because Umin≤T and J=(1/m−1/N)Umin+(1/n−1/N)(T−Umin). A stratified or adaptive estimator lies outside this exclusion. Four-cell stratified direct is a real alternative, not included in the oracle claim.

Rescale J*−0.9 Js by (N−1)/C. Set

    a_h = 0.9 (H/N)² (1/d_h−1/H)(N−1) / [C(H−1)]
    G = Σ_h (1+h)(W_h−a_h B_h).

An unfinished cell has z_j in [observed flips, observed flips + unseen]. All integer completions are possible absent further restrictions. For 0≤a_h≤1, write W−aB=(1−a)W−a(B−W). W is concave in counts. B−W = Σ n_j(z_j/n_j−z_h/H)² is convex. A concave function on a box attains its minimum at a vertex by convex decomposition. These corners are integral. Different strata minimize independently. Evaluate four corners per stratum for two nonempty cells. Repeated endpoints are harmless. With a fixed partition, a shrinking feasible set makes the minimum monotone. This justifies offline binary search. A live audit must only read the requested prefix.

A strictly positive minimum excludes every fixed cell score from meeting the joint threshold. Otherwise report unresolved. This is sharp for the strict oracle inequality, not for the conjunction with the loss guard, strict improvement at zero variance, learnability or a given paid proxy. At zero Js report the degenerate comparator explicitly. No positive deployment recommendation follows. If the coefficient condition fails, do not silently apply this corner proof. Charge a census or use separately validated exact enumeration.

**Weaker sound baseline.** For each stratum minimize W term by term at interval endpoints and independently maximize B by clipping floor(H/2) to the feasible total interval. This relaxes the shared-label constraint. Its lower bound cannot exceed the true minimum. Comparing both rules on the identical reveal sequence isolates the gain from enforcing one common completion. A generic exhaustive optimizer of the same target should stop at the same time. The benefit over that optimizer would be computational only.

## 3. An order-independent lower bound on the work

Assume two nonempty cells per old stratum. Set w=n_0/H, let r0,r1 denote within-cell fractions unseen, and let p0,p1 denote the possible final flip rates. The interval of p0−p1 has width r0+r1. One endpoint must have absolute value at least (r0+r1)/2. This choice is attainable with integer completions. Since B≤H/4 and B−W=H w(1−w)(p0−p1)², in each stratum one completion satisfies

    W−aB ≤ H/4 × [(1−a) − w(1−w)(r0+r1)²].

Choose those completions together. A strictly positive minimum therefore requires

    Σ (1+h)H w(1−w)(r0+r1)² < A = Σ (1+h)H(1−a_h).

The unseen total u is at most Σ H max(w,1−w)(r0+r1). Cauchy–Schwarz gives

    u² < A × Σ [ H max(w,1−w) / ((1+h) min(w,1−w)) ].

The right side depends only on known sizes, allocations and the variance target. Convert the strict inequality to an integer upper bound on saved labels. Across these 36 panels it ranges from 31.72% to 33.60%. Every valid exclusion under this joint-only, free-oracle criterion needs at least 66.4% revealed. This is a necessary bound. Attainability is not assumed. It applies to arbitrary adaptive reveal orders, although it does not constrain a test that uses additional assumptions, a known positive price, a narrower family, the loss guard or an allowed error probability. Proof of concept for sharpness in a balanced stratum follows by taking equal unseen fractions and half of observed labels flipped in each cell. Opposite endpoints then saturate both inequalities within that stratum. Matched integer counts and equality in Cauchy–Schwarz require separate checks.

A useful extension follows immediately. For any richer fixed partition that refines the same two bins per stratum, its within-cell scatter can only fall for each completion. Excluding that larger family cannot be easier. The same necessary reveal bound still applies using the coarse sizes. This observation does not require searching more partitions on the archived outcomes.

## 4. Independent numerical checks

The replay reads supplied values and recalculates outcomes. No checkpoint was loaded or timed. Exact rational calculations check all 720 prefix boundaries and predecessors for both rules, given the frozen membership from the recorded scores. The original acceleration uses floating arithmetic and a 1e−9 positive margin. Recheck rationally before any future exclusion. On tiny synthetic cases, 202 eligible settings agreed with exhaustive minimization across 25,084 integer completions. Another 48 sampled settings were outside the sufficient coefficient condition. Price ceilings matched 280 enumeration tests. The one-event identity passed all k for 2≤N≤64. The 20 orders quantify sensitivity, not experimental replication. For the 36 archives only, the pooled saving was 17.86% and the equal-panel saving was 17.39%. The latter is primary. This is post hoc development analysis.

## 5. Proposed independent test, pending review

1. First ask whether anyone would otherwise pay to validate this proxy class over an entire pool. If the only goal is to estimate a mean at d=N/2, use the direct stratified design. Do not spend more than d to decide whether to use it.
2. For a validation study, register one AI2 DataDecide archive, models/dclm-baseline.tar.gz, repository revision, file SHA-256, extraction logic and full eligibility manifest before inspecting new correctness. The source card documents the schema. Exact coverage and option provenance in this archive remain to be checked. Stream the tar locally without extracting the full repository. Hold back new labels in a separate process. A pre-scored public archive supports a blinded replay, not prospective model generation.
3. Select 150M and 750M, the lowest three common numeric seed IDs and tasks arc_challenge and boolq. For each size and seed take the intersection of the two tasks’ step lists. Select sorted zero-based positions floor((k−1)/2) and k−1 for k≥2. Require distinct checkpoints. Report six shared trajectories and twelve panels. Stop on missing coverage. Do not replace a task, seed or failed pair after viewing outcomes.
4. Match task, native_id and evaluation variant one-to-one, with identical ID sets, task/version, correct choice and ordered options verified from upstream metadata or the original task definition. Require a reproducible key and mapping. A repeated task hash alone does not prove identical rendering. Validate that metrics.acc_raw equals the recorded raw predicted index matching the key. Use the archive tie convention, retaining ties and reporting their count. Require finite scores. Use the old gap between the largest two model_output.sum_logits, including ties at zero. No new scores enter the partition. Abort on missing provenance or inconsistent records. The external endpoints are cloze accuracy, not free generation.
5. Use panel name results_dclm_SIZE_SEED_OLDSTEP_NEWSTEP_TASK.csv with numeric IDs and steps in base 10, SIZE equal to 150M or 750M and TASK as above. Use row_id = original native_id converted to string. Sort by SHA-256 of UTF-8 filename|row_id|seed, raw digest ascending. The first seed is S9A-v1 and the remaining 19 append -1 through -19. Fix all rows, hashes and code before reveal. On a tie in digest sort by row_id. Test every prefix using exact rational comparisons. For unsupported sizes, empty cells or coefficients, record the failure, charge N and exclude no score. The supplied archive replay programs illustrate the calculations. They are not the blinded custodian or a DataDecide loader.
6. Compare full validation, separate extrema and joint corners with identical access. Record first valid stop or N, total operations and wall time. Check every final decision against an independent census formula. Also compute uniform direct, cached two-stratum direct and positive proportional four-cell direct with largest remainders and lexicographically larger cell first on equal deficits. Include a continuous competitor to expose the limits of binning. For each reveal order take the first p=ceil(d/5) as a paid pilot. Regress each Y on an intercept, old hit, standardized old gap and their interaction by minimum-norm least squares using pilot outcomes only. Standardize with old-panel moments, setting a constant feature to zero. On the N−p remainder use its mean prediction plus mean residual on the next d−p random rows. Combine with known pilot totals divided by N. Conditional variance equals ((N−p)/N)² [1/(d−p)−1/(N−p)] times the remainder residual variance. Average over orders and label this a secondary estimated comparison. Report loss alongside trace and distinguish the infeasible oracle. Never present an adaptively stopped mean as an unbiased update estimate.
7. Proposed pragmatic targets chosen after S9A are zero erroneous exclusions, macro average 1−stop/N ≥15%, and ≥10 percentage points incremental saving over separate extrema, with positive incremental savings marginally for each task and size. Average orders within panel and panels equally. Always charge unresolved runs N. Require all 12 valid matched panels for a pass. Report the full table including nonwins, cost ceilings and individual trajectory sensitivity. No pooled significance tests. A false exclusion invalidates the implementation or proof. Missing provenance leaves the test incomplete. Insufficient savings end the practical claim at this target. A pass supports only the bounded validation task.
8. Laptop planning estimate is one 5.12 GB compressed download, 8–12 GB free disk if retaining selected rows only, CPU streaming, no checkpoint VRAM. Actual peak cost is unmeasured. A later, separate study would need fully metered, immutable checkpoint pairs and disjoint calibration if reviving a claim about direct generation. Charge all pilots, timing, cache and retries. A cost guarantee cannot come from equal row counts alone.

Source and archive index: https://huggingface.co/datasets/allenai/DataDecide-eval-instances and https://huggingface.co/datasets/allenai/DataDecide-eval-instances/tree/main/models . The linked five-page review lists further reading.
