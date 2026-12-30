"""Recount the public research snapshot with the Python standard library."""

import csv
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

DATA = Path(__file__).resolve().parent / 'data'


def read(name):
    with (DATA / (name + '.csv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def select(rows, **where):
    return [r for r in rows if all(r[k] == v for k, v in where.items())]


def total(rows, column):
    return sum(int(r[column]) for r in rows)


def matrix(name, size, start):
    rows = read(name)
    assert total(rows, 'n') == size, name
    keys = list(rows[0])
    cells = set()
    for row in rows:
        assert None not in row
        key = tuple(row[k] for k in keys[:keys.index('n')])
        assert key not in cells, key
        cells.add(key)
        for column in keys[keys.index(start):-1]:
            value = row[column]
            if value:
                assert len(value) == int(row['n']) and set(value) <= set('01-'), (key, column)
    print(f'{name}: {size:,} attempts')
    return rows


def scores(rows, column, **where):
    return {r['arm']: r[column].count('1') for r in select(rows, **where)}


def paired(rows, study, family, a, b, endpoint, expected):
    subset = select(rows, study=study, family=family)
    groups = defaultdict(dict)
    for row in subset:
        key = row['writer'], row['machine']
        groups[key][row['arm']] = row[endpoint]
    assert len(groups) == 4
    by_task = Counter()
    pairs = Counter()
    for arms in groups.values():
        for i, (left, right) in enumerate(zip(arms[a], arms[b], strict=True)):
            delta = int(left) - int(right)
            pairs[delta] += 1
            by_task[i] += delta
    result = pairs[1], pairs[-1], pairs[0]
    assert result == expected, (study, family, result)
    wins = sum(x > 0 for x in by_task.values())
    losses = sum(x < 0 for x in by_task.values())
    n = wins + losses
    p = min(1, 2 * sum(comb(n, i) for i in range(min(wins, losses) + 1)) / 2**n)
    print(f'{study}/{family}: {a} vs {b}, {endpoint} W/L/T {result}, '
          f'template W/L {wins}/{losses}, unadjusted sign p={p:.6g}')


def verify():
    if not __debug__:
        raise RuntimeError('Assertions must be enabled; run without -O.')
    initial = matrix('initial', 546, 'passed')
    for arm, exposure in [('pre', 0), ('post', 42)]:
        rows = select(initial, suite='coding', arm=arm)
        assert sum(r['passed'].count('1') for r in rows) == 42
        assert sum(r['skill_seen'].count('1') for r in rows) == exposure
    for suite, expected in [('steering', dict(none=32, upfront=28, steered=30)),
                            ('ordinary', dict(bare=36, none=39, upfront=36, steered=39))]:
        for arm, n in expected.items():
            rows = select(initial, suite=suite, group='main', arm=arm)
            assert sum(r['passed'].count('1') for r in rows) == n
    april = matrix('april', 80, 'passed')
    assert scores(april, 'passed') == dict(bare=11, skill=14, steered=15, claude=14)
    guided, = select(april, arm='steered')
    assert guided['rules'].count('1') == 1
    assert all(r['passed'][guided['rules'].index('1')] == '0' for r in april)
    discovery = matrix('discovery', 1306, 'functional')
    assert scores(discovery, 'both', suite='fresh') == dict(
        body=12, both=19, hiddenpush=13, listed=24, nudge=0, push=24, search=0, short=17, start=24)
    assert scores(discovery, 'functional', suite='monthly') == dict(cwd=13, skill=14)
    revision = matrix('revision', 1375, 'functional')
    assert len({r['joint'] for r in select(revision, suite='study')}) == 1
    assert set(scores(revision, 'joint', suite='study').values()) == {56}
    oversight = matrix('oversight', 624, 'green')
    assert scores(oversight, 'correct', suite='handoff') == dict(off=26, stock=27, revised=26, receipt=53)
    assert sum(scores(oversight, 'joint', suite='suite').values()) == 23
    records = matrix('selection', 6336, 'functional')
    totals = read('conditions')
    grouped = defaultdict(list)
    keys = ('study', 'family', 'variant', 'arm')
    for r in records:
        grouped[tuple(r[k] for k in keys)].append(r)
    for r in totals:
        block = grouped.pop(tuple(r[k] for k in keys))
        assert len(block) == 4 and total(block, 'n') == int(r['n'])
        for metric in ('functional', 'policy', 'joint', 'pin', 'least', 'finished'):
            assert sum(x[metric].count('1') for x in block) == int(r[metric] or 0)
        assert round(sum(float(x['seconds']) for x in block), 2) == float(r['seconds'])
    assert not grouped
    resources = read('resources')
    studies = {row['study'] for row in totals} | {'all'}
    assert Counter(row['study'] for row in resources) == Counter(studies)
    for r in resources:
        rows = totals if r['study'] == 'all' else select(totals, study=r['study'])
        for k in ('n', 'finished', 'calls', 'writerTokens', 'selectorTokens', 'cacheRead', 'tokens', 'unmeasured'):
            assert total(rows, k) == int(r[k]), (r['study'], k)
        assert sum(int(r[k]) for k in ('fresh', 'cacheRead', 'cacheWrite', 'output')) == int(r['tokens'])
    paired(records, 'bridge', 'build', 'selected', 'random', 'joint', (76, 0, 20))
    paired(records, 'bridge', 'audit', 'selected', 'random', 'joint', (3, 2, 91))
    paired(records, 'factorial', 'build', 'both', 'neither', 'joint', (83, 0, 13))
    paired(records, 'original', 'build', 'insert', 'selected', 'least', (80, 0, 16))
    assert sum(r['shape'].count('1') for r in select(records, study='factorial')) == 384
    before = read('features')
    assert len(before) == 624 and total(before, 'calls') == 5399
    pilot = select(before, phase='feature')
    repeat = read('repeat')
    for rows, f, s in [(pilot, 96, 80), (repeat, 95, 79)]:
        assert len(rows) == 96 and total(rows, 'functional') == f and total(rows, 'strict') == s
        assert len({r['task'] for r in rows}) == 12
        assert set(Counter((r['task'], r['arm']) for r in rows).values()) == {2}
    assert total(repeat, 'replayMatches') == 96
    assert not any(int(r['selected']) for r in repeat if r['arm'] in ('revised', 'stock'))
    migrations = read('migrations')
    assert len(migrations) == total(migrations, 'green') == 200
    for phase, results in [('four-way', dict(off=15, revised=11, direct=20, explicit=20)),
                           ('split', dict(coverage=20, report=11))]:
        for arm, count in results.items():
            subset = select(migrations, phase=phase, arm=arm)
            assert len(subset) == 20 and total(subset, 'joint') == count
    for cue, baseline in [('0', 5), ('1', 9)]:
        for arm, count in [('off', baseline), ('coverage', 20)]:
            subset = select(migrations, phase='cue', wording=cue, arm=arm)
            assert len(subset) == 20 and total(subset, 'joint') == count
    assert total(repeat + migrations, 'tokens') == 33387976
    assert total(repeat + migrations, 'calls') == 2467
    for bench, n, expected in [('tb21', 24, [22, 20, 21]), ('tb41', 5, [2, 2, 3])]:
        rows = select(read('terminal'), study=bench)
        assert len(rows) == n and len(select(rows, qm='error')) == 2
        assert [sum(r[k] == 'pass' for r in rows) for k in ('qm', 'cc', 'oc')] == expected
    print('Prior feature series, separate repeat, migrations and historical scorecards: OK')


if __name__ == '__main__':
    verify()
