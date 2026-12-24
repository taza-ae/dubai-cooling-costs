// The cooling cost model, the same arithmetic as python/dubai_cooling_costs/__init__.py.
// Works in a browser (window.CoolingModel) and in Node (module.exports). MIT licence, Taza (https://taza.ae).
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory;
  else root.CoolingModel = factory(root.COOLING_DATA);
})(typeof self !== "undefined" ? self : this, function (DATA) {
  var BASES = DATA.bases, INDOOR_W = DATA.indoor_w, A = DATA.assumptions, T = DATA.tariffs;
  var DAYS = [31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  var ORIENT = ["north", "east", "south", "west"];

  function interp(xs, ys, x) {
    var step = xs[1] - xs[0];
    var i = Math.min(Math.floor((x - xs[0]) / step), xs.length - 2);
    var f = (x - xs[i]) / step;
    return ys[i] + f * (ys[i + 1] - ys[i]);
  }
  function degreeHours(point, period, month, base) {
    var row = DATA.climate[point][period];
    var dh = row.degree_hours[month - 1], ha = row.hours_above[month - 1];
    if (base < BASES[0]) return [dh[0] + (BASES[0] - base) * ha[0], ha[0]];
    if (base > BASES[BASES.length - 1]) return [0, 0];
    return [interp(BASES, dh, base), interp(BASES, ha, base)];
  }
  function moistureHours(point, period, month, w) {
    var mh = DATA.climate[point][period].moisture_hours[month - 1];
    var x = Math.min(Math.max(w, INDOOR_W[0]), INDOOR_W[INDOOR_W.length - 1]);
    return interp(INDOOR_W, mh, x);
  }
  function humidityRatio(t, rh) {
    var e = rh * 6.1094 * Math.exp(17.625 * t / (243.04 + t));
    return 621.945 * e / (1013.25 - e);
  }
  function dewaElectricity(kwh, fuelSurcharge, vat) {
    var d = T.dewa;
    var fs = fuelSurcharge == null ? d.fuel_surcharge_aed_per_kwh.value : fuelSurcharge;
    var v = vat == null ? d.vat.value : vat;
    var left = kwh, floor = 0, total = 0, slabs = d.electricity_slabs.value;
    for (var i = 0; i < slabs.length; i++) {
      var top = slabs[i].up_to_kwh;
      var width = top == null ? left : Math.min(left, top - floor);
      total += width * slabs[i].aed_per_kwh;
      left -= width;
      if (top != null) floor = top;
      if (left <= 0) break;
    }
    return (total + kwh * fs) * (1 + v);
  }
  function copy(o) { var r = {}; for (var k in o) r[k] = o[k]; return r; }

  // o: {home, envelope, thermostat_c, scenario, point, period, orientation, system, contracted_tons,
  //     capacity_paid_by_resident, overrides: {...}}
  function estimate(o) {
    o = o || {};
    var h = copy(typeof o.home === "object" ? o.home : A.homes[o.home || "flat_1br"]);
    var e = copy(typeof o.envelope === "object" ? o.envelope : A.envelopes[o.envelope || "current_rules"]);
    var s = copy(typeof o.scenario === "object" ? o.scenario : A.scenarios[o.scenario || "central"]);
    var c = A.constants, ov = o.overrides || {};
    for (var k in ov) {
      if (k in s) s[k] = ov[k]; else if (k in h) h[k] = ov[k]; else throw new Error("unknown argument: " + k);
    }
    var t = o.thermostat_c == null ? 24 : o.thermostat_c;
    var point = o.point || "coast", period = o.period || "2016-2025";
    var orientation = o.orientation || "mixed", system = o.system || "own";
    var paid = o.capacity_paid_by_resident == null ? true : o.capacity_paid_by_resident;

    var wall = h.outside_wall_m2 * (1 - h.window_share), glass = h.outside_wall_m2 * h.window_share;
    var volume = h.floor_area_m2 * h.ceiling_height_m;
    var air = c.air_heat_capacity_wh_m3k * s.air_changes_per_hour * volume;
    var loss = e.wall_u * wall + e.window_u * glass + e.roof_u * h.roof_m2 + air;
    var otherKwh = h.other_electricity_kwh_month * s.other_electricity_factor;
    var peopleW = h.people * c.person_heat_w * c.person_presence;
    var peopleMoistureW = h.people * c.person_moisture_w * c.person_presence;
    var outdoorOffset = s.outdoor_offset_c + A.points[point].station_offset_c;
    var indoorW = humidityRatio(t, c.indoor_relative_humidity);
    var solar = DATA.solar;
    function sunOnWall(m) {
      if (orientation === "mixed") {
        var sum = 0; for (var i = 0; i < 4; i++) sum += solar[ORIENT[i]][m]; return sum / 4;
      }
      return solar[orientation][m];
    }
    function gains(m, factor) {
      var throughGlass = glass * e.window_g * s.window_shading * sunOnWall(m);
      var throughWall = c.wall_solar_absorptance * c.outside_surface_resistance_m2k_w *
        (e.wall_u * wall * sunOnWall(m) + e.roof_u * h.roof_m2 * solar.horizontal[m]);
      var inside = otherKwh * 1000 / (DAYS[m] * 24) * c.share_of_other_electricity_released_indoors + peopleW;
      return (factor == null ? 1 : factor) * (throughGlass + throughWall) + inside;
    }
    var months = [];
    for (var m = 0; m < 12; m++) {
      var g = gains(m);
      var balance = t - g / loss;
      var base = Math.max(t - s.open_window_margin_c, balance);
      var d = degreeHours(point, period, m + 1, base - outdoorOffset);
      var sensible = (loss * d[0] + (loss * (base - t) + g) * d[1]) / 1000;
      var hours = DATA.climate[point][period].hours[m];
      var latent = c.latent_kwh_per_m3_gkg * s.air_changes_per_hour * volume *
        moistureHours(point, period, m + 1, indoorW) * d[1] / hours + peopleMoistureW * d[1] / 1000;
      var heat = Math.max(0, sensible) + latent;
      var row = {month: m + 1, cooling_heat_kwh: heat, sensible_heat_kwh: Math.max(0, sensible),
        latent_heat_kwh: latent, hours_cooling: d[1], balance_temperature_c: balance, other_kwh: otherKwh,
        bill_without_cooling_aed: dewaElectricity(otherKwh)};
      if (system === "own") {
        row.cooling_kwh = heat / s.cop;
        row.bill_aed = dewaElectricity(otherKwh + row.cooling_kwh);
        row.cooling_cost_aed = row.bill_aed - row.bill_without_cooling_aed;
      }
      months.push(row);
    }
    var july = 6;
    var peakW = loss * (c.design_outdoor_c - t) + gains(july, c.design_solar_factor) +
      c.latent_kwh_per_m3_gkg * 1000 * s.air_changes_per_hour * volume *
      Math.max(0, DATA.climate[point][period].humidity_ratio[july] - indoorW) + peopleMoistureW;
    var tons = c.capacity_margin * peakW / (c.kwh_per_ton_hour * 1000);
    var billed = null;
    if (system === "district") {
      var dc = T.district_cooling.published_tariff, vat = 1 + T.district_cooling.vat, usual = h.contracted_tons_range;
      billed = o.contracted_tons != null ? o.contracted_tons
        : (s.contracted_tons === "model_peak" || !usual) ? tons
        : usual[s.contracted_tons === "range_high" ? 1 : 0];
      months.forEach(function (row) {
        var th = row.cooling_heat_kwh / c.kwh_per_ton_hour;
        row.ton_hours = th;
        row.consumption_charge_aed = th * (dc.consumption_aed_per_ton_hour + s.fuel_surcharge_per_rth) * vat;
        row.capacity_charge_aed = paid ? dc.capacity_aed_per_ton_year * billed / 12 * vat : 0;
        row.meter_charge_aed = s.meter_charge_aed_per_month * vat;
        row.cooling_kwh = 0;
        row.bill_aed = row.bill_without_cooling_aed;
        row.cooling_cost_aed = row.consumption_charge_aed + row.capacity_charge_aed + row.meter_charge_aed;
      });
    } else if (system !== "own") throw new Error("system must be 'own' or 'district'");
    var year = {};
    ["cooling_heat_kwh", "sensible_heat_kwh", "latent_heat_kwh", "cooling_kwh", "other_kwh", "cooling_cost_aed",
      "bill_aed", "bill_without_cooling_aed", "hours_cooling"].forEach(function (k) {
      year[k] = months.reduce(function (a, r) { return a + r[k]; }, 0);
    });
    var spend = year.bill_without_cooling_aed + year.cooling_cost_aed;
    year.cooling_share_of_cost = spend ? year.cooling_cost_aed / spend : 0;
    if (system === "own") year.cooling_share_of_kwh = year.cooling_kwh / (year.cooling_kwh + year.other_kwh);
    return {months: months, year: year, heat_loss_w_per_k: loss, peak_load_kw: peakW / 1000, capacity_tons: tons, contracted_tons: billed,
      inputs: {home: h, envelope: e, scenario: s, thermostat_c: t, point: point, period: period,
        orientation: orientation, system: system}};
  }
  return {estimate: estimate, dewaElectricity: dewaElectricity, degreeHours: degreeHours, data: DATA};
});
