"""Test every line fault at three load levels. Saves results.csv and results.png."""
import csv

import matplotlib.pyplot as plt

import grid
from grid import NORMAL, TIES, solve
from restore import live_buses, restore, restore_split, restored_kw

LEVELS = [0.6, 0.8, 1.0]
rows = []
summary = {}

for level in LEVELS:
    grid.LOAD_LEVEL = level
    total_lost = total_one = total_split = full_one = full_split = 0
    for line in sorted(NORMAL):
        one = restore(line)
        split = restore_split(line)
        lost, back_one = restored_kw(one, line)
        lost, back_split = restored_kw(split, line)
        voltages, amps = solve(split, live_buses(split))
        opened = NORMAL - split - {line}
        rows.append([line, level, round(lost * level), round(back_one * level), round(back_split * level),
                     " ".join(str(tie) for tie in sorted(split & TIES)),
                     " ".join(str(i) for i in sorted(opened)),
                     round(min(voltages.values()), 4)])
        total_lost += lost
        total_one += back_one
        total_split += back_split
        full_one += back_one == lost
        full_split += back_split == lost
    summary[level] = (100 * total_one / total_lost, 100 * total_split / total_lost)
    print(f"Load {level:.0%}: one tie {summary[level][0]:.1f}% of lost load, {full_one} of 32 faults fully restored")
    print(f"           split   {summary[level][1]:.1f}% of lost load, {full_split} of 32 faults fully restored")

with open("results.csv", "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["fault_line", "load_level", "lost_kw", "one_tie_kw", "split_kw", "ties_used", "line_opened",
                     "lowest_voltage"])
    writer.writerows(rows)

x = range(len(LEVELS))
one_bars = plt.bar([i - 0.2 for i in x], [summary[level][0] for level in LEVELS], width=0.4, label="One tie")
split_bars = plt.bar([i + 0.2 for i in x], [summary[level][1] for level in LEVELS], width=0.4, label="Split, up to two ties")
plt.bar_label(one_bars, fmt="%.0f%%")
plt.bar_label(split_bars, fmt="%.0f%%")
plt.xticks(list(x), [f"{level:.0%} load" for level in LEVELS])
plt.ylabel("Lost load restored (%)")
plt.ylim(0, 115)
plt.title("Load restored across all 32 line faults")
plt.legend(loc="upper right")
plt.savefig("results.png", dpi=150)
print("Saved results.csv and results.png")