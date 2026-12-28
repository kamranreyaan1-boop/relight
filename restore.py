"""The brain of Relight. You write this file. Each function has a test in test_restore.py.

Words used here:
  closed   a set of line numbers whose switches are closed
  live     a set of bus numbers that have power
  dark     a set of bus numbers that do not
"""
from itertools import combinations
from grid import LINES, LOAD_KW, MAX_AMPS, NORMAL, TIES, V_MIN, solve


def live_buses(closed):
    """Return the set of buses connected to bus 0 through closed lines.

    Hint: start with {0}. Keep adding the far end of any closed line that touches the set,
    until nothing new gets added.
    """
    live = {0}
    changed = True
    while changed:
        changed = False
        for line in closed:
            a, b = LINES[line]
            if a in live and b not in live:
                live.add(b)
                changed = True
            elif b in live and a not in live:
                live.add(a)
                changed = True
    return live


def find_fault(flags):
    """Return the faulted line, given the set of lines that saw fault current.

    Hint: the fault is on the last flagged line. No other flagged line starts where it ends.
    """
    starts = set()
    for line in flags:
        a, b = LINES[line]
        starts.add(a)            # the end nearer the substation
    for line in flags:
        a, b = LINES[line]
        if b not in starts:      # no flagged line starts at the far end
            return line

def within_limits(closed):
    """Return True if every live bus is at V_MIN or higher and no line is over MAX_AMPS.

    Hint: call solve(closed, live). It returns None when there is no solution.
    """
    result = solve(closed, live_buses(closed))
    if result is None:                      # voltage collapsed, so not safe
        return False
    voltages, amps = result
    for bus in voltages:
        if voltages[bus] < V_MIN:           # this bus is too low
            return False
    for line in amps:
        if amps[line] > MAX_AMPS[line]:     # this line is overloaded
            return False
    return True

def usable_ties(closed):
    """Return the ties that join a live bus to a dark bus.

    Hint: a tie between two live buses makes a loop. A tie between two dark buses does nothing.
    """
    live = live_buses(closed)
    result = []
    for tie in TIES:
        a, b = LINES[tie]
        if (a in live) != (b in live):      # exactly one end has power
            result.append(tie)
    return result


def restore(faulted_line):
    """Return the best set of closed lines after this fault, using at most one tie.

    1. Open the faulted line.
    2. Try each usable tie on its own.
    3. Drop any choice that is not within_limits.
    4. Return the choice with the highest lowest voltage. If none works, return the
       grid with only the faulted line open.
    """
    isolated = set(NORMAL) - {faulted_line}
    best = isolated                         # used if no tie is safe
    best_voltage = 0
    for tie in usable_ties(isolated):
        option = isolated | {tie}
        if not within_limits(option):
            continue
        voltages, amps = solve(option, live_buses(option))
        lowest = min(voltages.values())
        if lowest > best_voltage:
            best = option
            best_voltage = lowest
    return best


def restored_kw(closed, faulted_line):
    """Return (kW that lost power, kW brought back)."""
    dark = live_buses(NORMAL) - live_buses(set(NORMAL) - {faulted_line})
    back = dark & live_buses(closed)
    lost_kw = sum(LOAD_KW[bus] for bus in dark)
    back_kw = sum(LOAD_KW[bus] for bus in back)
    return lost_kw, back_kw
def has_loop(closed):
    """Return True if the live part of the grid contains a loop."""
    live = live_buses(closed)
    live_lines = [line for line in closed if LINES[line][0] in live]
    return len(live_lines) != len(live) - 1


def restore_split(faulted_line):
    """Return the best set of closed lines, using up to two ties and one extra open line."""
    best = restore(faulted_line)
    lost, best_kw = restored_kw(best, faulted_line)
    if best_kw == lost:                     # one tie already fixes everything
        return best

    isolated = set(NORMAL) - {faulted_line}
    dark = live_buses(NORMAL) - live_buses(isolated)
    dark_lines = [line for line in isolated if LINES[line][0] in dark]
    choices = [{tie} for tie in TIES] + [set(pair) for pair in combinations(TIES, 2)]

    best_voltage = 0
    for line in dark_lines:
        for ties in choices:
            option = (isolated - {line}) | ties
            lost, back = restored_kw(option, faulted_line)
            if back == 0 or back < best_kw or has_loop(option):
                continue
            if not within_limits(option):
                continue
            voltages, amps = solve(option, live_buses(option))
            lowest = min(voltages.values())
            if back > best_kw or lowest > best_voltage:
                best = option
                best_kw = back
                best_voltage = lowest
    return best