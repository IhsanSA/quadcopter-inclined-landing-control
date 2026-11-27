# Numerical verification

Run these commands from the repository root with Python 3.12. Both checks use only the standard library and work offline.

~~~bash
python paper/supplement/uji_proyek.py periksa
python verification/check_portfolio.py
~~~

The first command checks the notebook checksum, case IDs, acceptance criteria and phase-energy totals. It expects 384 eligible nominal method runs, including 269 passes. A separate group of 36 runs started from inadmissible geometries. The checker also reads the 228 sensitivity cases, seven baseline checks and 18 step-size comparisons.

The second command reads the nominal CSV and groups records by slope, initial height and heading. It reconstructs pass counts for the six methods, the two within-family comparisons and the energy and contact speed on the 36 common successes. It checks the values at the rounding precision used in the portfolio. Expected paired results are 37 practical benefits among 47 shared passes for PID and 30 among 40 for LQI.

For a numerical replay, install the [pinned dependencies](../paper/supplement/requirements.txt), then run all notebook code cells and compare the eight reconstructed tables with the archived case registers using a new output path.

~~~bash
python paper/supplement/uji_proyek.py ulang --output results_replay
~~~

The replay requires matching text classifications and checks numerical columns with absolute and relative tolerances of 10⁻⁶. [Case registers](../paper/supplement/bukti/) · [Reproduction guide](../paper/README.md)
