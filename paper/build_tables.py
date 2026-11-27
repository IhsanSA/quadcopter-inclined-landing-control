"""Regenerate the paper's numerical tables from the released case registers."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "supplement" / "bukti"
OUTPUT = ROOT / "tables"
METHODS = ["PID-0", "PID-C", "PID-R", "LQI-0", "LQI-C", "LQI-R"]
SENSITIVITY = {
    "Nominal": "Nominal",
    "Kontras lokal berbalik": r"Reversed contrast ($c=-0.5$)",
    "Gesekan 0.35": r"Lower friction ($\mu=0.35$)",
    "Offset kaki 13 mm": "Foot depth 13 mm",
    "Offset kaki 21 mm": "Foot depth 21 mm",
    "Thrust bebas ×0.8": "Free-air thrust scaled by 0.8",
}


def write_rows(name, records):
    headings = {
        "outcomes": ("lrrrr", r"Method & Pass & Approach timeout & Early contact & Slip limit\\\midrule"),
        "paired": ("lrr", r"Measure & PID & LQI\\\midrule"),
        "energy": ("lrrrrrr", r"& \multicolumn{4}{c}{Rotor mechanical load energy (J)} & $t_d$ & $v_n$\\"
                   + "\n" + r"\cmidrule(lr){2-5}Method & Hover & Descent & Contact & Total & (s) & (mm/s)\\\midrule"),
        "sensitivity": ("lrrrrr", r"Plant setting & Pass & Timeout & Early & Slip & Body\\\midrule"),
    }
    alignment, heading = headings[name]
    lines = [" & ".join(map(str, line)) + r"\\" for line in records]
    tabular = [r"\begin{tabular}{@{}" + alignment + r"@{}}\toprule", heading, *lines, r"\bottomrule", r"\end{tabular}"]
    (OUTPUT / (name + ".tex")).write_text("\n".join(tabular) + "\n", encoding="utf-8")


def main():
    OUTPUT.mkdir(exist_ok=True)
    nominal = pd.read_csv(EVIDENCE / "nominal.csv")
    admissible = nominal[nominal.status != "awal tidak layak"]
    keys = ["slope", "h_D", "heading"]
    if len(nominal) != 420 or len(admissible) != 384 or nominal.duplicated(keys + ["method"]).any():
        raise ValueError("The nominal register does not match the study design.")

    causes = ["stabil", "timeout sebelum kontak", "kontak dini", "bergeser"]
    counts = pd.crosstab(admissible.method, admissible.outcome).reindex(index=METHODS, columns=causes)
    write_rows("outcomes", [(m, *counts.loc[m]) for m in METHODS])

    # Condition the six-way mean on exactly the same completed trajectories.
    common = admissible.groupby(keys)["status"].transform(lambda s: len(s) == 6 and s.eq("lulus").all())
    matched = admissible[common]
    if matched.groupby("method").size().ne(36).any():
        raise ValueError("The common-success subset has changed.")
    energy = matched.groupby("method")[["E_hover_J", "E_descent_J", "E_contact_J", "E_load_J", "descent_s", "impact_normal_ms"]].mean()
    e_rows = []
    for method in METHODS:
        hover, descent, contact, total, dt, impact = energy.loc[method]
        e_rows.append([method, *(f"{x:.2f}" for x in (hover, descent, contact, total, dt)), f"{impact*1000:.1f}"])
    write_rows("energy", e_rows)

    values = {}
    for family in ["PID", "LQI"]:
        collective = admissible[admissible.method == family+"-C"].set_index(keys)
        rotor = admissible[admissible.method == family+"-R"].set_index(keys)
        if not collective.index.equals(rotor.index):
            raise ValueError("The paired geometries differ.")
        c_pass, r_pass = collective.status.eq("lulus"), rotor.status.eq("lulus")
        shared = c_pass & r_pass
        tilt = (collective.tilt_deg - rotor.tilt_deg)[shared]
        zerr = (collective.z_rmse_mm - rotor.z_rmse_mm)[shared]
        saving = (100*(collective.E_load_J-rotor.E_load_J)/collective.E_load_J)[shared]
        benefit = (tilt >= .20) & (zerr >= -1.) & (saving >= -3.)
        values[family] = [str(shared.sum()), str((~c_pass & r_pass).sum()), str((c_pass & ~r_pass).sum()),
                          f"{benefit.sum()}/{shared.sum()}", f"{tilt.median():.3f}",
                          f"{tilt.quantile(.25):.3f}--{tilt.quantile(.75):.3f}",
                          f"{zerr.median():.3f}", f"{saving.median():.2f}"]
    labels = ["Both modes pass (of 64)", "Collective failure becomes per-rotor pass",
              "Collective pass becomes per-rotor failure", "Practical benefit among jointly passing pairs",
              "Median reduction in peak tilt (deg)", "Middle 50\\% of tilt reductions (deg)",
              "Median reduction in altitude RMSE (mm)", "Median rotor load energy saving (\\%)"]
    write_rows("paired", zip(labels, values["PID"], values["LQI"]))

    sens = pd.read_csv(EVIDENCE / "sensitivitas.csv")
    records = []
    for variant, label in SENSITIVITY.items():
        rows = sens[sens.variant == variant]
        if len(rows) != 12:
            raise ValueError(f"Expected 12 runs for {variant}.")
        counts = rows.outcome.value_counts()
        headings = ["stabil", "timeout sebelum kontak", "kontak dini", "bergeser", "margin bodi"]
        counts = [int(counts.get(x, 0)) for x in headings]
        if sum(counts) != 12:
            raise ValueError(f"Unreported outcome for {variant}.")
        records.append([label, *counts])
    write_rows("sensitivity", records)


if __name__ == "__main__":
    main()
