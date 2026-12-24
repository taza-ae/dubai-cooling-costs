"""Are the prices the model uses still the prices in force?

    python scripts/check_tariff.py --rules FOLDER        FOLDER is a checkout of taza-ae/dubai-home-running-costs
    python scripts/check_tariff.py --rules FOLDER --update   also write data/tariff_check.json

Two checks: DEWA's slabs, fuel surcharge and VAT against the records of dubai-home-running-costs, and the age of the
last reading of the district cooling pages, which do not answer scripts and are read by hand.

Exit code 0: the same. 1: a price changed, rebuild the model. 2: nothing changed, but something could not be compared
or is due for reading by hand. Standard library only.
"""
import argparse
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")


def compare(tariffs, rules):
    """Lines describing every DEWA figure that differs from the live records."""
    live = {r["id"]: r["value"] for r in rules if r["effective_to"] is None}
    d, out = tariffs["dewa"], []
    for key in ("electricity_slabs", "fuel_surcharge_aed_per_kwh", "vat"):
        rule = d[key]["rule"]
        if rule not in live:
            out.append("%s: no record in force in dubai-home-running-costs" % rule)
        elif live[rule] != d[key]["value"]:
            out.append("%s: the model has %s, the record in force is %s" % (rule, d[key]["value"], live[rule]))
    return out


def due(tariffs, day):
    """A line when the district cooling pages were last read too long ago, else None."""
    d = tariffs["district_cooling"]
    age = (day - datetime.date.fromisoformat(d["checked"])).days
    if age > d["read_again_after_days"]:
        return "district cooling: read %d days ago (%s); read the charges page and RD10 again" % (age, d["checked"])


def main(argv=None, day=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--rules", required=True)
    ap.add_argument("--update", action="store_true")
    a = ap.parse_args(argv)
    day = day or datetime.datetime.now(datetime.timezone.utc).date()
    with open(os.path.join(DATA, "tariffs.json"), encoding="utf-8") as f:
        tariffs = json.load(f)
    try:
        with open(os.path.join(a.rules, "rules", "electricity.json"), encoding="utf-8") as f:
            rules = json.load(f)["rules"]
    except (OSError, ValueError, KeyError) as e:
        print("NOT COMPARED: the records of dubai-home-running-costs could not be read (%s)" % type(e).__name__)
        return 2
    changed = compare(tariffs, rules)
    if changed:
        print("CHANGED\n" + "\n".join("- " + x for x in changed))
        return 1
    print("DEWA's slabs, fuel surcharge and VAT are the records in force on %s." % day)
    if a.update:
        with open(os.path.join(DATA, "tariff_check.json"), "w", encoding="utf-8") as f:
            json.dump({"about": "The last day the DEWA figures in tariffs.json were compared with the records in force "
                                "and found equal.", "dewa_equal_on": day.isoformat()}, f, indent=1)
            f.write("\n")
    late = due(tariffs, day)
    if late:
        print("DUE BY HAND\n- " + late)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
