"""Read the six new, separate experiments. No models, network or generated code run."""

import csv
import math
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parent / 'data'
GENERAL = ('off', 'random', 'native', 'selected', 'remind', 'full')
# Name: number of distinct requests, repetitions per writer, arms.
DESIGNS = {
    'tests': (30, 1, GENERAL),
    'wheel': (24, 1, GENERAL),
    'layout': (24, 1, ('off', 'selected')),
    'image': (24, 1, GENERAL + ('titles',)),
    'ablation': (24, 2, ('none', 'user', 'pin', 'both')),
    'selector': (24, 2, ('native', 'rotated', 'matched')),
}
# Exact empirical cluster bootstrap for balanced binary paired differences.
# Each entire request (all repetitions and writers) is a single draw.


def interval(deltas, scale):
    atoms = Counter(deltas)
    dist = Counter({0: 1})
    for _ in deltas:
        nxt = Counter()
        for score, weight in dist.items():
            for point, multiplicity in atoms.items():
                nxt[score + point] += weight * multiplicity
        dist = nxt
    size = len(deltas) ** len(deltas)
    assert sum(dist.values()) == size

    def percentile(num):
        count = 0
        for score in sorted(dist):
            count += dist[score]
            if 40 * count >= num * size:
                return 100 * score / scale
        raise ValueError('Empty bootstrap')

    return percentile(1), percentile(39)


def sign_p(wins, losses):
    n = wins + losses
    tail = sum(math.comb(n, i) for i in range(min(wins, losses) + 1))
    return min(1, 2 * tail / (2 ** n))


def records(name):
    with (DATA / (name + '.csv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def key(row):
    return tuple(row[k] for k in ('writer', 'repeat', 'arm', 'layout'))


def load(study):
    n, repeats, arms = DESIGNS[study]
    layouts = ('alias', 'real') if study == 'layout' else ('',)
    expected = {(w, str(i), a, p) for w in 'hs' for i in range(repeats)
                for a in arms for p in layouts}
    runs = records(study)
    meters = records(study + '-meter')
    for group in (runs, meters):
        assert len(group) == len(expected) and {key(r) for r in group} == expected
        assert all(r['study'] == study and int(r['n']) == n for r in group)
    for meter in meters:
        tokens = int(meter['tokens'])
        assert tokens == int(meter['selector']) + int(meter['writerTokens'])
        assert tokens == sum(int(meter[k]) for k in ('fresh', 'cacheRead', 'cacheWrite', 'output'))
    counts = {'earlyRules', 'anyRules', 'earlyProjectRules', 'expected', 'observed',
              'failedItems', 'selectMs', 'bodiesInRequest', 'earlyBodies', 'firstDecisions'}
    for r in runs:
        for label in list(r)[6:]:
            if label in counts:
                assert int(r[label]) >= 0
            else:
                assert len(r[label]) == n and set(r[label]) <= {'0', '1'}, (study, label)
        for i in range(n):
            assert r['joint'][i] <= r['operational'][i] <= r['captured'][i]
            assert r['joint'][i] <= r['altJoint'][i] <= r['altOp'][i]
            assert r['matching'][i] <= r['replay'][i]
            if 'runningUser' in r:
                assert r['joint'][i] == min(r['runningUser'][i], r['runningPinned'][i])
                assert r['altJoint'][i] == min(r['sensUser'][i], r['sensPin'][i])
            if study == 'tests':
                assert r['allViaRunner'][i] <= r['joint'][i]
    return runs, meters


def vectors(rows, label, field, writer=None):
    """For layout the condition is the path. Keep *both* arms in each paired block."""
    path_study = rows[0]['study'] == 'layout'
    result = {}
    for row in rows:
        if writer and row['writer'] != writer:
            continue
        if row['layout' if path_study else 'arm'] != label:
            continue
        for i, digit in enumerate(row[field]):
            idx = (i, row['writer'], row['repeat'], row['arm'] if path_study else '')
            assert idx not in result
            result[idx] = int(digit)
    assert result
    return result


def paired(rows, a, b, field='joint', writer=None):
    left, right = [vectors(rows, label, field, writer) for label in (a, b)]
    assert left.keys() == right.keys()
    delta = Counter()
    counts = Counter()
    for key0 in left:
        value = left[key0] - right[key0]
        counts[value] += 1
        delta[key0[0]] += value
    n = len(left)
    up = sum(d > 0 for d in delta.values())
    down = sum(d < 0 for d in delta.values())
    lo, hi = interval(list(delta.values()), n)
    return dict(n=n, left=sum(left.values()), right=sum(right.values()),
                pp=100 * sum(delta.values()) / n, lo=lo, hi=hi,
                wins=counts[1], losses=counts[-1], ties=counts[0],
                up=up, down=down, flat=len(delta) - up - down, p=sign_p(up, down))


def main():
    if not __debug__:
        raise SystemExit('Run without -O so assertions are enabled.')
    assert interval([1, -1], 2) == (-100, 100) and sign_p(4, 0) == 0.125
    total = Counter()
    cases = records('cases')
    assert len(cases) == len({r['case'] for r in cases}) == 78
    expected = {'tests': (59, 53), 'wheel': (34, 30), 'layout': (93, 81),
                'image': (31, 6), 'ablation': (58, 9), 'selector': (0, 1)}
    for study in DESIGNS:
        runs, meters = load(study)
        a, b = {'layout': ('real', 'alias'), 'ablation': ('both', 'none'),
                'selector': ('matched', 'rotated')}.get(study, ('selected', 'random'))
        field = 'captured' if study == 'layout' else 'joint'
        primary = paired(runs, a, b, field)
        assert (primary['left'], primary['right']) == expected[study]
        family = {'layout': 'wheel', 'ablation': 'image', 'selector': 'image'}.get(study, study)
        keys = [r['case'] for r in cases if r['family'] == family]
        assert keys == sorted(keys) and len(keys) == DESIGNS[study][0]
        for k in ('replay', 'matching', 'infra'):
            total[k] += sum(r[k].count('1') for r in runs)
        print(study, a, 'vs', b, field, primary)
        if study == 'ablation':
            for x, y in [('user', 'none'), ('both', 'pin')]:
                print('  one sentence:', x, 'vs', y, paired(runs, x, y))
            for r in runs:
                assert r['earlyTarget'] == str(int(r['arm'] in ('user', 'both'))) * 24
                assert r['earlySecondary'] == str(int(r['arm'] in ('pin', 'both'))) * 24
        if study == 'image':
            reminder = vectors(runs, 'remind', 'altJoint')
            assert sum(reminder.values()) == len(reminder) == 48
        if study == 'wheel':
            print('  published release sensitivity:', paired(runs, a, b, 'published'))
        if study == 'selector':
            for arm, expected_counts in [('native', (60, 0, 0)), ('matched', (47, 0, 0)),
                                         ('rotated', (33, 1, 20))]:
                flags = ('hadRule', 'hadImported', 'incomplete')
                counts = tuple(sum(vectors(runs, arm, k).values()) for k in flags)
                assert counts == expected_counts
                print('  any early rule / imported / incomplete:', arm, counts)
        for writer in 'hs':
            v = paired(runs, a, b, field, writer)
            print(' ', writer, v['left'], 'vs', v['right'], 'of', v['n'])
        if 'runningUser' in runs[0]:
            print('  syntax sensitivity', paired(runs, a, b, 'altJoint'))
        for arm in sorted({r['arm'] for r in runs}):
            block = [r for r in runs if r['arm'] == arm]
            print(' ', arm, {k: sum(r[k].count('1') for r in block)
                             for k in ('operational', 'joint', 'altOp', 'altJoint')})
        for k in ('n', 'calls', 'tokens', 'cacheRead', 'unmeasured'):
            total[k] += sum(int(r[k]) for r in meters)
        for k in ('usd', 'seconds', 'reserve'):
            total[k] += sum(float(r[k]) for r in meters)
    assert total['n'] == 1848 and total['infra'] == 51
    assert total['replay'] == total['matching'] == 1797
    assert total['calls'] == 14751 and total['tokens'] == 250110414
    assert total['unmeasured'] == 0 and round(total['seconds'], 2) == 61927.66
    print('Six studies, metering only:', dict(total))


if __name__ == '__main__':
    main()
