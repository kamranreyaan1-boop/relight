import matplotlib.pyplot as plt
from grid import NORMAL, solve

voltages, amps = solve(NORMAL, set(range(33)))
print("Bus 1:", round(voltages[1], 4))
print("Bus 17:", round(voltages[17], 4))

buses = list(range(18))
plt.plot(buses, [voltages[b] for b in buses], marker="o")
plt.axhline(0.90, color="red", linestyle="--", label="My limit")
plt.xlabel("Bus")
plt.ylabel("Voltage (1.0 = normal)")
plt.title("Voltage along the main line")
plt.legend()
plt.savefig("voltage.png")