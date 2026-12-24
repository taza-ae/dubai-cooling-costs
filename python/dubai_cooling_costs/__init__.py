"""What Dubai's heat adds to a home's electricity bill, month by month: a small, open model.

    from dubai_cooling_costs import estimate
    r = estimate(home="flat_1br", envelope="current_rules", thermostat_c=24)
    r["year"]["cooling_cost_aed"], [m["cooling_kwh"] for m in r["months"]]

Everything the model assumes is in data/assumptions.json and can be overridden through the arguments of
estimate(). The method is written out in METHOD.md. It is a model, not a meter: read the low and high cases too.
"""
import json
import os

__version__ = "1.1.0"

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "data.json"), encoding="utf-8") as _f:
    DATA = json.load(_f)

BASES = DATA["bases"]
INDOOR_W = DATA["indoor_w"]
A = DATA["assumptions"]
T = DATA["tariffs"]
DAYS = [31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
ORIENTATIONS = ("north", "east", "south", "west")


def _interp(xs, ys, x):
    """Linear interpolation in a table with evenly spaced xs; None outside it."""
    if x < xs[0] or x > xs[-1]:
        return None
    step = xs[1] - xs[0]
    i = min(int((x - xs[0]) / step), len(xs) - 2)
    f = (x - xs[i]) / step
    return ys[i] + f * (ys[i + 1] - ys[i])


def degree_hours(point, period, month, base_c):
    """Cooling degree hours (K h) of a month above base_c, and the number of its hours warmer than base_c."""
    row = DATA["climate"][point][period]
    dh, ha = row["degree_hours"][month - 1], row["hours_above"][month - 1]
    if base_c < BASES[0]:            # colder than the table: every hour counts in full
        return dh[0] + (BASES[0] - base_c) * ha[0], ha[0]
    if base_c > BASES[-1]:
        return 0.0, 0.0
    return _interp(BASES, dh, base_c), _interp(BASES, ha, base_c)


def moisture_hours(point, period, month, indoor_g_per_kg):
    """Sum over the month of how much wetter the outdoor air is than the indoor air, (g/kg) h."""
    mh = DATA["climate"][point][period]["moisture_hours"][month - 1]
    w = min(max(indoor_g_per_kg, INDOOR_W[0]), INDOOR_W[-1])
    return _interp(INDOOR_W, mh, w)


def humidity_ratio_g_per_kg(temp_c, relative_humidity):
    """Grams of water per kilogram of dry air at sea-level pressure (Magnus formula)."""
    import math
    e = relative_humidity * 6.1094 * math.exp(17.625 * temp_c / (243.04 + temp_c))
    return 621.945 * e / (1013.25 - e)


def dewa_electricity_aed(kwh, fuel_surcharge=None, vat=None):
    """DEWA electricity charge for one month: slab tariff band by band, fuel surcharge, VAT. No meter charge."""
    d = T["dewa"]
    fs = d["fuel_surcharge_aed_per_kwh"]["value"] if fuel_surcharge is None else fuel_surcharge
    v = d["vat"]["value"] if vat is None else vat
    left, floor, total = kwh, 0.0, 0.0
    for slab in d["electricity_slabs"]["value"]:
        top = slab["up_to_kwh"]
        width = left if top is None else min(left, top - floor)
        total += width * slab["aed_per_kwh"]
        left -= width
        if top is not None:
            floor = top
        if left <= 0:
            break
    return (total + kwh * fs) * (1 + v)


def estimate(home="flat_1br", envelope="current_rules", thermostat_c=24.0, scenario="central", point="coast",
             period="2016-2025", orientation="mixed", system="own", contracted_tons=None,
             capacity_paid_by_resident=True, **overrides):
    """Monthly cooling energy and cost for one home.

    home, envelope, scenario: keys of data/assumptions.json, or a dict with the same fields.
    orientation: "mixed" (mean of the four walls) or "north", "east", "south", "west" for the glazed side.
    system: "own" (air conditioners on the home's DEWA meter) or "district" (chilled water from a district
    cooling company, priced with the tariff in data/tariffs.json).
    contracted_tons: capacity in the cooling agreement. Without it the low case takes the model's own peak load, the
    central case the lower end and the high case the upper end of the range common for a home of this size.
    overrides: any scenario field (cop, air_changes_per_hour, window_shading, other_electricity_factor,
    outdoor_offset_c, open_window_margin_c, fuel_surcharge_per_rth, meter_charge_aed_per_month) or other_electricity_kwh_month.
    """
    h = dict(A["homes"][home]) if isinstance(home, str) else dict(home)
    e = dict(A["envelopes"][envelope]) if isinstance(envelope, str) else dict(envelope)
    s = dict(A["scenarios"][scenario]) if isinstance(scenario, str) else dict(scenario)
    c = A["constants"]
    for k, v in overrides.items():
        if k in s:
            s[k] = v
        elif k in h:
            h[k] = v
        else:
            raise TypeError("unknown argument: %s" % k)

    wall = h["outside_wall_m2"] * (1 - h["window_share"])
    glass = h["outside_wall_m2"] * h["window_share"]
    volume = h["floor_area_m2"] * h["ceiling_height_m"]
    air = c["air_heat_capacity_wh_m3k"] * s["air_changes_per_hour"] * volume
    loss = e["wall_u"] * wall + e["window_u"] * glass + e["roof_u"] * h["roof_m2"] + air          # W/K
    other_kwh = h["other_electricity_kwh_month"] * s["other_electricity_factor"]
    people_w = h["people"] * c["person_heat_w"] * c["person_presence"]
    people_moisture_w = h["people"] * c["person_moisture_w"] * c["person_presence"]
    outdoor_offset = s["outdoor_offset_c"] + A["points"][point]["station_offset_c"]
    indoor_w = humidity_ratio_g_per_kg(thermostat_c, c["indoor_relative_humidity"])
    solar = DATA["solar"]

    def sun_on_wall(m):
        if orientation == "mixed":
            return sum(solar[o][m] for o in ORIENTATIONS) / 4.0
        return solar[orientation][m]

    def gains(m, factor=1.0):
        through_glass = glass * e["window_g"] * s["window_shading"] * sun_on_wall(m)
        through_wall = c["wall_solar_absorptance"] * c["outside_surface_resistance_m2k_w"] * (
            e["wall_u"] * wall * sun_on_wall(m) + e["roof_u"] * h["roof_m2"] * solar["horizontal"][m])
        inside = other_kwh * 1000.0 / (DAYS[m] * 24.0) * c["share_of_other_electricity_released_indoors"] + people_w
        return factor * (through_glass + through_wall) + inside

    months = []
    for m in range(12):
        g = gains(m)
        balance = thermostat_c - g / loss
        base = max(thermostat_c - s["open_window_margin_c"], balance)
        dh, hours_on = degree_hours(point, period, m + 1, base - outdoor_offset)
        sensible = (loss * dh + (loss * (base - thermostat_c) + g) * hours_on) / 1000.0            # kWh of heat
        hours = DATA["climate"][point][period]["hours"][m]
        latent = (c["latent_kwh_per_m3_gkg"] * s["air_changes_per_hour"] * volume
                  * moisture_hours(point, period, m + 1, indoor_w) * hours_on / hours
                  + people_moisture_w * hours_on / 1000.0)
        heat = max(0.0, sensible) + latent
        row = {"month": m + 1, "cooling_heat_kwh": heat, "sensible_heat_kwh": max(0.0, sensible),
               "latent_heat_kwh": latent, "hours_cooling": hours_on, "balance_temperature_c": balance,
               "other_kwh": other_kwh, "bill_without_cooling_aed": dewa_electricity_aed(other_kwh)}
        if system == "own":
            row["cooling_kwh"] = heat / s["cop"]
            row["bill_aed"] = dewa_electricity_aed(other_kwh + row["cooling_kwh"])
            row["cooling_cost_aed"] = row["bill_aed"] - row["bill_without_cooling_aed"]
        months.append(row)

    july = 6
    peak_w = (loss * (c["design_outdoor_c"] - thermostat_c) + gains(july, c["design_solar_factor"])
              + c["latent_kwh_per_m3_gkg"] * 1000.0 * s["air_changes_per_hour"] * volume
              * max(0.0, DATA["climate"][point][period]["humidity_ratio"][july] - indoor_w) + people_moisture_w)
    tons = c["capacity_margin"] * peak_w / (c["kwh_per_ton_hour"] * 1000.0)

    if system == "district":
        d = T["district_cooling"]["published_tariff"]
        vat = 1 + T["district_cooling"]["vat"]
        usual = h.get("contracted_tons_range")
        if contracted_tons is not None:
            tons_billed = contracted_tons
        elif s.get("contracted_tons") == "model_peak" or not usual:
            tons_billed = tons
        else:
            tons_billed = usual[1 if s["contracted_tons"] == "range_high" else 0]
        for row in months:
            ton_hours = row["cooling_heat_kwh"] / c["kwh_per_ton_hour"]
            row["ton_hours"] = ton_hours
            row["consumption_charge_aed"] = ton_hours * (d["consumption_aed_per_ton_hour"]
                                                         + s["fuel_surcharge_per_rth"]) * vat
            row["capacity_charge_aed"] = (d["capacity_aed_per_ton_year"] * tons_billed / 12.0 * vat
                                          if capacity_paid_by_resident else 0.0)
            row["meter_charge_aed"] = s["meter_charge_aed_per_month"] * vat
            row["cooling_kwh"] = 0.0
            row["bill_aed"] = row["bill_without_cooling_aed"]
            row["cooling_cost_aed"] = row["consumption_charge_aed"] + row["capacity_charge_aed"] + row["meter_charge_aed"]
    elif system != "own":
        raise ValueError("system must be 'own' or 'district'")

    year = {k: sum(r[k] for r in months) for k in
            ("cooling_heat_kwh", "sensible_heat_kwh", "latent_heat_kwh", "cooling_kwh", "other_kwh",
             "cooling_cost_aed", "bill_aed", "bill_without_cooling_aed", "hours_cooling")}
    total_spend = year["bill_without_cooling_aed"] + year["cooling_cost_aed"]
    year["cooling_share_of_cost"] = year["cooling_cost_aed"] / total_spend if total_spend else 0.0
    if system == "own":
        year["cooling_share_of_kwh"] = year["cooling_kwh"] / (year["cooling_kwh"] + year["other_kwh"])
    return {"months": months, "year": year, "heat_loss_w_per_k": loss, "inside_gain_w": other_kwh * 1000.0 * 12 / 8766.0
            * c["share_of_other_electricity_released_indoors"] + people_w, "people_moisture_w": people_moisture_w, "peak_load_kw": peak_w / 1000.0,
            "capacity_tons": tons, "contracted_tons": tons_billed if system == "district" else None, "inputs": {"home": h, "envelope": e, "scenario": s, "thermostat_c": thermostat_c,
                                              "point": point, "period": period, "orientation": orientation,
                                              "system": system}}
