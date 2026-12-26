"""The brain of Relight. You write this file. Each function has a test in test_restore.py.

Words used here:
  closed   a set of line numbers whose switches are closed
  live     a set of bus numbers that have power
  dark     a set of bus numbers that do not
"""
from grid import LINES, LOAD_KW, MAX_AMPS, NORMAL, TIES, V_MIN, solve


def live_buses(closed):
    """Return the set of buses connected to bus 0 through closed lines.

    Hint: start with {0}. Keep adding the far end of any closed line that touches the set,
    until nothing new gets added.
    """
    raise NotImplementedError


def find_fault(flags):
    """Return the faulted line, given the set of lines that saw fault current.

    Hint: the fault is on the last flagged line. No other flagged line starts where it ends.
    """
    raise NotImplementedError


def within_limits(closed):
    """Return True if every live bus is at V_MIN or higher and no line is over MAX_AMPS.

    Hint: call solve(closed, live). It returns None when there is no solution.
    """
    raise NotImplementedError


def usable_ties(closed):
    """Return the ties that join a live bus to a dark bus.

    Hint: a tie between two live buses makes a loop. A tie between two dark buses does nothing.
    """
    raise NotImplementedError


def restore(faulted_line):
    """Return the best set of closed lines after this fault, using at most one tie.

    1. Open the faulted line.
    2. Try each usable tie on its own.
    3. Drop any choice that is not within_limits.
    4. Return the choice with the highest lowest voltage. If none works, return the
       grid with only the faulted line open.
    """
    raise NotImplementedError


def restored_kw(closed, faulted_line):
    """Return (kW that lost power, kW brought back)."""
    raise NotImplementedError
