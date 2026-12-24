// The calculator page: reads the inputs, runs the model three times (careful, typical, leaky and hot) and draws.
(function () {
  "use strict";
  var M = window.CoolingModel, D = window.COOLING_DATA, A = D.assumptions, T = D.tariffs;
  var $ = function (id) { return document.getElementById(id); };
  var lang = document.documentElement.lang, TXT = window.PAGE_TEXT;

  function t(key, vars) {
    var s = TXT[key];
    if (vars) for (var k in vars) s = s.split("{" + k + "}").join(vars[k]);
    return s;
  }
  function n0(x) { return Math.round(x).toLocaleString("en-US"); }
  function n1(x) { return (Math.round(x * 10) / 10).toString(); }

  var state = {system: "own", cap: "me"};

  function fill(select, keys, label, keep) {
    var was = keep ? select.value : null;
    select.innerHTML = "";
    keys.forEach(function (k) {
      var o = document.createElement("option");
      o.value = k; o.textContent = label(k); select.appendChild(o);
    });
    if (was) select.value = was;
  }
  function fillAll(keep) {
    fill($("home"), Object.keys(A.homes), function (k) { return A.homes[k].label[lang]; }, keep);
    fill($("envelope"), Object.keys(A.envelopes), function (k) { return A.envelopes[k].label[lang]; }, keep);
    fill($("point"), Object.keys(D.climate), function (k) { return TXT.points[k]; }, keep);
    fill($("orientation"), ["mixed", "north", "east", "south", "west"], function (k) { return TXT.orient[k]; }, keep);
    fill($("period"), Object.keys(D.climate.coast), function (k) { return k.replace("-", "–"); }, keep);
    if (!keep) { $("home").value = "flat_1br"; $("period").value = "2016-2025"; }
  }

  function inputs(scenario, thermostat) {
    var home = $("home").value, other = parseFloat($("other").value);
    var o = {home: home, envelope: $("envelope").value, scenario: scenario,
      thermostat_c: thermostat == null ? parseFloat($("thermostat").value) : thermostat,
      point: $("point").value, period: $("period").value, orientation: $("orientation").value,
      system: state.system, capacity_paid_by_resident: state.cap === "me", overrides: {}};
    var tons = parseFloat($("tons").value);
    var tonsRaw = $("tons").value.trim(), tonsBad = tonsRaw !== "" && !(isFinite(tons) && tons >= 0.1 && tons <= 60);
    var otherBad = $("other").value.trim() !== "" && !(isFinite(other) && other >= 0 && other <= 5000);
    $("tonserr").hidden = !tonsBad; $("tons").setAttribute("aria-invalid", tonsBad ? "true" : "false");
    $("othererr").hidden = !otherBad; $("other").setAttribute("aria-invalid", otherBad ? "true" : "false");
    if (state.system === "district" && isFinite(tons) && !tonsBad && tonsRaw !== "") o.contracted_tons = tons;
    if (isFinite(other) && !otherBad && other !== A.homes[home].other_electricity_kwh_month)
      o.overrides.other_electricity_kwh_month = other;
    return o;
  }

  function chart(c, lo, hi) {
    // drawn at the width it has on the page, so the labels keep their size on a phone
    var rtl = lang === "ar", W = Math.max(280, $("chart").clientWidth || 640), H = 250, L = rtl ? 4 : 40, R = rtl ? 40 : 4, top = 14, bottom = 26;
    var tot = function (r, i) { return r.months[i].bill_without_cooling_aed + r.months[i].cooling_cost_aed; };
    var max = 0, i;
    for (i = 0; i < 12; i++) max = Math.max(max, tot(hi, i), tot(c, i));
    var step = [20, 50, 100, 200, 500, 1000, 2000, 5000].filter(function (s) { return max / s <= 5; })[0] || 10000;
    var topv = Math.ceil(max / step) * step, ph = H - top - bottom, pw = W - L - R, bw = pw / 12;
    var y = function (v) { return top + ph - v / topv * ph; };
    var s = "<svg viewBox=\"0 0 " + W + " " + H + "\" xmlns=\"http://www.w3.org/2000/svg\">";
    for (var v = 0; v <= topv; v += step) {
      s += "<line x1=\"" + L + "\" x2=\"" + (W - R) + "\" y1=\"" + y(v) + "\" y2=\"" + y(v) + "\" stroke=\"var(--line)\"/>";
      s += "<text x=\"" + (rtl ? W - R + 5 : L - 5) + "\" y=\"" + (y(v) + 4) + "\" text-anchor=\"" + (rtl ? "start" : "end") + "\">" + n0(v) + "</text>";
    }
    for (i = 0; i < 12; i++) {
      var slot = rtl ? 11 - i : i, x = L + slot * bw + bw * 0.16, w = bw * 0.68;
      var rest = c.months[i].bill_without_cooling_aed, cool = c.months[i].cooling_cost_aed;
      s += "<rect x=\"" + x + "\" y=\"" + y(rest) + "\" width=\"" + w + "\" height=\"" + (y(0) - y(rest)) + "\" fill=\"var(--rest)\" rx=\"2\"/>";
      s += "<rect x=\"" + x + "\" y=\"" + y(rest + cool) + "\" width=\"" + w + "\" height=\"" + Math.max(0, y(rest) - y(rest + cool) - 1) + "\" fill=\"var(--cool)\" rx=\"2\"/>";
      var cx = x + w / 2;
      s += "<line x1=\"" + cx + "\" x2=\"" + cx + "\" y1=\"" + y(tot(hi, i)) + "\" y2=\"" + y(tot(lo, i)) + "\" stroke=\"var(--ink)\" stroke-width=\"1.5\"/>";
      s += "<line x1=\"" + (cx - 4) + "\" x2=\"" + (cx + 4) + "\" y1=\"" + y(tot(hi, i)) + "\" y2=\"" + y(tot(hi, i)) + "\" stroke=\"var(--ink)\" stroke-width=\"1.5\"/>";
      s += "<line x1=\"" + (cx - 4) + "\" x2=\"" + (cx + 4) + "\" y1=\"" + y(tot(lo, i)) + "\" y2=\"" + y(tot(lo, i)) + "\" stroke=\"var(--ink)\" stroke-width=\"1.5\"/>";
      s += "<text x=\"" + cx + "\" y=\"" + (H - 8) + "\" text-anchor=\"middle\">" + (rtl ? (i + 1) : TXT.months[i]) + "</text>";
    }
    return s + "</svg>";
  }

  function draw() {
    var home = A.homes[$("home").value];
    if ($("other").value === "" || $("other").dataset.home !== $("home").value) {
      $("other").value = home.other_electricity_kwh_month; $("other").dataset.home = $("home").value;
    }
    var temp = parseFloat($("thermostat").value);
    $("tshow").textContent = n1(temp) + (lang === "ar" ? " °م" : " °C");
    var c = M.estimate(inputs("central")), lo = M.estimate(inputs("low")), hi = M.estimate(inputs("high"));
    var dc = state.system === "district";
    $("capbox").hidden = !dc;
    var usual = home.contracted_tons_range;
    $("tons").placeholder = n1(M.estimate(Object.assign(inputs("central"), {contracted_tons: null, system: "district"})).contracted_tons);
    $("tonshint").textContent = t("tonshint", {a: usual[0], b: usual[1], m: n1(c.capacity_tons)});
    $("year").textContent = t("ayear", {n: n0(c.year.cooling_cost_aed)});
    $("yearrange").textContent = t(dc ? "rangedc" : "range", {a: n0(lo.year.cooling_cost_aed), b: n0(hi.year.cooling_cost_aed)});
    $("low").hidden = dc;
    var m = c.months;
    $("augbill").textContent = t("aed", {n: n0(m[7].bill_aed)});
    $("janbill").textContent = t("aed", {n: n0(m[0].bill_aed)});
    $("augcool").textContent = t(dc ? "coolbill" : "ofwhich", {n: n0(m[7].cooling_cost_aed)});
    $("jancool").textContent = t(dc ? "coolbill" : "ofwhich", {n: n0(m[0].cooling_cost_aed)});
    $("chart").innerHTML = chart(c, lo, hi);
    $("chart").setAttribute("aria-label", t(dc ? "chartdc" : "chart"));

    var warmer = M.estimate(inputs("central", temp + 1));
    var saved = c.year.cooling_cost_aed - warmer.year.cooling_cost_aed;
    $("degree").textContent = c.year.cooling_cost_aed < 1 ? t("degreeup", {t: n1(temp)})
      : t("degree", {n: n0(saved), p: n0(100 * saved / c.year.cooling_cost_aed)});

    var rows = "";
    for (var i = 0; i < 12; i++) {
      rows += "<tr><td>" + TXT.months[i] + "</td><td class=\"n\">" + (dc ? "–" : n0(m[i].cooling_kwh)) +
        "</td><td class=\"n\">" + n0(m[i].cooling_cost_aed) + "</td><td class=\"n\">" + n0(m[i].bill_aed) + "</td></tr>";
    }
    $("rows").innerHTML = rows;
    $("tk").textContent = dc ? "–" : n0(c.year.cooling_kwh);
    $("tc").textContent = n0(c.year.cooling_cost_aed);
    $("tb").textContent = n0(c.year.bill_aed);

    var note = $("dcnote");
    note.hidden = !dc;
    if (dc) {
      var e = T.district_cooling.published_tariff, sum = function (k, r) { return r.months.reduce(function (a, x) { return a + x[k]; }, 0); };
      var sc = c.inputs.scenario, mine = state.cap === "me";
      var line = function (label, v) { return "<tr><td>" + label + "</td><td class=\"n\">" + n0(v) + "</td></tr>"; };
      var html = "<h3>" + t("dcparts") + "</h3><table><tbody>" +
        line(t("dcuse", {h: n0(sum("ton_hours", c)), c: e.consumption_aed_per_ton_hour, f: sc.fuel_surcharge_per_rth}), sum("consumption_charge_aed", c)) +
        line(mine ? t("dccap", {t: n1(c.contracted_tons), d: n0(e.capacity_aed_per_ton_year)}) : t("dccapowner"), sum("capacity_charge_aed", c)) +
        line(t("dcmeter", {m: sc.meter_charge_aed_per_month}), sum("meter_charge_aed", c)) + "</tbody></table>";
      if (mine) {
        var tons = [c.capacity_tons, usual[0], (usual[0] + usual[1]) / 2, usual[1]].map(function (x) { return Math.round(x * 10) / 10; });
        if (tons.indexOf(Math.round(c.contracted_tons * 10) / 10) < 0) tons.push(Math.round(c.contracted_tons * 10) / 10);
        tons.sort(function (a, b) { return a - b; });
        html += "<h3>" + t("dctons") + "</h3><table><tbody>" + tons.map(function (x) {
          var on = x === Math.round(c.contracted_tons * 10) / 10;
          return "<tr" + (on ? " class=\"on\"" : "") + "><td>" + t("dctonsrow", {t: x}) + "</td><td class=\"n\">" +
            t("ayear", {n: n0(M.estimate(Object.assign(inputs("central"), {contracted_tons: x})).year.cooling_cost_aed)}) + "</td></tr>";
        }).join("") + "</tbody></table>";
      }
      note.innerHTML = html + "<p class=\"muted\">" + t("dcvat") + t("dcnote", {day: TXT.dcday,
        cap: T.district_cooling.regulator_caps.consumption_with_surcharge_aed_per_ton_hour}) + "</p>";
    }

    var s = c.inputs.scenario, h = c.inputs.home, sl = T.dewa.electricity_slabs.value;
    var vars = {period: $("period").value.replace("-", "–"), area: h.floor_area_m2, wall: h.outside_wall_m2,
      win: n0(h.window_share * 100), roof: h.roof_m2 ? t("roof", {r: h.roof_m2}) : "", people: h.people, cop: s.cop,
      offset: A.points[$("point").value].station_offset_c ? t("offset", {o: A.points[$("point").value].station_offset_c}) : "",
      shade: n0((1 - s.window_shading) * 100), margin: s.open_window_margin_c,
      s1: n0(sl[0].aed_per_kwh * 100), s2: n0(sl[1].aed_per_kwh * 100), s3: n0(sl[2].aed_per_kwh * 100),
      s4: n0(sl[3].aed_per_kwh * 100), fs: n0(T.dewa.fuel_surcharge_aed_per_kwh.value * 100)};
    $("as").innerHTML = TXT.as.map(function (line) {
      for (var k in vars) line = line.split("{" + k + "}").join(vars[k]);
      return "<li>" + line + "</li>";
    }).join("");
  }

  function seg(id, key) {
    $(id).addEventListener("click", function (ev) {
      var b = ev.target.closest("button");
      if (!b) return;
      state[key] = b.getAttribute("data-v");
      $(id).querySelectorAll("button").forEach(function (x) { x.classList.toggle("on", x === b); });
      draw();
    });
  }

  fillAll(false);
  seg("system", "system");
  seg("cap", "cap");
  $("f").addEventListener("input", draw);
  $("f").addEventListener("change", draw);
  var width = 0;
  window.addEventListener("resize", function () { if ($("chart").clientWidth !== width) { width = $("chart").clientWidth; draw(); } });
  if (location.hash === "#ar" && lang !== "ar") location.replace("ar/");
  draw();
})();
