"""Tests of the model: the shared vectors, the tariff arithmetic, and that the answers move the right way."""
import csv
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "python"))
import dubai_cooling_costs as m    # noqa: E402


def call(c):
    kw = {k: v for k, v in c.items() if k != "overrides"}
    kw.update(c.get("overrides", {}))
    return m.estimate(**kw)


def test_vectors():
    v = json.load(open(os.path.join(HERE, "vectors.json"), encoding="utf-8"))
    assert len(v["estimates"]) > 100
    for case in v["estimates"]:
        r = call(case["input"])
        for k, want in case["year"].items():
            assert abs(r["year"][k] - want) < 1e-5, (case["input"], k)
        for k, want in case["august"].items():
            assert abs(r["months"][7][k] - want) < 1e-5, (case["input"], k)
    for b in v["bills"]:
        assert abs(m.dewa_electricity_aed(b["kwh"]) - b["aed"]) < 1e-6


def test_dewa_bill_by_hand():
    # 2,500 kWh: 2,000 x 0.23 + 500 x 0.28 = 600.00; fuel surcharge 2,500 x 0.06 = 150.00; VAT 5%
    assert abs(m.dewa_electricity_aed(2500) - 787.50) < 1e-9
    assert abs(m.dewa_electricity_aed(7000) - (460 + 560 + 640 + 380 + 420) * 1.05) < 1e-9
    assert m.dewa_electricity_aed(0) == 0


def test_tariff_matches_running_costs_repository():
    """The DEWA figures are those of dubai-home-running-costs. Checked when that repository sits beside this one
    (set RUNNING_COSTS to its folder); skipped otherwise."""
    path = os.environ.get("RUNNING_COSTS")
    if not path:
        return
    rules = json.load(open(os.path.join(path, "rules", "electricity.json"), encoding="utf-8"))["rules"]
    live = {}
    for r in rules:
        if r["effective_to"] is None:
            live[r["id"]] = r["value"]
    d = m.T["dewa"]
    assert live["dewa.electricity_slabs"] == d["electricity_slabs"]["value"]
    assert live["dewa.electricity_fuel_surcharge"] == d["fuel_surcharge_aed_per_kwh"]["value"]
    assert live["dewa.vat"] == d["vat"]["value"]


def test_directions():
    base = m.estimate()["year"]["cooling_kwh"]
    assert m.estimate(thermostat_c=22)["year"]["cooling_kwh"] > base > m.estimate(thermostat_c=26)["year"]["cooling_kwh"]
    assert m.estimate(scenario="low")["year"]["cooling_kwh"] < base < m.estimate(scenario="high")["year"]["cooling_kwh"]
    assert m.estimate(envelope="uninsulated")["year"]["cooling_kwh"] > base
    assert m.estimate(period="1980-1989")["year"]["cooling_kwh"] < base
    assert m.estimate(orientation="north")["year"]["cooling_kwh"] < m.estimate(orientation="west")["year"]["cooling_kwh"]
    assert m.estimate(cop=4)["year"]["cooling_kwh"] < base
    r = m.estimate()
    by_month = [x["cooling_kwh"] for x in r["months"]]
    assert max(by_month) in (by_month[6], by_month[7])           # July or August
    assert min(by_month) in (by_month[0], by_month[1], by_month[11])
    assert all(x["cooling_kwh"] >= 0 and x["cooling_cost_aed"] >= 0 for x in r["months"])


def test_energy_balance_in_a_hot_month():
    # In August every hour is warmer than the open-window limit, so the heat removed must equal
    # loss x degree hours at the balance temperature plus the moisture term.
    r = m.estimate()
    aug = r["months"][7]
    dh, hours = m.degree_hours("coast", "2016-2025", 8, aug["balance_temperature_c"])
    assert abs(hours - 744) < 1e-6
    assert abs(aug["sensible_heat_kwh"] - r["heat_loss_w_per_k"] * dh / 1000) < 1e-6


def test_district_cooling_arithmetic():
    r = m.estimate(system="district", contracted_tons=2)
    for x in r["months"]:
        assert abs(x["capacity_charge_aed"] - 750 * 2 / 12 * 1.05) < 1e-9
        assert abs(x["consumption_charge_aed"] - x["cooling_heat_kwh"] / 3.517 * (0.568 + 0.065) * 1.05) < 1e-9
    free = m.estimate(system="district", capacity_paid_by_resident=False)
    assert all(x["capacity_charge_aed"] == 0 for x in free["months"])


def test_tables_are_complete():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "degree_hours.csv"))))
    assert len(rows) == 4 * 5 * 12 * 27
    for r in rows:
        assert 0 <= float(r["hours_above"]) <= 744.01 and float(r["degree_hours"]) >= 0
    # degree hours fall as the base rises
    key = lambda r: (r["point"], r["period"], int(r["month"]))
    last = {}
    for r in rows:
        k = key(r)
        if k in last:
            assert float(r["degree_hours"]) <= last[k] + 1e-9
        last[k] = float(r["degree_hours"])
    solar = list(csv.DictReader(open(os.path.join(ROOT, "data", "solar_by_month.csv"))))
    assert len(solar) == 12 and all(40 < float(r["north_w_m2"]) < float(r["horizontal_w_m2"]) < 320 for r in solar)


def test_built_files_are_current():
    out = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "build.py"), "--check"],
                         capture_output=True, text=True)
    assert out.returncode == 0, out.stdout + out.stderr


def test_no_private_paths_or_absolute_links():
    for folder, _, files in os.walk(ROOT):
        if ".git" in folder.split(os.sep):
            continue
        for name in files:
            if name.endswith((".py", ".js", ".json", ".md", ".html", ".csv", ".yml", ".txt", ".cff")):
                text = open(os.path.join(folder, name), encoding="utf-8").read()
                assert ("/" + "Users" + "/") not in text, name


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
