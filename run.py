"""Run the PGIMER green roof model in EPA SWMM with bare roofs and with green roofs.

    python run.py                             made-up sample rain
    python run.py --rain my_rain.csv          your own daily rain (date,rain_mm)
    python run.py --rain my_rain.csv --pattern burst
    python run.py --rain my_hourly_rain.csv   hourly rain (time,rain_mm)

Rain from any year works. Each run covers 1 June to 1 October of that year.

Needs Python 3.9+ and EPA SWMM 5.2. No extra Python packages.
"""
import argparse
import csv
import datetime as dt
import glob
import os
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SERIES = "ts_monsoon_2024"
MARKER = re.compile(r"(?m)^;;RAIN_GOES_HERE.*$")
# Share of the day's rain in each 3-hour step, starting at 03:00.
PATTERNS = {
    "uniform": [1 / 8] * 8,                     # spread over the whole day
    "burst": [0, 0, 0, 0, 0.5, 0.5, 0, 0],      # all of it in six hours
}


def read_rain(path):
    """Return rows of (start, rain_mm) and whether the file is hourly."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    hourly = "time" in rows[0]
    column = "time" if hourly else "date"
    return [(dt.datetime.fromisoformat(r[column]), float(r["rain_mm"])) for r in rows], hourly


def rain_lines(rows, hourly, pattern):
    """Rain depths (mm) to intensities (mm/h) in SWMM's format."""
    out = []

    def add(t, rate):
        out.append(f"{SERIES}  {t:%m/%d/%Y}  {t:%H:%M}  {rate:.4f}")
    for start, mm in rows:
        if hourly:
            add(start, mm)
        else:
            for i, share in enumerate(PATTERNS[pattern], 1):
                add(start + dt.timedelta(hours=3 * i), mm * share / 3)
    return "\n".join(out)


def build_cases(rows, hourly=False, pattern="uniform"):
    rain, year = rain_lines(rows, hourly, pattern), rows[0][0].year
    cases = {}
    for name in ("bare_roofs", "green_roofs"):
        text = (ROOT / "model" / f"{name}.inp").read_text(encoding="utf-8")
        text = MARKER.sub(lambda _: rain, text)
        text = re.sub(r"(?m)^(\w*DATE +\d\d/\d\d/)2024", rf"\g<1>{year}", text)
        if hourly:
            text = text.replace("INTENSITY 3:00", "INTENSITY 1:00")
        cases[name] = text
    return cases


def find_swmm(given=None):
    options = [given, os.environ.get("SWMM_EXE"), shutil.which("runswmm")]
    options += sorted(glob.glob(r"C:\Program Files*\EPA SWMM 5*\runswmm.exe"), reverse=True)
    return next((p for p in options if p and Path(p).exists()), None)


def parse_report(text):
    if "ERROR" in text:
        raise RuntimeError(next(l for l in text.splitlines() if "ERROR" in l).strip())

    def number(label, column):
        m = re.search(label + r" \.+ +(\S+) +(\S+)", text)
        return float(m[column]) if m else 0.0
    peak = re.search(r"(?m)^ +System +\S+ +\S+ +(\S+) +\S+ *$", text)
    errors = [float(e) for e in re.findall(r"Continuity Error \(%\) \.+ +(\S+)", text)]
    # The first "Evaporation Loss" in a report is the roof water balance, in mm.
    return {
        "rain_mm": number("Total Precipitation", 2),
        "evaporation_mm": number("Evaporation Loss", 2),
        "outflow_ML": number("External Outflow", 2),
        "flooding_ML": number("Flooding Loss", 2),
        "peak_m3s": float(peak[1]),
        "routing_error_pct": errors[1],
    }


def run_case(swmm, folder, name, inp):
    (folder / f"{name}.inp").write_text(inp, encoding="utf-8")
    report = folder / f"{name}.rpt"
    report.unlink(missing_ok=True)
    subprocess.run([swmm, f"{name}.inp", report.name, f"{name}.out"],
                   cwd=folder, stdout=subprocess.DEVNULL, check=False)
    return {"case": name, **parse_report(report.read_text(encoding="latin-1"))}


def run_all(swmm, rain_csv, pattern, folder):
    folder.mkdir(parents=True, exist_ok=True)
    cases = build_cases(*read_rain(rain_csv), pattern)
    with ThreadPoolExecutor(max_workers=2) as pool:
        return list(pool.map(lambda c: run_case(swmm, folder, *c), cases.items()))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--rain", default=ROOT / "data" / "sample_rain.csv", help="CSV with date,rain_mm or time,rain_mm")
    p.add_argument("--pattern", choices=PATTERNS, default="uniform", help="how daily rain is spread")
    p.add_argument("--swmm", help="path to runswmm if it is not found by itself")
    a = p.parse_args()
    swmm = find_swmm(a.swmm)
    if not swmm:
        p.error("EPA SWMM 5.2 was not found. Install it, or pass --swmm PATH.")
    rows = run_all(swmm, a.rain, a.pattern, ROOT / "output" / a.pattern)
    with open(ROOT / "output" / a.pattern / "summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0])
        w.writeheader()
        w.writerows(rows)
    print("".join(f"{k:>18}" for k in rows[0]))
    for r in rows:
        print("".join(f"{v:>18}" for v in r.values()))


if __name__ == "__main__":
    main()
