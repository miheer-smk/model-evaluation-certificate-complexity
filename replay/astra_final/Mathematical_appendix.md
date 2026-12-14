# Mathematical appendix | SELF-EDIT Paper 1
14 December 2026. Read “verified” as calculations on the four identified archives. Sections B–E develop new analysis in this review. They are available for independent proof review and priority checking. No new model outcomes, label collection or timings enter these results.

## A. The certified predicate

A panel has N old and new binary hits. Old hits and a fixed partition nested in them are free. Each queried new hit costs one. Use d=floor(N/2). In old-hit stratum h of size H, draw d_h direct uniformly without replacement, independently across strata. Round d H_1/N to nearest with halves up and assign the rest to h=0. Assume nonempty cells, H>1, 1≤d_h≤H and 0<d<N.

Let Y=(new−old,old×(1−new)). For h=0 a flip adds (1,0), for h=1 it adds (−1,1). The trace weights are 1+h. A full auxiliary census with arbitrary fixed vector f per cell and d uniform direct residuals has variance trace C times the sample trace of Y−f, C=1/d−1/N. Subtracting group means minimizes both coordinate residual sums of squares simultaneously by ANOVA. Its optimum uses withheld outcomes only to bound the class. For any fixed proxy and nested simple random sampling with m≤d direct observations in n≤N proxy observations the same floor applies. Indeed the cell-mean minimum U≤T, the total trace, gives J=(1/m−1/N)U+(1/n−1/N)(T−U) at the optimum. There is no analogous automatic guarantee for arbitrary sample designs.

For cell sizes n_j, flip counts z_j and t_h=Σ z_j in stratum h, let

    W_h = Σ z_j(n_j−z_j)/n_j            B_h = t_h(H−t_h)/H
    J* = C Σ_h (1+h)W_h/(N−1)
    Js = Σ_h (H/N)^2 (1/d_h−1/H)(1+h)B_h/(H−1)
    a_h = ρ (H/N)^2 (1/d_h−1/H)(N−1) / [C(H−1)] ,   ρ=9/10
    G(z) = Σ_h (1+h)(W_h−a_h B_h) = (N−1)(J*−ρ Js)/C.

For the joint test, exclude when every compatible completion has G>0. A single G≤0 retains the candidate class, including zero ties. The independent loss variance guard adds W_1≤b B_1 for a surviving completion, b=a_1/ρ. This is a variance condition, never a cap on actual regressions.

S10C is correct on its stated domain. Observations define a count interval per cell, all integer combinations possible. At fixed total, use min-plus convolution of z(n−z)/n on the interval. Removing the last cell proves the recurrence. Each stratum's fixed-total minimum suffices because both constraints are nondecreasing in W. Filter the old-hit totals by the guard before minimizing and combine with the unrestricted minimum for old misses. The two-cell shortcut follows by concavity along a fixed total. For a in [0,1], W−aB=(1−a)B−(B−W) is concave since B−W is convex. A box minimum lies at a corner. Arbitrary positive cell counts require O(KH²) arithmetic and O(H) rolling storage for full tables, O(KH) for endpoint-only joint minimization, O(H) for the two-cell guarded test. These ignore integer bit lengths. The PARTITION argument proves weak hardness of the exact minimum over compressed counts, or deciding attainment of −aH/4 at the empty transcript for positive a≤1. At the empty transcript G≤0 is immediate by completing with zero flips. No hardness of that yes/no exclusion decision follows. Bellman recursions over intervals with per-cell costs are valid under unrestricted completions. A branch impossible for positive instances may be ignored in their runtime objective only, while the final decision must remain sound against all completions.

The first possible stop for this predicate is immediate from completion indistinguishability. The general idea is also called non-stochastic curtailment or certificate testing. All results B–E use the joint predicate unless stated. Charging N to unresolved panels is part of the objective. A two-sided algorithm that credits early proof of feasibility solves a different problem.

## B. An exact, finite, order-specific benchmark

A queue fixes the sequence in which each cell can be read. Retain its individual items in order, dropping the global interleaving. For a pair of cells in stratum h let L_h(i,j) be the minimum unweighted W_h−a_h B_h over the four endpoint completions after prefixes i and j. Form

    A_h(t) = max_{i+j=t} L_h(i,j).

Then the first feasible hindsight stop, if any, is min{t+u : A_0(t)+2 A_1(u)>0}. Every scheduler ends at a tuple of prefixes. Conversely, every tuple can be reached by interleaving those prefixes, and an earlier valid stop can only lower cost. The maxima can be chosen independently because the terms separate. A_h is nondecreasing by extending a maximizing pair when t<H. Use a two-pointer search to combine the frontiers. The cost is O(n0 n1+n2 n3+N) arithmetic with O(N) space including backpointers. Memory does not scale with the number of possible transcripts. This algorithm is exact even if all four queues are known in advance. Unknown future labels cannot improve the optimum.

In queues.py, the 20 SHA-256 orders are filtered to each cell. Optimal prefix lengths are saved in queues.json. The 10.8973652121% result is an empirical maximum averaged over these 240 particular queue collections. Each of the three policies random, balanced and adaptive is bounded pathwise. The policy sorting by gap has different queues. The result covers neither new orders nor averages over all permutations. It is a retrospective upper benchmark, not a deployable algorithm.

## C. A finite expected bound for every online interleaving of independent random queues

### Information assumptions

Condition on the exact panel and its four flip totals k_j. In each cell supply a uniformly shuffled deck of its bits, independent between cells. A decision may use all revealed bits, static cell sizes, independent randomness and even totals for scheduling. It cannot see any information predictive of the next bit beyond the remaining counts. All counts remain unavailable as evidence for the *logical* stopping rule. This abstraction applies to fresh private random decks of fixed bits if only prefix outcomes are visible. It also models uniformly permuted locations given counts, absent within-cell predictive metadata. The hash sequences in B are deterministic and require no randomness assumption. They are not draws certified to satisfy this assumption. Cross-order caching, raw item-level ranking or an order chosen with advance knowledge of bits invalidates the online bound.

### Tangent inequalities

Let x=(f_0,r_0,...,f_3,r_3) denote remaining flips and remaining nonflips, respectively. If the transcript is an exclusion, all corners have positive gap. Corner c picks z_j=k_j−f_j if c_j=0 and z_j=k_j+r_j otherwise. Write the concave quadratic G_c(x)=G(z). Each tangent at y has

    G_c(x) ≤ u + g·x,  g = gradient G_c(y),  u = G_c(y)−g·y.

Thus u + g·x ≥ 0 is necessary. A strict lattice offset could strengthen the relaxation. Here the weak version is used. For a nonnegative multiplier λ_l on each chosen tangent,

    S = Σ_i x_i ≤ U + Σ_i v_i x_i ,
    U = Σ_l λ_l u_l ,   v_i = 1 + Σ_l λ_l g_li .

This sign follows by adding nonnegative quantities at every feasible stop. At a full census x=0. If the real panel has G≤0 then by definition saving is zero and bypass all cuts. Otherwise G_c(0)>0 ensures U≥0. Points y and multipliers may be calculated from aggregate counts for the proof. They must not depend on the realized random queues for the expectation below. The supplied cut search uses only sizes and aggregate counts, and includes a checkable rational list. For known positive per-cell prices replace the leading 1 in v by the price and normalize by total price. This prices the audit itself.

### Separating the dynamic program

For a cell with adjusted weights r,s and remaining counts i,j, let

    V(i,j) = max{r i + s j, [i V(i−1,j)+j V(i,j−1)]/(i+j)}
    V(0,0) = 0.

Omit impossible branches. The observer can stop now for the marked remaining total, or observe a random card. The second term follows by conditioning on that card. Crucially, given any adaptive interleaving, the sum of V across cells is a supermartingale. Only one cell changes at a step, and its conditional successor law is still hypergeometric. The global stop is bounded by N. Taking expectations in the displayed tangent inequality yields

    E[S] ≤ U + Σ_j V_j(k_j,n_j−k_j).

No independence of stopping times is needed. The relaxation grants the scheduler accurate remaining counts and decouples the cells, so tightness is not automatic. With denominator L clearing r and s and W(i,j)=L binom(i+j,i) V(i,j), the continuation term in W units is W(i−1,j)+W(i,j−1). Integers suffice. Complexity O(Σ (k_j+1)(n_j−k_j+1)) arithmetic after finding cuts, with rolling space. The DP uses signed rewards and includes stopping at zero.

A second valid relaxation gives each cell its best suffix in hindsight. For a uniformly permuted list, by the exchangeable Spitzer identity the expected maximum suffix, including the empty suffix, is Σ_{m=1}^n E[(r Z_m+s(m−Z_m))_+]/m with Z_m hypergeometric (n,k,m). Reversal preserves exchangeability. online.py rounds each nonnegative term upward to the next multiple of 10^(−12) with integer division. This check gives the looser 13.361992% upper bound. The main Bellman proof does not use this identity.

The supplied rational cuts yield a macro upper bound 12.2510219533% rounded upward. This is below 15% **in expectation** even with different count-aware schedulers per panel. It is not a bound on the probability of passing a 20-order gate. An average over finite panels requires no across-panel independence. Candidate generation used a linear relaxation substituting the mean composition of unread suffixes and iterating cuts. The mean-composition solution is NOT a finite-sample bound on an adaptive scheduler. The stored certificates are valid without trusting optimality of any numerical solve. No claim is made that these multipliers minimize the bound.

## D. Exact worst case with a linear hindsight advantage

Let t≥2 be an integer. Use four cells of size n=7t, two in each stratum. Then N=4n, d=2n, d_h=n. Each coefficient a=0.9(4n−1)/(4n−2) lies between 0 and 1 and b=a/0.9>1. The loss guard is automatic because W≤B. Write

    g(u,v) = u(n−u)/n + v(n−v)/n − a (u+v)(2n−u−v)/(2n).

Both strata have (x,y)=(3t−2,t−1) flips. With D=140t(14t−1),

    2D g(x,y) = 256t²−414t+119 > 0,
    D [2g(x,y)+g(x+1,y)] = −92t²−404t+141 < 0,
    D [2g(x,y)+g(x,y−1)] = −260t²−506t+207 < 0.

All signs hold for t≥2 by substitution at 2 and monotonicity thereafter. The real total is 3g>0. A change in the double-weighted stratum is even more adverse. Hence each nonflip in the higher-count cell and each flip in the lower-count cell is pivotal. This is a subset of bits, not the all-pivotal property of the supplied 12-bit witness.

**Hindsight.** In each high cell hide x−y flips and in each low cell hide x−y nonflips. Every count lies in [y,x]. At the four corners per stratum, g(x,y)=g(y,x)>0 and g(z,z)=2(1−a)z(n−z)/n>0 for z=x,y. Concavity proves exclusion for the entire box. The saved fraction is at least (2t−1)/(7t), tending to 2/7.

**Worst-case deterministic online.** For a given policy, answer nonpivotal items first within each cell and pivotal ones last, using the totals above. This constructs a fixed input consistent with the observed trajectory. Any unfinished cell retains a pivotal bit. Changing that one unread bit gives a compatible competitive completion. Thus every such policy must pay N on some excludable panel of this count type. A census achieves N. With positive deterministic per-item costs the same construction forces their full sum. This is an adversarial placement, not a statement that every order on every input requires N.

**Randomized policies.** Under uniformly random locations with these totals a cell with D' pivotal bits has expected trailing run of nonpivotal bits (n−D')/(D'+1), by symmetry of the D'+1 gaps. Every sound stop must have queried through the last pivotal bit in each cell. Hence

    E[S] ≤ 2[(3t−2)/(4t+3) + (6t+1)/t] = O(1).

Conversely leave one predetermined high-cell bit to the end and test the certificate then. If it was a flip, the compatible values are x−1 and x in that cell, both covered by the box. This saves at least x/n in expectation, giving Θ(1) expected optimal saving. Averaging also implies that for every randomized, always-sound policy some fixed assignment incurs N−O(1) expected queries. The expectation is over its coins on that assignment. An algorithm told the totals as a logical promise could decide without probing, so such a promise is explicitly excluded. The gap is linear in labels saved while the cost ratio is not proved unbounded.

## E. A family with a tunable distance from the boundary

Again let n=7t, now n≥700, 1≤s≤floor(n/100). Both strata have x=3t−s, y=t. The same loss argument applies. At a=0.9 the point (3t,t) has g=0 and derivatives (−17/70,23/70). For offsets (u,v) the exact value at 0.9 is

    (−17u+23v)/70 − (u²+v²)/n + 0.9(u+v)²/(2n).

The actual coefficient subtracts an additional nonnegative amount at most 0.9 n/[2(4n−2)] < 0.114 for valid counts. Thus g(x,y)≥17s/70−s²/n−0.114>0. The same [y,x] box establishes a hindsight saving fraction of at least 2/7−s/n.

**Online upper bound.** The tangent at the base point dominates the actual g everywhere. If any high cell has 3s unread nonflips, turn those to flips and otherwise keep the true completion. The total is at most (51s−17×3s)/70=0 even for the lower-weight stratum. The analogous low cell with 3s unread flips gives at most (51s−23×3s)/70. No certified stop can leave that many. Let D_j be the total adverse bits in a cell, n−x or y. To leave at most 3s−1, one must have read through success number D_j−3s+1. The expected position of that success is (D_j−3s+1)(n+1)/(D_j+1) by uniform spacings. Hence E[S]≤Σ_j [3s(n+1)/(D_j+1)−1]≤84s since D_j≥n/7.

**Online lower bound.** Leave d'=floor(s/4) unread in each cell and evaluate the exact predicate, continuing to census if necessary. For s≥4 all compatible offsets satisfy −5s/4≤u≤−3s/4 and |v|≤s/4. Each g is at least 0.1s−(26/16)s²/n−0.114>0. This saves 4d' labels. For s=1,2,3 the one-bit rule from D saves at least x/n in expectation. Together these give at least s/10 expected savings. These policies can simply test at every step of a balanced order with a high-cell item last, so advance knowledge of s is unnecessary.

Consequently the best always-sound online expected saving is Θ(s) uniformly in this family, with upper and lower constants independent of t,s. A worst-case-over-placements randomized policy can use private permutations to attain the same order. The bound applies under independent uniform locations for the upper result, with no extra within-cell information. The rate concerns labels **saved**. For s=o(n) the relative savings vanish while hindsight retains a constant fraction. Taking s near n/1000 also gives a fixed positive normalized margin and an asymptotic upper fraction 84/4000, still separated from the hindsight fraction. It is a family result, not a characterization of arbitrary instances.

## F. Scope and adversarial review

Common errors would be to credit a different predicate, to use counts as a promise, to treat a deterministic hash as a distribution, to give a policy free access to multiple orders, or to let weights for an expectation depend on the realized deck. Each defeats a different step. No claims about the actual future loss rate, open-answer behavior, unseen benchmarks, causal mechanisms or accelerator time follow. A deployment system willing to accept error or using predictive item-level scores has a different feasible class. The necessity of a full proxy-validation census as the counterfactual expense must itself be justified in an application.

## G. A general, instance-dependent approximation independent of concavity

Assume K fixed within-cell queues and a certificate that is preserved by revealing additional true labels. Require soundness against every compatible completion. Charge a census if no exclusion occurs. Conditional on the realized queues, let M_j be the greatest number of items that can be left at the end of queue j while excluding with every other queue fully revealed. Set M_j=0 if the full panel does not exclude. Define OPT as the best hindsight interleaving saving with these same queues.

    max_j M_j ≤ OPT ≤ Σ_j M_j.

The left inequality uses the corresponding one-queue choice. For the right inequality, take any successful terminal tuple. Keeping its unread suffix in one queue while revealing everything else preserves the certificate. Hence the tuple's unread count in that queue is at most M_j. Sum over queues. This proof also permits nonnegative item costs if M and OPT are in saved cost units.

A feasible online policy selects J uniformly before seeing outcomes, reads every cell except J, then reads J in order until certification or census. It need not know counts, distances or the optimal tuple. If checking only after the other cells are complete it saves exactly M_J. Checking earlier can only help. Thus it achieves at least OPT/K in expectation over J on **every fixed set of queues** chosen independently of J. Randomness of labels is unnecessary. The ratio is defined via the inequality even when OPT=0. A cost-minimization approximation is a different statement. A scheduler permitted to change the queues is a different comparator.

For independent uniform shuffled cells and a block-count predicate, the bounds have a direct instance formula. Let the connected consecutive run of excluding counts for cell j, with all other counts fixed at truth, be [l,u] containing the actual flip total k. Then at most b_1=k−l flips and b_0=u−k nonflips can remain unseen when all others are known. For m items left, the number X of flips among them has hypergeometric law with population n and k successes. Therefore

    E[M_j] = Σ_{m=1}^n Pr(m−b_0 ≤ X ≤ b_1).

This follows from the tail-sum identity and the fact that an unread one-cell interval must fit inside the run. If the census cannot exclude set every M_j=0. For a fixed number K of cells, the sum of these K tail sums characterizes optimal expected online savings within factor K. More precisely, one assumption-free policy earns at least the sum divided by K. The optimal policy and even expected queue hindsight cannot exceed the sum. This statement does not require the auditor to know the true k. Those counts are used to evaluate the bound.

The package computes the fixed-queue inequalities for all 240 runs. Averaging exactly over the four last-cell choices gives 4.644519% on the archived queues, versus a worst-case guarantee of 10.897365% / 4 = 2.724341% and 5.955563% for the exploratory adaptive rule. This is a retrospective control. The proof is elementary and likely transferable. Treat its novelty as low unless a separate review establishes otherwise. It does not resolve optimal interleaving or close the gap to an unconstrained label-aware oracle.
