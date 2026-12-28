"""The rules themselves, over all 65,536 charts: python3 tests/test_shield.py

The Judge always has an even number of dots, so only eight figures can be one,
and each of the eight comes from exactly 8,192 charts.
"""
import collections, itertools, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import shield as S              # noqa: E402

assert len(S.NAMES) == 16 and len(set(S.NAMES.values())) == 16
figures = list(itertools.product((0, 1), repeat=4))
count = collections.Counter(S.name(S.chart(m)[14]) for m in itertools.product(figures, repeat=4))
assert set(count) == {S.NAMES[k] for k in S.judges()} and set(count.values()) == {8192}, count
print("65,536 charts: eight Judges, 8,192 each:", ", ".join(sorted(count)))
