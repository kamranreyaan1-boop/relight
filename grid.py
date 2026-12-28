"""The model grid. This file is given to you: read it, but you do not need to change it.

It loads pandapower's 33-bus network (Baran and Wu, 1989) at 12.66 kV.
A bus is a point where power is used. Bus 0 is the substation.
A line joins two buses and has a switch. Lines 0-31 are normally closed.
Lines 32-36 are the ties: backup lines that are normally open.
"""
import copy
import warnings

import pandapower as pp
import pandapower.networks as networks

warnings.filterwarnings("ignore")
_net = networks.case33bw()

LINES = {int(i): (int(r.from_bus), int(r.to_bus)) for i, r in _net.line.iterrows()}   # line -> (bus, bus)
TIES = {32, 33, 34, 35, 36}
NORMAL = frozenset(LINES) - TIES                                                      # lines closed on a normal day
LOAD_KW = {int(r.bus): float(r.p_mw) * 1000 for _, r in _net.load.iterrows()}
TOTAL_KW = sum(LOAD_KW.values())

# My project settings, not part of the published network. It comes with no line ratings.
V_MIN = 0.90                                                       # lowest voltage allowed (1.0 = normal)
MAX_AMPS = {line: 400 if line <= 4 else 200 for line in LINES}     # thicker wire near the substation

LOAD_LEVEL = 1.0      # 1.0 = full load. study.py changes this.

def solve(closed, live):
    """Power flow with these lines closed and these buses live.

    Returns (voltages, amps): voltages[bus] in per unit, amps[line] in amperes.
    Returns None if there is no solution, which means the voltage has collapsed.
    """
    net = copy.deepcopy(_net)
    net.line["in_service"] = [i in closed and LINES[i][0] in live and LINES[i][1] in live for i in net.line.index]
    net.bus["in_service"] = [b in live for b in net.bus.index]
    net.load["in_service"] = net.load.bus.isin(list(live))
    net.load["scaling"] = LOAD_LEVEL
    try:
        pp.runpp(net, numba=False)
    except pp.LoadflowNotConverged:
        return None
    voltages = {int(b): float(net.res_bus.vm_pu[b]) for b in net.bus.index if b in live}
    amps = {int(i): float(net.res_line.i_ka[i]) * 1000 for i in net.line.index if net.line.in_service[i]}
    return voltages, amps


# The normal route from the substation to every bus: bus -> list of lines passed on the way.
_route = {0: []}
while len(_route) < 33:
    for _i in NORMAL:
        _a, _b = LINES[_i]
        if _a in _route and _b not in _route:
            _route[_b] = _route[_a] + [_i]


def fault_flags(faulted_line):
    """What the field sensors report: every line that carried fault current, in no special order."""
    return set(_route[LINES[faulted_line][0]] + [faulted_line])


# Where to draw each bus: main line across the middle, three branches above and below.
POSITION = {b: (b, 0) for b in range(18)}
POSITION.update({b: (b - 16, 2) for b in range(18, 22)})
POSITION.update({b: (b - 19, -2) for b in range(22, 25)})
POSITION.update({b: (b - 19, -4) for b in range(25, 33)})
