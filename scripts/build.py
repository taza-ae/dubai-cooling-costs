"""Build everything that follows from the tables in data/.

    python scripts/build.py            write the data bundle, the model tables and the facts
    python scripts/build.py --check    fail if a built file is not what the sources give

Writes:
    python/dubai_cooling_costs/data.json   the bundle the Python model reads
    docs/data.js                           the same bundle for the calculator page
    data/model_monthly.csv                 the model run for every home, building shell, thermostat setting and case
    data/model_annual.csv                  the same, summed over the year
    data/facts.json                        the headline figures quoted in README.md and FACTS.md

Only the Python standard library is needed.
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
D = os.path.join(ROOT, "data")
sys.path.insert(0, os.path.join(ROOT, "python"))


def rows(name):
    with open(os.path.join(D, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def bundle():
    dh = rows("degree_hours.csv")
    mh = rows("moisture_hours.csv")
    cm = rows("climate_months.csv")
    bases = sorted({int(r["base_c"]) for r in dh})
    indoor = sorted({float(r["indoor_g_per_kg"]) for r in mh})
    climate = {}
    for r in cm:
        p = climate.setdefault(r["point"], {}).setdefault(r["period"], {
            "degree_hours": [[0.0] * len(bases) for _ in range(12)],
            "hours_above": [[0.0] * len(bases) for _ in range(12)],
            "moisture_hours": [[0.0] * len(indoor) for _ in range(12)],
            "hours": [0.0] * 12, "temperature": [0.0] * 12, "humidity_ratio": [0.0] * 12})
        m = int(r["month"]) - 1
        p["hours"][m] = float(r["hours"])
        p["temperature"][m] = float(r["temp_mean_c"])
        p["humidity_ratio"][m] = float(r["humidity_ratio_mean_g_per_kg"])
    for r in dh:
        p = climate[r["point"]][r["period"]]
        m, b = int(r["month"]) - 1, bases.index(int(r["base_c"]))
        p["degree_hours"][m][b] = float(r["degree_hours"])
        p["hours_above"][m][b] = float(r["hours_above"])
    for r in mh:
        climate[r["point"]][r["period"]]["moisture_hours"][int(r["month"]) - 1][
            indoor.index(float(r["indoor_g_per_kg"]))] = float(r["moisture_hours"])
    sol = rows("solar_by_month.csv")
    solar = {k: [float(r[k + "_w_m2"]) for r in sol] for k in ("horizontal", "north", "east", "south", "west")}
    with open(os.path.join(D, "assumptions.json"), encoding="utf-8") as f:
        assumptions = json.load(f)
    with open(os.path.join(D, "tariffs.json"), encoding="utf-8") as f:
        tariffs = json.load(f)
    return {"bases": bases, "indoor_w": indoor, "climate": climate, "solar": solar,
            "assumptions": assumptions, "tariffs": tariffs}


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def model_tables():
    import importlib
    import dubai_cooling_costs as m
    importlib.reload(m)
    monthly, annual = [], []
    for home in m.A["homes"]:
        for env in m.A["envelopes"]:
            for t in (20, 22, 24, 26):
                for case in ("low", "central", "high"):
                    r = m.estimate(home=home, envelope=env, thermostat_c=t, scenario=case)
                    for x in r["months"]:
                        monthly.append([home, env, t, case, x["month"], round(x["cooling_heat_kwh"]),
                                        round(x["cooling_kwh"]), round(x["other_kwh"]),
                                        round(x["cooling_cost_aed"]), round(x["bill_aed"])])
                    y = r["year"]
                    annual.append([home, env, t, case, round(y["cooling_heat_kwh"]), round(y["cooling_kwh"]),
                                   round(y["other_kwh"]), round(y["cooling_cost_aed"]), round(y["bill_aed"]),
                                   round(y["cooling_share_of_kwh"], 3), round(y["cooling_share_of_cost"], 3),
                                   round(r["capacity_tons"], 2)])
    return monthly, annual


def facts():
    import dubai_cooling_costs as m
    f = {}
    ref = m.estimate()                       # one-bedroom flat, current rules, 24 °C, coast, 2016-2025
    lo, hi = m.estimate(scenario="low"), m.estimate(scenario="high")
    mm = {x["month"]: x for x in ref["months"]}
    f["reference"] = {
        "home": "flat_1br", "envelope": "current_rules", "thermostat_c": 24,
        "cooling_kwh_year": round(ref["year"]["cooling_kwh"]),
        "cooling_kwh_year_low": round(lo["year"]["cooling_kwh"]),
        "cooling_kwh_year_high": round(hi["year"]["cooling_kwh"]),
        "cooling_cost_year_aed": round(ref["year"]["cooling_cost_aed"]),
        "cooling_cost_year_aed_low": round(lo["year"]["cooling_cost_aed"]),
        "cooling_cost_year_aed_high": round(hi["year"]["cooling_cost_aed"]),
        "bill_august_aed": round(mm[8]["bill_aed"]), "bill_january_aed": round(mm[1]["bill_aed"]),
        "cooling_august_aed": round(mm[8]["cooling_cost_aed"]),
        "cooling_august_aed_low": round(lo["months"][7]["cooling_cost_aed"]),
        "cooling_august_aed_high": round(hi["months"][7]["cooling_cost_aed"]),
        "cooling_january_aed": round(mm[1]["cooling_cost_aed"]),
        "cooling_share_of_kwh": round(ref["year"]["cooling_share_of_kwh"], 3),
        "share_of_cooling_june_to_september": round(sum(mm[k]["cooling_kwh"] for k in (6, 7, 8, 9))
                                                    / ref["year"]["cooling_kwh"], 3),
        "latent_share_of_heat": round(ref["year"]["latent_heat_kwh"] / ref["year"]["cooling_heat_kwh"], 3),
    }
    per_degree = {}
    for t in (20, 21, 22, 23, 24, 25, 26, 27):
        per_degree[t] = round(m.estimate(thermostat_c=t)["year"]["cooling_cost_aed"])
    f["thermostat_cost_year_aed"] = per_degree
    f["one_degree_warmer_saves_share"] = round(1 - per_degree[25] / per_degree[24], 3)
    homes = {}
    for home in m.A["homes"]:
        out = {}
        for case in ("low", "central", "high"):
            r = m.estimate(home=home, scenario=case)
            out[case] = {"cooling_kwh_year": round(r["year"]["cooling_kwh"]),
                         "cooling_cost_year_aed": round(r["year"]["cooling_cost_aed"]),
                         "total_kwh_year": round(r["year"]["cooling_kwh"] + r["year"]["other_kwh"]),
                         "august_bill_aed": round(r["months"][7]["bill_aed"]),
                         "january_bill_aed": round(r["months"][0]["bill_aed"])}
        homes[home] = out
    f["homes_current_rules_24c"] = homes
    old = m.estimate(home="villa_4br", envelope="uninsulated")
    new = m.estimate(home="villa_4br", envelope="current_rules")
    f["villa_uninsulated_vs_current"] = {"uninsulated_cost_aed": round(old["year"]["cooling_cost_aed"]),
                                         "current_cost_aed": round(new["year"]["cooling_cost_aed"]),
                                         "ratio": round(old["year"]["cooling_cost_aed"]
                                                        / new["year"]["cooling_cost_aed"], 2)}
    then = m.estimate(period="1980-1989")
    f["climate_1980s_vs_now"] = {
        "cooling_kwh_1980_1989": round(then["year"]["cooling_kwh"]),
        "cooling_kwh_2016_2025": round(ref["year"]["cooling_kwh"]),
        "more_kwh_share": round(ref["year"]["cooling_kwh"] / then["year"]["cooling_kwh"] - 1, 3),
        "cost_1980_1989_at_todays_tariff_aed": round(then["year"]["cooling_cost_aed"]),
        "cost_2016_2025_aed": round(ref["year"]["cooling_cost_aed"])}
    dc = m.estimate(system="district")
    dc_lo, dc_hi = m.estimate(system="district", scenario="low"), m.estimate(system="district", scenario="high")
    f["district_cooling_reference"] = {
        "capacity_tons": round(dc["capacity_tons"], 2),
        "consumption_aed_year": round(sum(x["consumption_charge_aed"] for x in dc["months"])),
        "capacity_aed_year": round(sum(x["capacity_charge_aed"] for x in dc["months"])),
        "total_aed_year": round(dc["year"]["cooling_cost_aed"]),
        "total_aed_year_low": round(dc_lo["year"]["cooling_cost_aed"]),
        "total_aed_year_high": round(dc_hi["year"]["cooling_cost_aed"]),
        "own_air_conditioners_aed_year": round(ref["year"]["cooling_cost_aed"]),
        "ton_hours_year": round(sum(x["ton_hours"] for x in dc["months"]))}
    c = m.A["constants"]
    d = m.T["dewa"]
    first = d["electricity_slabs"]["value"][0]["aed_per_kwh"]
    per_rth = lambda cop: round(c["kwh_per_ton_hour"] / cop * (first + d["fuel_surcharge_aed_per_kwh"]["value"])
                                * 1.05, 3)
    e = m.T["district_cooling"]["empower"]
    f["price_of_one_ton_hour_aed"] = {
        "own_unit_cop_3_5": per_rth(3.5), "own_unit_cop_2_8": per_rth(2.8), "own_unit_cop_2_1": per_rth(2.1),
        "district_consumption_and_surcharge_low": round((e["consumption_aed_per_ton_hour"] + 0.047) * 1.05, 3),
        "district_consumption_and_surcharge_high": round((e["consumption_aed_per_ton_hour"] + 0.083) * 1.05, 3)}
    return f


def main():
    check = "--check" in sys.argv
    b = dump(bundle())
    targets = {
        os.path.join(ROOT, "python", "dubai_cooling_costs", "data.json"): b + "\n",
        os.path.join(ROOT, "docs", "data.js"): "// Built by scripts/build.py from data/. Do not edit.\nwindow.COOLING_DATA=" + b + ";\n",
    }
    stale = []
    for path, text in targets.items():
        old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        if old != text:
            stale.append(path)
            if not check:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(text)
    if check and stale:
        sys.exit("stale: " + ", ".join(os.path.relpath(p, ROOT) for p in stale))
    monthly, annual = model_tables()
    out = {
        "model_monthly.csv": (["home", "envelope", "thermostat_c", "case", "month", "cooling_heat_kwh",
                               "cooling_kwh", "other_kwh", "cooling_cost_aed", "bill_aed"], monthly),
        "model_annual.csv": (["home", "envelope", "thermostat_c", "case", "cooling_heat_kwh", "cooling_kwh",
                              "other_kwh", "cooling_cost_aed", "bill_aed", "cooling_share_of_kwh",
                              "cooling_share_of_cost", "capacity_tons"], annual),
    }
    for name, (header, data) in out.items():
        path = os.path.join(D, name)
        text = ",".join(header) + "\n" + "".join(",".join(str(v) for v in r) + "\n" for r in data)
        old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        if old != text:
            if check:
                sys.exit("stale: data/" + name)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
    text = json.dumps(facts(), indent=1, ensure_ascii=False) + "\n"
    path = os.path.join(D, "facts.json")
    old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
    if old != text:
        if check:
            sys.exit("stale: data/facts.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    print("ok" if check else "built")


if __name__ == "__main__":
    main()
