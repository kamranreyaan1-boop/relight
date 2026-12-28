# Relight: self-healing grid simulator

Link to try the App: https://relight-kfuhhbaszkbgubykxz4qwz.streamlit.app/

Break a power line on a simulated 33-bus distribution grid. The program finds the fault, isolates it, and restores power through backup lines called ties.

## How it works

1. Locate the broken line from the fault current flags.
2. Open its switch.
3. List the ties that join a live area to the dark one.
4. Run a power flow on each option and reject any that break a voltage or current limit.
5. If one tie is not enough, split the dark area and use up to two ties.

## Results

All 32 line faults at three load levels, 96 cases in total. Run `study.py` to reproduce them.

| Load | Lost load restored, one tie | Lost load restored, split |
|---|---|---|
| 60% | 71.9% | 83.2% |
| 80% | 46.7% | 76.9% |
| 100% | 37.5% | 69.0% |

![Results chart](results.png)

## Limits

- This is a simulation, not a real grid.
- The network has no line ratings, so I set 400 A near the substation and 200 A elsewhere. The 0.90 voltage limit is also my setting.
- It assumes every line has a remote switch.
- It does not simulate restoration time.

## Run it

```
pip install -r requirements.txt
streamlit run app.py
```

## Credits

The network is the 33-bus test case included in pandapower. I started from a template with the network setup and tests provided, and used AI help on the code.
