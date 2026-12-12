"""New independent synthetic checks of ENV28 Results 2/3; not the ENV25 original.
No historical samples, calibrated uncertainty, or laboratory validation.
"""
from fractions import Fraction as F
from itertools import combinations, permutations, product
import json


def enumeration_variance(values, b):
    """Exact variance of a uniformly drawn fixed-size sample mean."""
    count = s = ss = 0
    for sample in combinations(values, b):
        t = sum(sample)
        count += 1
        s += t
        ss += t*t
    return F(count*ss-s*s, count*count*b*b)


def exact_ratio(groups, draws):
    sizes = tuple(map(len, groups))
    N = sum(sizes)
    direct = sum(F(h*h, N*N)*enumeration_variance(y, b)
                 for h, b, y in zip(sizes, draws, groups))
    srs = enumeration_variance(groups[0]+groups[1], sum(draws))
    assert srs > 0
    return direct/srs


def ceiling(sizes, draws):
    N, B = sum(sizes), sum(draws)
    return max(F((N-1)*h*(h-b)*B, (h-1)*N*b*(N-B))
               for h, b in zip(sizes, draws))


def check_variance():
    geometries = vectors = witnesses = 0
    for a, c in product(range(2, 7), repeat=2):
        for b, d in product(range(2, a+1), range(2, c+1)):
            if b+d == a+c:
                continue
            sizes, draws = (a,c), (b,d)
            cap = ceiling(sizes, draws)
            # Distinct within-stratum, between-stratum, and mixed variation.
            examples = [(list(range(a)), list(range(c))),
                        ([0]*a, [7]*c),
                        ([i*i for i in range(a)], [9+2*i for i in range(c)])]
            for groups in examples:
                assert exact_ratio(groups, draws) <= cap
                vectors += 1
            sharp = []
            for j in range(2):
                groups = [[10]*h for h in sizes]
                groups[j][0] += 1
                groups[j][1] -= 1
                sharp.append(exact_ratio(groups, draws))
            assert max(sharp) == cap
            assert all(v <= cap for v in sharp)
            geometries += 1
            witnesses += 1
    assert (geometries, vectors, witnesses) == (200, 600, 200)
    return dict(geometries=geometries, nonconstant_vectors=vectors,
                sharp_witness_cases=witnesses)


def check_first_hit():
    # Simultaneous relabeling permits fixing the first order to identity.
    pairs = subsets = 0
    for J in range(1, 8):
        first = tuple(range(J))
        crossing_sets = [E for k in range(J+1) for E in combinations(first,k)]
        for second in permutations(first):
            r0 = {j:i+1 for i,j in enumerate(first)}
            r1 = {j:i+1 for i,j in enumerate(second)}
            lo = min(r0[j]-r1[j] for j in first)
            hi = max(r0[j]-r1[j] for j in first)
            values = []
            for E in crossing_sets:
                pos0 = next((i for i,j in enumerate(first,1) if j in E), J)
                pos1 = next((i for i,j in enumerate(second,1) if j in E), J)
                diff = pos0-pos1
                assert lo <= diff <= hi
                values.append(diff)
                subsets += 1
            assert min(values) == lo and max(values) == hi
            assert (lo < 0 < hi) if first != second else (lo == hi == 0)
            pairs += 1
    assert pairs == 5913
    return dict(relabelled_order_pairs=pairs, crossing_sets=subsets)


if __name__ == '__main__':
    assert __debug__, 'Do not run with python -O'
    print(json.dumps(dict(status='PASS', scope='new synthetic checks only',
                          result2=check_variance(), result3=check_first_hit()), indent=2))
