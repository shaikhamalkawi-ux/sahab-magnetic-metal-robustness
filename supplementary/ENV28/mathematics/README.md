# Three mathematical safeguards

These are the bounded, decision-specific results in the current study, derived using established mathematics. They are not new general cone, sampling or stochastic-optimization theories.

## 1. Conditional source enclosure

Let `u` be a nonzero residual magnetic vector, and `b_j` be an admissible residual chemistry column. For nonnegative weights with sum one, `B w` is nonzero if a common separating vector `h` satisfies `h^T b_j > 0` for every candidate. Suppose a nonzero witness `v_s` for sign `s` in {-1,1} and tolerance `t_s >= 0` satisfies

` s u^T b_j <= t_s ||u|| (v_s^T b_j)/||v_s|| `

for each candidate. Summation with the same nonnegative weights and Cauchy–Schwarz give `s r(w) <= t_s` for the normalized residual correlation. The result is conditional on fixed Fe and the candidate set; the historical Fe-box extension additionally requires a bounded change in the rank-one Fe projection and nonzero residual margins. The recorded Sahab enclosure is [-0.132,0.142]. The exact restricted historical source matrices are not public. The independent [Whidbey joint verifier](../joint_independent/) provides a separate public-source demonstration of conditional enclosure checks, not a replay of the historical Sahab source witness set.

## 2. Sharp pre-assay variance-loss ceiling

For two fixed strata of sizes N_h, independent simple random draws b_h with 2 <= b_h <= N_h, N = sum N_h, b = sum b_h < N, and complete return, the standard stratified mean estimator satisfies, for a nonconstant finite-frame outcome,

`Var(stratified mean)/Var(SRS mean) <= max_h ((N-1)*N_h*(N_h-b_h)*b / ((N_h-1)*N*b_h*(N-b)))`.

The within-stratum and between-stratum centered sums of squares are nonnegative. The numerator is a weighted sum of within-stratum sums only; dividing by the SRS variance bounds the ratio by the larger normalized within-stratum coefficient. A positive common level with equal/opposite perturbations of two values in the maximizing stratum attains the ceiling, without negative concentrations. The bound also holds for binary outcomes, but its attaining vector need not be binary. This controls loss before assays, not an assured gain. Sahab's fixed half-frame design gives 47/46; Turkey Creek's 10/12 strata with 5/6 draws give 35/33. See Cochran (1977), *Sampling Techniques*; Brus (2021), https://doi.org/10.1111/ejss.12988.

## 3. Sharp paired first-hit positions

Two fixed permutations r0 and r1 of J elements stop at the first measured positive or complete the panel. For a nonempty set E of threshold-crossing elements, `d = min_E r0 - min_E r1`. Let `m=min_j(r0(j)-r1(j))` and `M=max_j(r0(j)-r1(j))`. Taking minima of the same pointwise inequalities over E proves `m <= d <= M`. If E is empty, d=0; equal permutation position sums give m<=0<=M. If all prefixes are below threshold and each unknown nonnegative increment can independently cross its threshold, singleton crossing sets attain both endpoints. For distinct permutations m<0<M: neither dominates across unrestricted completions. Coupled/bounded increments, uncertain labels, unequal costs or adaptive orders are outside the attainment claim. A binary ANY decision is not a full concentration report. Related literature: Feige et al. (2004), https://doi.org/10.1007/s00453-004-1110-5; Bansal et al. (2023), https://doi.org/10.1137/21M1434052.

## Tests and limits

[Archived ENV25 edge QA](ENV25_archived_edge_QA.json) records 935 geometries, 2,805 synthetic vectors, 935 attaining witnesses, 3,116 permutation pairs and 137,520 crossing sets. The original exhaustive code is not reproduced here. [Synthetic examples](verify_synthetic_examples.py) is a newly prepared, independent, small executable illustration of the same formulas using no research records. It does not replace the archived exhaustive suite. Neither is an external laboratory or independent-human validation.
