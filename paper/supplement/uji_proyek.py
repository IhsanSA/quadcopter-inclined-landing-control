"""Periksa bukti dengan Python standar atau jalankan semua sel eksperimen."""
import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
NOTEBOOK = ROOT / "Quadcopter_Inclined_Landing.ipynb"
BUKTI = ROOT / "bukti"
SHA_NB = "1f2f833aacb35045383bcfb8950b9ea87879c7bd97213f59f626d3676505a4f6"
REQ = ["R1_cakram", "R2_bodi", "R3_kontak", "R4_tumpuan", "R5_geser", "R6_tilt"]
PASS = {"PID-0": 47, "PID-C": 49, "PID-R": 47, "LQI-0": 37, "LQI-C": 42, "LQI-R": 47}
EXPECTED = [(384,0,0), (384,0,0), (300,84,0), (269,35,80), (273,31,80), (384,0,0)]


def rows(folder, name):
    with (folder / name).open(encoding="utf-8", newline="") as fp:
        return list(csv.DictReader(fp))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(folder):
    require(hashlib.sha256(NOTEBOOK.read_bytes()).hexdigest() == SHA_NB, "Revisi notebook berbeda.")
    cases = rows(folder, "nominal.csv")
    sens = rows(folder, "sensitivitas.csv")
    base = rows(folder, "uji_dasar.csv")
    dt = rows(folder, "langkah_waktu.csv")
    require(len(cases) == 420 and len(sens) == 228, "Jumlah kasus berbeda.")
    for data, prefix in [(cases, "N"), (sens, "S")]:
        require({r["case_id"] for r in data} == {f"{prefix}-{i:03}" for i in range(1, len(data)+1)}, "ID tidak lengkap.")
        for r in data:
            require((r["status"] == "lulus") == all(r[key] == "OK" for key in REQ), r["case_id"] + " | status dan R1–R6 berbeda")
            total = sum(float(r[c]) for c in ["E_hover_J","E_descent_J","E_contact_J"])
            require(abs(total - float(r["E_load_J"])) < 1e-6, r["case_id"] + " | neraca energi")
    valid = [r for r in cases if r["status"] != "awal tidak layak"]
    passed = [r for r in valid if r["status"] == "lulus"]
    require(Counter(r["method"] for r in valid) == {k:64 for k in PASS}, "Penyebut berbeda.")
    require(Counter(r["method"] for r in passed) == PASS, "Jumlah lulus berubah.")
    require(Counter(r["outcome"] for r in valid) == {"stabil":269,"timeout sebelum kontak":80,"bergeser":31,"kontak dini":4}, "Penyebab hasil berubah.")
    for key, expected in zip(REQ, EXPECTED):
        freq = Counter(r[key] for r in valid)
        require(tuple(freq[v] for v in ("OK", "gagal", "—")) == expected, key)
    require(len(base) == 7 and all(r["lulus"] == "True" for r in base), "Pemeriksaan dasar gagal.")
    require(len(dt) == 18 and all(r["sama_kelas"] == "True" and r["sebab_1ms"] == r["sebab_05ms"] for r in dt), "Pembelahan langkah waktu berubah.")
    print("LULUS | 7 pemeriksaan dasar | 420 nominal | 228 sensitivitas | 18 cek langkah waktu")
    print("Nominal | 384 layak | 269 lulus | 115 gagal | 36 tidak layak sejak awal")


def reproduce(out):
    import nbformat
    import pandas as pd
    from ipykernel.inprocess.manager import InProcessKernelManager

    book = nbformat.read(NOTEBOOK, as_version=4)
    nbformat.validate(book)
    kernel = InProcessKernelManager()
    kernel.start_kernel(show_banner=False)
    client = kernel.client()
    client.start_channels()
    try:
        for i, cell in enumerate(book.cells):
            if cell.cell_type != "code":
                continue
            ident = client.execute(cell.source, store_history=True)
            reply = client.get_shell_msg(timeout=600)
            if reply["parent_header"].get("msg_id") != ident or reply["content"]["status"] != "ok":
                raise RuntimeError(f"Sel {i} ({cell.id}) gagal\n" + "\n".join(reply["content"].get("traceback", [])))
            while True:
                msg = client.get_iopub_msg(timeout=600)
                if msg["parent_header"].get("msg_id") == ident and msg["msg_type"] == "status" and msg["content"]["execution_state"] == "idle":
                    break
            print(f"Sel {i:02} {cell.id} selesai", flush=True)
        ns = kernel.kernel.shell.user_ns
        tables = {
            "nominal": ns["nominal_register"], "sensitivitas": ns["sensitivity_register"],
            "uji_dasar": pd.DataFrame(ns["checks"],columns=["pemeriksaan","nilai","syarat","lulus"]),
            "langkah_waktu": ns["refinement"], "pasangan":ns["paired_summary"].reset_index(),
            "manfaat_per_sel":ns["rc"], "hover":ns["hover_pairs"],
        }
        raw = ns["results"]
        keys = ["slope","h_D","heading"]
        same = raw.groupby(keys)["passed"].transform("all")
        fields = ["tilt_deg","z_rmse_mm","impact_normal_ms","settle_s","descent_s","E_hover_J","E_descent_J","E_contact_J","E_load_J"]
        fair = raw.loc[same].groupby("method")[fields].mean()
        fair.insert(0,"jumlah_geometri",raw.loc[same].groupby("method").size())
        tables["rata_rata_setara"] = fair.reset_index()
        for name, table in tables.items():
            table.to_csv(out / (name+".csv"), index=False, float_format="%.12g", lineterminator="\n")
    finally:
        client.stop_channels()
        kernel.shutdown_kernel()


def compare(repeated):
    import pandas as pd

    for baseline in sorted(BUKTI.glob("*.csv")):
        current = repeated / baseline.name
        left, right = pd.read_csv(baseline), pd.read_csv(current)
        pd.testing.assert_frame_equal(left, right, rtol=1e-6, atol=1e-6, check_exact=False)
    print("LULUS | Seluruh tabel hasil ulangan sesuai dengan bukti rilis pada toleransi 1e-6.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["periksa","ulang"])
    parser.add_argument("--output", type=Path, default=Path("hasil_ulang"))
    args = parser.parse_args()
    verify(BUKTI)
    if args.mode == "ulang":
        target = args.output.resolve()
        if target.exists():
            parser.error("Pilih folder keluaran baru agar hasil lama tetap tersedia.")
        target.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=target.parent) as tmp:
            out = Path(tmp) / "hasil"
            out.mkdir()
            reproduce(out)
            verify(out)
            compare(out)
            out.rename(target)
        print("Hasil ulangan tersimpan di", target)


if __name__ == "__main__":
    main()
