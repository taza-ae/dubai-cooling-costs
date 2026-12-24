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
    offset = m.A["points"]["coast"]["station_offset_c"]          # the outdoor air is this much warmer than the table
    dh, hours = m.degree_hours("coast", "2016-2025", 8, aug["balance_temperature_c"] - offset)
    assert abs(hours - 744) < 1e-6
    assert abs(aug["sensible_heat_kwh"] - r["heat_loss_w_per_k"] * dh / 1000) < 1e-6


def test_district_cooling_arithmetic():
    r = m.estimate(system="district", contracted_tons=2)
    for x in r["months"]:
        assert abs(x["capacity_charge_aed"] - 750 * 2 / 12 * 1.05) < 1e-9
        assert abs(x["consumption_charge_aed"] - x["cooling_heat_kwh"] / 3.517 * (0.568 + 0.061) * 1.05) < 1e-9
        assert abs(x["meter_charge_aed"] - 30 * 1.05) < 1e-9
        assert abs(x["cooling_cost_aed"] - x["capacity_charge_aed"] - x["consumption_charge_aed"] - 31.5) < 1e-9
    free = m.estimate(system="district", capacity_paid_by_resident=False)
    assert all(x["capacity_charge_aed"] == 0 for x in free["months"])


def test_no_case_is_priced_above_the_regulators_caps():
    # release 1.0.0 had a surcharge of 0.083 in the high case, above the cap of 0.075
    d = m.T["district_cooling"]
    cap, tariff = d["regulator_caps"], d["published_tariff"]
    for name, s in m.A["scenarios"].items():
        assert s["fuel_surcharge_per_rth"] <= cap["fuel_surcharge_aed_per_ton_hour"], name
        assert (tariff["consumption_aed_per_ton_hour"] + s["fuel_surcharge_per_rth"]
                <= cap["consumption_with_surcharge_aed_per_ton_hour"] + 1e-9), name
        assert s["meter_charge_aed_per_month"] <= cap["billing_services_aed_per_month"], name


def test_contracted_tons_are_a_range_not_the_models_own_peak():
    for home, h in m.A["homes"].items():
        low, high = h["contracted_tons_range"]
        r = {k: m.estimate(home=home, system="district", scenario=k) for k in ("low", "central", "high")}
        assert abs(r["low"]["contracted_tons"] - r["low"]["capacity_tons"]) < 1e-9
        assert (r["central"]["contracted_tons"], r["high"]["contracted_tons"]) == (low, high)
        assert r["central"]["capacity_tons"] < low < high, home
    assert m.estimate(system="district", contracted_tons=2.4)["contracted_tons"] == 2.4


def test_people_give_off_moisture():
    empty = dict(m.A["homes"]["flat_1br"], people=0)
    with_people, without = m.estimate()["months"][7], m.estimate(home=empty)["months"][7]
    # two people, 45 W, 60% of the time, all 744 hours of August
    assert abs(with_people["latent_heat_kwh"] - without["latent_heat_kwh"] - 2 * 45 * 0.6 * 744 / 1000) < 1e-6


def test_coast_is_corrected_to_the_airport_station():
    # 1.386 °C low by day and 0.350 by night (dubai-climate): the mean goes back on, at the coastal point only
    assert {k: v["station_offset_c"] for k, v in m.A["points"].items()} == {
        "coast": round((1.386 + 0.350) / 2, 2), "coast_west": 0.0, "suburbs": 0.0, "inland": 0.0}
    raw = m.estimate(outdoor_offset_c=-0.87)["year"]["cooling_kwh"]
    assert raw < m.estimate()["year"]["cooling_kwh"]


def test_against_dewa_is_a_weighted_average():
    f = json.load(open(os.path.join(ROOT, "data", "facts.json"), encoding="utf-8"))
    a, k = f["against_dewa_average"], f["homes_current_rules_24c"]
    kwh = lambda h: k[h]["central"]["total_kwh_year"]
    flats, houses = 542604, 120545 + 5979
    # the text said 36: a ratio already rounded to -0.355 was rounded again; 12,378 of 19,188 is 35.49% below
    assert a["central"]["middle"]["against_dewa_percent"] == round(100 * (12378 / 19188 - 1)) == -35
    for case in (a["low"], a["central"], a["high"], a["central_uninsulated"]):
        for name, x in case.items():
            assert x["against_dewa_percent"] == round(100 * (x["kwh"] / 19188 - 1)), name
    middle = (flats * kwh("flat_1br") + houses * (kwh("townhouse_3br") + kwh("villa_4br")) / 2) / (flats + houses)
    assert abs(a["central"]["middle"]["kwh"] - middle) <= 1
    assert abs(a["central"]["middle"]["against_dewa"] - (middle / 19188 - 1)) < 1e-3


def test_texts_quote_the_built_figures():
    """The texts are written by hand; the figures in them must be those of data/facts.json."""
    f = json.load(open(os.path.join(ROOT, "data", "facts.json"), encoding="utf-8"))
    n = lambda x: "{:,}".format(x)
    r, d, w = f["reference"], f["district_cooling_reference"], f["against_dewa_average"]
    gap = "%d%% below" % -w["central"]["middle"]["against_dewa_percent"]
    words = lambda x: "%d%% %s" % (abs(x), "below" if x < 0 else "above")
    main = ["AED " + n(r["cooling_cost_year_aed"]), n(r["cooling_cost_year_aed_low"]) + " to " + n(r["cooling_cost_year_aed_high"]),
            "AED %d in August" % r["bill_august_aed"], "AED %d in January" % r["bill_january_aed"], gap]
    district = ["AED " + n(d["total_aed_year"]), n(d["total_aed_year_low"]) + " to " + n(d["total_aed_year_high"])]
    table = [n(v["central"]["cooling_kwh_year"]) + " (" + n(v["low"]["cooling_kwh_year"]) for v in f["homes_current_rules_24c"].values()]
    for mix in ("smallest", "middle", "largest"):
        c, h = w["central"][mix], w["high"][mix]
        bold = "**" if mix == "middle" else ""
        table.append("| %s | %s%s%s | %s | %s |" % (n(c["kwh"]), bold, words(c["against_dewa_percent"]), bold,
                                                   n(h["kwh"]), words(h["against_dewa_percent"])))
    table += ["%s kWh, %s" % (n(w["central_uninsulated"]["middle"]["kwh"]), words(w["central_uninsulated"]["middle"]["against_dewa_percent"])),
              "is %.2f tons" % m.estimate(system="district")["capacity_tons"],
              "%.2f, and the high case" % m.estimate(system="district", scenario="low")["contracted_tons"]]
    table += [n(v) for v in f["thermostat_cost_year_aed"].values()] + [n(v) for v in d["by_contracted_tons"].values()]
    for path, wanted in (("README.md", main + district + table), ("llms.txt", main + district),
                         (os.path.join(".github", "editions", "dubai-cooling-costs", "card.md"), main)):
        text = " ".join(open(os.path.join(ROOT, path), encoding="utf-8").read().replace("\n>", "\n").split())
        for x in wanted:
            assert x in text, (path, x)
    for path in ("README.md", "METHOD.md", "CHANGELOG.md", "llms.txt", "docs/index.html", "docs/ar/index.html",
                 ".github/editions/dubai-cooling-costs/card.md"):
        text = open(os.path.join(ROOT, path), encoding="utf-8").read()
        assert "35%" in text and "36%" not in text, path
    for old in ("3,222", "4,410", "1,343"):
        assert old not in open(os.path.join(ROOT, "README.md"), encoding="utf-8").read(), old


def test_version_is_the_same_everywhere():
    v = m.__version__
    for path, mark in (("CITATION.cff", 'version: "%s"'), (".zenodo.json", '"version": "%s"'), ("CHANGELOG.md", "## %s\n"),
                       ("python/pyproject.toml", 'version = "%s"'), ("docs/index.html", '"softwareVersion":"%s"'),
                       (".github/editions/dubai-cooling-costs/notebook.py", 'RELEASE = "v%s"')):
        assert mark % v in open(os.path.join(ROOT, path), encoding="utf-8").read(), path


def test_every_published_column_is_described():
    import glob
    folder = os.path.join(ROOT, ".github", "editions", "dubai-cooling-costs")
    columns = json.load(open(os.path.join(folder, "columns.json"), encoding="utf-8"))
    for pattern in json.load(open(os.path.join(folder, "edition.json"), encoding="utf-8"))["files"]:
        for path in glob.glob(os.path.join(ROOT, pattern)):
            if path.endswith(".csv"):
                head = next(csv.reader(open(path, encoding="utf-8")))
                assert not set(head) - set(columns[os.path.basename(path)]["columns"]), path


def test_page_in_both_languages():
    import re
    texts = json.load(open(os.path.join(ROOT, "scripts", "page", "text.json"), encoding="utf-8"))
    assert set(texts["en"]) == set(texts["ar"])
    for k, v in texts["en"].items():
        if isinstance(v, str):
            assert sorted(set(re.findall(r"\{\w+\}", v))) == sorted(set(re.findall(r"\{\w+\}", texts["ar"][k]))), k
    for path, lang in (("docs/index.html", "en"), ("docs/ar/index.html", "ar")):
        html = open(os.path.join(ROOT, path), encoding="utf-8").read()
        assert '<html lang="%s"' % lang in html and "<title>%s</title>" % texts[lang]["title"] in html
        assert 'property="og:image"' in html and '"inLanguage":"%s"' % lang in html


def test_tariff_check_tells_changed_from_unread():
    import contextlib
    import datetime
    import io
    import tempfile
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import check_tariff
    d = m.T["dewa"]
    rules = [{"id": d[k]["rule"], "value": d[k]["value"], "effective_to": None}
             for k in ("electricity_slabs", "fuel_surcharge_aed_per_kwh", "vat")]
    read = datetime.date.fromisoformat(m.T["district_cooling"]["checked"])

    def run(rules, days=10):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as out:
            if rules is not None:
                os.mkdir(os.path.join(folder, "rules"))
                with open(os.path.join(folder, "rules", "electricity.json"), "w", encoding="utf-8") as f:
                    json.dump({"rules": rules}, f)
            return check_tariff.main(["--rules", folder], read + datetime.timedelta(days=days)), out.getvalue()

    assert run(rules)[0] == 0
    code, text = run([dict(rules[0]), dict(rules[1], value=0.07), dict(rules[2])])
    assert code == 1 and "0.07" in text
    assert run(None)[0] == 2 and "NOT COMPARED" in run(None)[1]
    assert run(rules, days=200)[0] == 2 and "DUE BY HAND" in run(rules, days=200)[1]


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
