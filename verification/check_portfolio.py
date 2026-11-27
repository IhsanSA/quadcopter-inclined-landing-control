"""Recompute the portfolio metrics from one row per geometry and method."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median

REGISTER = Path(__file__).resolve().parents[1] / "paper/supplement/bukti/nominal.csv"


def check(actual, expected, label):
    if actual != expected:
        raise ValueError(f"{label}: expected {expected}, got {actual}")


def main():
    grouped = defaultdict(dict)
    with REGISTER.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            if row["status"] == "awal tidak layak":
                continue
            key = (row["slope"], row["h_D"], row["heading"])
            method = row["method"]
            if method in grouped[key]:
                raise ValueError(f"Duplicate record for {key}, {method}")
            grouped[key][method] = row
    cases = list(grouped.values())
    expected = {"PID-0": 47, "PID-C": 49, "PID-R": 47,
                "LQI-0": 37, "LQI-C": 42, "LQI-R": 47}
    check(len(cases), 64, "Admissible geometries")
    for rows in cases:
        check(set(rows), set(expected), "Methods per geometry")
    passed = [{m for m, row in rows.items() if row["status"] == "lulus"} for rows in cases]
    check(Counter(m for subset in passed for m in subset), expected, "Landing counts")
    for family, target in [("PID", (47, 37, 0.572, 0.034, 0, 2)),
                           ("LQI", (40, 30, 0.404, 0.057, 7, 2))]:
        c, r = family + "-C", family + "-R"
        pairs = [(rows[c], rows[r]) for rows, ok in zip(cases, passed) if {c, r} <= ok]
        tilt = [float(a["tilt_deg"]) - float(b["tilt_deg"]) for a, b in pairs]
        height = [float(a["z_rmse_mm"]) - float(b["z_rmse_mm"]) for a, b in pairs]
        benefit = sum(dt >= 0.20 and dz >= -1 and float(b["E_load_J"]) <= 1.03 * float(a["E_load_J"])
                      for (a, b), dt, dz in zip(pairs, tilt, height))
        result = (len(pairs), benefit, round(median(tilt), 3), round(median(height), 3),
                  sum(r in ok and c not in ok for ok in passed),
                  sum(c in ok and r not in ok for ok in passed))
        check(result, target, family)
        print(f"{family}: {len(pairs)} paired successes, {benefit} practical benefits, "
              f"{median(tilt):.3f} deg median tilt reduction")
    common = [rows for rows, ok in zip(cases, passed) if len(ok) == 6]
    check(len(common), 36, "Six-way successes")
    for method, target in [("LQI-C", (4.38, 27.8)), ("LQI-R", (3.32, 40.4))]:
        energy = mean(float(rows[method]["E_load_J"]) for rows in common)
        speed = 1000 * mean(float(rows[method]["impact_normal_ms"]) for rows in common)
        check((round(energy, 2), round(speed, 1)), target, method)
    print("Verified landing counts, paired changes, mean load energy and normal contact speed.")


if __name__ == "__main__":
    main()
