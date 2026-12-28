"""The control room screen. Run with:  streamlit run app.py
This starter only draws the normal grid. You add the fault, the restoration and the alarms.
"""
import matplotlib.pyplot as plt
import streamlit as st

from grid import LINES, NORMAL, POSITION, TIES, V_MIN, fault_flags, solve
from restore import find_fault, live_buses, restore, restore_split, restored_kw, usable_ties, within_limits


def draw(closed, live, faulted_line=None):
    fig, ax = plt.subplots(figsize=(11, 4.5))
    for i, (a, b) in LINES.items():
        (x1, y1), (x2, y2) = POSITION[a], POSITION[b]
        on = i in closed and a in live and b in live
        colour = "#c0392b" if i == faulted_line else "#1e8449" if on else "#b8b8b8"
        mid = (11.5, -1) if i == 33 else ((x1 + x2) / 2, (y1 + y2) / 2)      # bend tie 33 clear of the main line
        ax.plot([x1, mid[0], x2], [y1, mid[1], y2], color=colour, lw=2.5 if on or i == faulted_line else 1.2,
                ls="-" if i in closed or i == faulted_line else "--", zorder=1)
        if i in TIES or i == faulted_line:
            ax.text(*mid, str(i), fontsize=8, color=colour, ha="center",
                    bbox=dict(fc="white", ec="none", pad=1))
    for bus, (x, y) in POSITION.items():
        ax.scatter(x, y, s=230, zorder=2, color="#f4c542" if bus in live else "#4a4a4a", edgecolor="#333333")
        ax.text(x, y, str(bus), ha="center", va="center", fontsize=8, zorder=3,
                color="black" if bus in live else "white")
    ax.axis("off")
    return fig


st.title("Relight control room")
broken = st.selectbox("Break a power line", sorted(NORMAL), index=5)

fault = find_fault(fault_flags(broken))
isolated = set(NORMAL) - {fault}
single = restore(fault)
healed = restore_split(fault)
lost, back = restored_kw(healed, fault)

st.subheader("1. Fault isolated")
st.pyplot(draw(isolated, live_buses(isolated), fault))

st.subheader("2. Power restored")
st.pyplot(draw(healed, live_buses(healed), fault))

used = sorted(healed & TIES)
opened = sorted(isolated - healed)
voltages, amps = solve(healed, live_buses(healed))
c1, c2, c3, c4 = st.columns(4)
c1.metric("Power lost", f"{lost:,.0f} kW")
c2.metric("Power restored", f"{back:,.0f} kW")
c3.metric("Ties used", ", ".join(str(tie) for tie in used) if used else "None")
c4.metric("Lowest voltage", f"{min(voltages.values()):.3f}")

st.subheader("Decision log")
st.write(f"Fault found on line {fault}. Its switch is open.")
for tie in sorted(usable_ties(isolated)):
    option = isolated | {tie}
    result = solve(option, live_buses(option))
    if result is None:
        st.write(f"Tie {tie} alone: rejected, voltage collapsed")
        continue
    lowest = min(result[0].values())
    if tie in single:
        st.write(f"Tie {tie} alone: **chosen**, lowest voltage {lowest:.3f}")
    elif within_limits(option):
        st.write(f"Tie {tie} alone: safe, but not the best, lowest voltage {lowest:.3f}")
    elif lowest < V_MIN:
        st.write(f"Tie {tie} alone: rejected, voltage too low at {lowest:.4f}")
    else:
        st.write(f"Tie {tie} alone: rejected, a line is overloaded")
if opened:
    ties = " and ".join(f"tie {tie}" for tie in used)
    st.write(f"Split: **chosen**, open line {opened[0]}, close {ties}")
if back < lost:
    st.warning(f"{lost - back:,.0f} kW cannot be restored safely.")