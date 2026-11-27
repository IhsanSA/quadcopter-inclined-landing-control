"""Reproduce paper figure inputs by running the relevant cells of the supplied notebook."""
import json
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")

ROOT=Path(__file__).resolve().parent
SIM_PATH=ROOT/"supplement"/"Quadcopter_Inclined_Landing.ipynb"
FIG_DATA=ROOT/"figure-data"
CELL_IDS=(
    "eb9e712da5f2","752976be17e3","e4f8afa0941e","836210641b3b","ac4e112f7065",
    "c9cd0e27c7cf","144f63d951e7","7890ade73be5","8260a900a1ae","beb3cbd8ca4c",
)

def run_notebook_model():
    notebook=json.loads(SIM_PATH.read_text(encoding="utf-8"))
    cells={cell["id"]:cell for cell in notebook["cells"]}
    namespace={"__name__":"__main__"}
    for cell_id in CELL_IDS:
        code="".join(cells[cell_id]["source"]).replace("%matplotlib inline\n","")
        exec(compile(code,f"notebook-{cell_id}","exec"),namespace)
        namespace["display"]=lambda *a,**kw: None
    return namespace

def save_grid(results,pairs):
    keys=["method","slope","h_D"]
    grid=results.groupby(keys).agg(passes=("passed","sum"),eligible=("valid","sum")).reset_index()
    wins=pairs.groupby(["family","slope","h_D"]).benefit.agg(["size","sum"]).reset_index()
    wins["both_headings"]=(wins["sum"]==2)&(wins["size"]==2)
    wins["method"]=wins.family+"-R"
    grid=grid.merge(wins[keys+["both_headings"]],on=keys,how="left")
    grid["both_headings"]=grid.both_headings.eq(True)
    grid.to_csv(FIG_DATA/"grid.csv",index=False)

def save_approach(model):
    records=[]
    for method in ("LQI-C","LQI-R"):
        case=model["Trial"](slope=15.,h_D=1.5,heading=45.,method=method)
        history,terminal=model["simulate"](case)
        if terminal!="stabil":
            raise ValueError(f"The paper's example no longer reaches stable support for {method}.")
        touch=history.index[history.phase==2][0]
        approach=history[(history.t>=model["WARM"]) & (history.index<=touch)]
        selected=approach.index[approach.index%5==0].union([
            approach.index[0], approach.index[-1],approach.tilt.idxmax()]).sort_values()
        rows=approach.loc[selected]
        records.append(pd.DataFrame({"method":method,"time_from_descent_s":rows.t-model["WARM"]-model["HOVER"],
            "tilt_deg":np.rad2deg(rows.tilt),"foot_clearance_mm":1000*rows.foot}))
    pd.concat(records).to_csv(FIG_DATA/"approach.csv",index=False,float_format="%.8g")

if __name__=="__main__":
    FIG_DATA.mkdir(exist_ok=True)
    model=run_notebook_model()
    save_grid(model["results"],model["rc"])
    save_approach(model)
