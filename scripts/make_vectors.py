"""Write tests/vectors.json: inputs and the model's answers, shared by the Python and the JavaScript tests."""
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "python"))
import dubai_cooling_costs as m    # noqa: E402

cases = []
for home, env, t, case in itertools.product(m.A["homes"], m.A["envelopes"], (21, 24, 26.5), m.A["scenarios"]):
    cases.append({"home": home, "envelope": env, "thermostat_c": t, "scenario": case})
cases += [
    {"home": "flat_1br", "point": "inland"}, {"home": "flat_2br", "point": "suburbs", "orientation": "west"},
    {"home": "villa_4br", "point": "coast_west", "period": "1980-1989"}, {"home": "studio", "orientation": "north"},
    {"home": "flat_1br", "system": "district"}, {"home": "flat_2br", "system": "district", "contracted_tons": 3},
    {"home": "villa_4br", "system": "district", "capacity_paid_by_resident": False, "scenario": "high"},
    {"home": "flat_1br", "overrides": {"cop": 4.2, "other_electricity_kwh_month": 150}},
    {"home": "townhouse_3br", "thermostat_c": 19, "overrides": {"open_window_margin_c": 6, "outdoor_offset_c": 2}},
    {"home": "studio", "thermostat_c": 29, "period": "2000-2009"},
]
out = []
for c in cases:
    kw = {k: v for k, v in c.items() if k != "overrides"}
    kw.update(c.get("overrides", {}))
    r = m.estimate(**kw)
    out.append({"input": c, "year": {k: round(v, 6) for k, v in r["year"].items()},
                "august": {k: round(v, 6) for k, v in r["months"][7].items()},
                "capacity_tons": round(r["capacity_tons"], 6)})
bills = [{"kwh": k, "aed": round(m.dewa_electricity_aed(k), 6)} for k in (0, 1, 500, 2000, 2000.5, 2500, 4000, 6000, 9000)]
path = os.path.join(HERE, "..", "tests", "vectors.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump({"estimates": out, "bills": bills}, f, indent=0)
    f.write("\n")
print(len(out), "estimates,", len(bills), "bills")
