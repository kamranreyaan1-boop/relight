"""Run with:  pytest -x      It stops at the first thing left to write."""
import pytest
import restore as r
from grid import LINES, NORMAL, fault_flags, solve


def test_0_normal_grid_matches_published_result():
    voltages, amps = solve(NORMAL, set(range(33)))
    assert min(voltages.values()) == pytest.approx(0.9131, abs=0.0002)
    assert min(voltages, key=voltages.get) == 17


def test_1_live_buses():
    assert r.live_buses(NORMAL) == set(range(33))
    assert r.live_buses(NORMAL - {16}) == set(range(33)) - {17}
    assert r.live_buses(NORMAL - {0}) == {0}


def test_2_find_fault():
    for line in NORMAL:
        assert r.find_fault(fault_flags(line)) == line


def test_3_within_limits():
    assert r.within_limits(NORMAL)
    assert not r.within_limits((NORMAL - {2}) | {32})      # too much load through one long path


def test_4_usable_ties():
    assert set(r.usable_ties(NORMAL)) == set()
    assert set(r.usable_ties(NORMAL - {16})) == {35}
    assert set(r.usable_ties(NORMAL - {8})) == {33, 34, 35}


def test_5_restore():
    assert set(r.restore(16)) == set(NORMAL - {16}) | {35}
    assert set(r.restore(2)) == set(NORMAL - {2})          # no single tie can carry this one
    for line in NORMAL:
        closed = set(r.restore(line))
        live = r.live_buses(closed)
        assert line not in closed
        assert r.within_limits(closed)
        used = [i for i in closed if LINES[i][0] in live]
        assert len(used) == len(live) - 1                  # no loops


def test_6_restored_kw():
    lost, back = r.restored_kw(r.restore(16), 16)
    assert lost == pytest.approx(90) and back == pytest.approx(90)
    lost, back = r.restored_kw(r.restore(2), 2)
    assert lost == pytest.approx(2235) and back == pytest.approx(0)

def test_7_restore_split():
    closed = set(r.restore_split(2))
    lost, back = r.restored_kw(closed, 2)
    assert back == pytest.approx(2235)                     # everything comes back
    assert r.restore_split(5) == r.restore(5)              # one tie is enough, so no split
    for line in (1, 2, 21, 28):
        closed = set(r.restore_split(line))
        assert line not in closed
        assert r.within_limits(closed)
        assert not r.has_loop(closed)