"""Draw the README pictures from the built tables. Standard library only. python3 scripts/figures.py"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "python"))
import dubai_cooling_costs as m    # noqa: E402

THEMES = {
    "light": {"bg": "#ffffff", "ink": "#0f2742", "sub": "#4a6178", "line": "#d9e2ea", "cool": "#1c8fb8",
              "rest": "#b9c8d6", "hot": "#d0643b", "dot": "#1c8fb8"},
    "dark": {"bg": "#0d1b2a", "ink": "#e8eef4", "sub": "#a3b4c4", "line": "#24384d", "cool": "#4fbfe6",
             "rest": "#43586c", "hot": "#ec8a62", "dot": "#4fbfe6"},
}
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
FONT = "font-family=\"-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif\""


def fmt(x):
    return "{:,.0f}".format(x)


def head(w, h, c, title, sub):
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" %s>' % (w, h, FONT),
         '<rect width="%d" height="%d" fill="%s"/>' % (w, h, c["bg"]),
         '<text x="24" y="34" font-size="19" font-weight="700" fill="%s">%s</text>' % (c["ink"], title),
         '<text x="24" y="56" font-size="13" fill="%s">%s</text>' % (c["sub"], sub)]
    return s


def foot(s, w, h, c, text):
    s.append('<text x="24" y="%d" font-size="11.5" fill="%s">%s</text>' % (h - 14, c["sub"], text))
    s.append('<text x="%d" y="%d" font-size="11.5" font-weight="700" text-anchor="end" fill="%s">taza.ae</text>'
             % (w - 24, h - 14, c["ink"]))
    s.append("</svg>")
    return "\n".join(s) + "\n"


def bill_by_month(c):
    w, h = 880, 480
    homes = [("flat_1br", "One-bedroom flat, 70 m²"), ("villa_4br", "Four-bedroom villa, 350 m²")]
    s = head(w, h, c, "What cooling adds to the electricity bill, month by month",
             "Model for Dubai, thermostat at 24 °C, built to the current rules, DEWA slab tariff with fuel surcharge and VAT. AED a month.")
    for k, (home, name) in enumerate(homes):
        x0, y0, pw, ph = 62 + k * 430, 136, 366, 262
        runs = {case: m.estimate(home=home, scenario=case) for case in ("low", "central", "high")}
        tot = lambda r, i: r["months"][i]["bill_aed"]
        top = max(tot(runs["high"], i) for i in range(12))
        step = [50, 100, 200, 500, 1000][[top / v <= 5 for v in (50, 100, 200, 500, 1000)].index(True)]
        top = -(-top // step) * step
        y = lambda v: y0 + ph - v / top * ph
        s.append('<text x="%d" y="%d" font-size="14" font-weight="700" fill="%s">%s</text>' % (x0, y0 - 16, c["ink"], name))
        v = 0
        while v <= top:
            s.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s"/>' % (x0, x0 + pw, y(v), y(v), c["line"]))
            s.append('<text x="%d" y="%.1f" font-size="11.5" text-anchor="end" fill="%s">%s</text>' % (x0 - 6, y(v) + 4, c["sub"], fmt(v)))
            v += step
        bw = pw / 12
        for i in range(12):
            r = runs["central"]["months"][i]
            x = x0 + i * bw + bw * 0.16
            bwid = bw * 0.68
            rest, cool = r["bill_without_cooling_aed"], r["cooling_cost_aed"]
            s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="2" fill="%s"/>' % (x, y(rest), bwid, y(0) - y(rest), c["rest"]))
            s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="2" fill="%s"/>' % (x, y(rest + cool), bwid, max(0, y(rest) - y(rest + cool) - 1), c["cool"]))
            cx = x + bwid / 2
            lo, hi = tot(runs["low"], i), tot(runs["high"], i)
            s.append('<path d="M%.1f %.1fV%.1fM%.1f %.1fh8M%.1f %.1fh8" stroke="%s" stroke-width="1.4" fill="none"/>'
                     % (cx, y(hi), y(lo), cx - 4, y(hi), cx - 4, y(lo), c["ink"]))
            s.append('<text x="%.1f" y="%d" font-size="11" text-anchor="middle" fill="%s">%s</text>' % (cx, y0 + ph + 17, c["sub"], MONTHS[i]))
        aug, jan = runs["central"]["months"][7], runs["central"]["months"][0]
        s.append('<text x="%d" y="%d" font-size="12" fill="%s">August %s, January %s, cooling %s a year</text>'
                 % (x0, y0 + ph + 40, c["ink"], fmt(aug["bill_aed"]), fmt(jan["bill_aed"]), fmt(runs["central"]["year"]["cooling_cost_aed"])))
    lx = 24
    s.append('<rect x="%d" y="76" width="11" height="11" rx="2" fill="%s"/><text x="%d" y="86" font-size="12" fill="%s">Cooling</text>' % (lx, c["cool"], lx + 17, c["sub"]))
    s.append('<rect x="%d" y="76" width="11" height="11" rx="2" fill="%s"/><text x="%d" y="86" font-size="12" fill="%s">Everything else</text>' % (lx + 80, c["rest"], lx + 97, c["sub"]))
    s.append('<path d="M%d 75v13m-4 -13h8m-8 13h8" stroke="%s" stroke-width="1.4"/><text x="%d" y="86" font-size="12" fill="%s">Careful home to leaky, hot home</text>' % (lx + 215, c["ink"], lx + 226, c["sub"]))
    return foot(s, w, h, c, "Source: Taza (https://taza.ae), dubai-cooling-costs. A model, not metered bills.")


def thermostat(c):
    w, h = 880, 430
    s = head(w, h, c, "One degree on the thermostat",
             "Cooling cost over a year by thermostat setting, AED. Model for Dubai, home built to the current rules, typical case.")
    homes = [("studio", "Studio"), ("flat_1br", "1-bed flat"), ("flat_2br", "2-bed flat"), ("townhouse_3br", "3-bed townhouse"), ("villa_4br", "4-bed villa")]
    temps = [20 + 0.5 * i for i in range(15)]
    x0, y0, pw, ph = 70, 84, 570, 280
    data = {k: [m.estimate(home=k, thermostat_c=t)["year"]["cooling_cost_aed"] for t in temps] for k, _ in homes}
    top = 14000
    x = lambda t: x0 + (t - 20) / 7 * pw
    y = lambda v: y0 + ph - v / top * ph
    for v in range(0, top + 1, 2000):
        s.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s"/>' % (x0, x0 + pw, y(v), y(v), c["line"]))
        s.append('<text x="%d" y="%.1f" font-size="11.5" text-anchor="end" fill="%s">%s</text>' % (x0 - 8, y(v) + 4, c["sub"], fmt(v)))
    for t in range(20, 28):
        s.append('<text x="%.1f" y="%d" font-size="11.5" text-anchor="middle" fill="%s">%d °C</text>' % (x(t), y0 + ph + 18, c["sub"], t))
    label_y = None
    for i, (k, name) in enumerate(homes):
        here = y(data[k][-1]) + 4
        label_y = here if label_y is None else min(here, label_y - 16)      # smallest home first, labels stacked upwards
        pts = " ".join("%.1f,%.1f" % (x(t), y(v)) for t, v in zip(temps, data[k]))
        op = 0.45 + 0.55 * i / 4
        s.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2.4" opacity="%.2f"/>' % (pts, c["cool"], op))
        s.append('<text x="%.1f" y="%.1f" font-size="12.5" fill="%s">%s: %s to %s</text>'
                 % (x(27) + 10, label_y, c["ink"], name, fmt(data[k][0]), fmt(data[k][-1])))
    ref = m.estimate()["year"]["cooling_cost_aed"]
    warmer = m.estimate(thermostat_c=25)["year"]["cooling_cost_aed"]
    return foot(s, w, h, c, "One-bedroom flat: 24 °C costs AED %s a year, 25 °C AED %s, %.0f%% less. Source: Taza (https://taza.ae), dubai-cooling-costs."
                % (fmt(ref), fmt(warmer), 100 * (ref - warmer) / ref))


def city_load(c):
    w, h = 880, 450
    rows = [r for r in csv.DictReader(open(os.path.join(ROOT, "data", "official", "power_generation_by_month.csv")))
            if r["year_matches_published_total"] == "1"]
    s = head(w, h, c, "The whole city follows the thermometer",
             "Dubai's electricity generation per day against cooling degree days of the month (base 18 °C), %d months of official figures."
             % len(rows))
    x0, y0, pw, ph = 70, 84, 760, 290
    xs = [float(r["cdd18"]) for r in rows]
    ys = [float(r["gwh_per_day"]) for r in rows]
    years = sorted({r["year"] for r in rows})
    mean = {yr: sum(float(r["gwh_per_day"]) for r in rows if r["year"] == yr) / sum(1 for r in rows if r["year"] == yr) for yr in years}
    xm = {yr: sum(float(r["cdd18"]) for r in rows if r["year"] == yr) / sum(1 for r in rows if r["year"] == yr) for yr in years}
    grand = sum(ys) / len(ys)
    yc = [float(r["gwh_per_day"]) - mean[r["year"]] + grand for r in rows]
    xc = [float(r["cdd18"]) - xm[r["year"]] for r in rows]
    slope = sum(a * (b - grand) for a, b in zip(xc, yc)) / sum(a * a for a in xc)
    gx = sum(xs) / len(xs)
    x = lambda v: x0 + v / 650 * pw
    y = lambda v: y0 + ph - (v - 40) / 140 * ph
    for v in range(40, 181, 20):
        s.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s"/>' % (x0, x0 + pw, y(v), y(v), c["line"]))
        s.append('<text x="%d" y="%.1f" font-size="11.5" text-anchor="end" fill="%s">%d</text>' % (x0 - 8, y(v) + 4, c["sub"], v))
    for v in range(0, 651, 100):
        s.append('<text x="%.1f" y="%d" font-size="11.5" text-anchor="middle" fill="%s">%d</text>' % (x(v), y0 + ph + 18, c["sub"], v))
    s.append('<text x="%d" y="%d" font-size="12" fill="%s">GWh a day</text>' % (x0, y0 - 8, c["sub"]))
    s.append('<text x="%d" y="%d" font-size="12" text-anchor="end" fill="%s">cooling degree days in the month</text>' % (x0 + pw, y0 + ph + 38, c["sub"]))
    s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2"/>'
             % (x(0), y(grand - slope * gx), x(620), y(grand + slope * (620 - gx)), c["hot"]))
    for r in rows:
        s.append('<circle cx="%.1f" cy="%.1f" r="4.2" fill="%s" opacity="0.8"/>' % (x(float(r["cdd18"])), y(float(r["gwh_per_day"])), c["dot"]))
    s.append('<text x="%.1f" y="%.1f" font-size="12.5" fill="%s">each degree day adds about %.1f GWh a day</text>'
             % (x(300), y(grand + slope * (300 - gx)) + 34, c["ink"], slope))
    return foot(s, w, h, c, "Generation: DEWA, data.dubai (Dubai Open Data Licence), %s. Source: Taza (https://taza.ae), dubai-cooling-costs." % ", ".join(years))


if __name__ == "__main__":
    out = os.path.join(ROOT, "img")
    os.makedirs(out, exist_ok=True)
    for name, fn in (("bill-by-month", bill_by_month), ("thermostat", thermostat), ("city-load", city_load)):
        for theme, c in THEMES.items():
            with open(os.path.join(out, "%s-%s.svg" % (name, theme)), "w", encoding="utf-8") as f:
                f.write(fn(c))
    print("figures written")
