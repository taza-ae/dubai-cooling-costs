// The calculator page: reads the inputs, runs the model three times (careful, typical, leaky and hot) and draws.
(function () {
  "use strict";
  var M = window.CoolingModel, D = window.COOLING_DATA, A = D.assumptions, T = D.tariffs;
  var $ = function (id) { return document.getElementById(id); };
  var lang = "en";

  var TXT = {
    en: {
      h1: "What air conditioning adds to a Dubai electricity bill",
      lead: "A model, not a meter reading: hourly temperature history, a simple heat balance of the home and the official DEWA slab tariff. Every assumption is listed below and in the repository.",
      home: "Home", envelope: "How it is built", thermostat: "Thermostat", system: "Cooling comes from",
      own: "Own AC units", district: "District cooling", cap: "Yearly capacity charge is paid by",
      capme: "Me", capowner: "The owner", tons: "Contracted capacity in tons, from your cooling agreement", tonserr: "Enter a figure between 0.1 and 60 tons. Until then the model's own estimate is used.", othererr: "Enter a figure between 0 and 5,000 kWh a month. Until then the home's usual figure is used.", heroalt: "A model of a living room: afternoon sun through the window, an air conditioner on the wall", more: "More settings", point: "Part of the city",
      orientation: "Windows face", other: "Electricity for everything else, kWh a month",
      period: "Weather of the years", yearh: "Cooling over a year", aug: "Electricity bill in August",
      jan: "Electricity bill in January", lcool: "Cooling", lrest: "Everything else",
      lrange: "Careful home to leaky, hot home", tableh: "Month by month", cmonth: "Month",
      ckwh: "Cooling, kWh", ccool: "Cooling, AED", cbill: "Electricity bill, AED", total: "Year",
      billnote: "The bill is electricity only, with the fuel surcharge and 5% VAT. Water, sewerage, the housing fee and the meter charge are on the same DEWA bill and are not shown here.",
      ash: "What this assumes",
      aslink: "The method, every constant and the comparison with official statistics are in the <a href=\"https://github.com/taza-ae/dubai-cooling-costs\">repository</a>. For water, sewerage and the housing fee see <a href=\"https://github.com/taza-ae/dubai-home-running-costs\">dubai-home-running-costs</a>.",
      foot: "Made by <a href=\"https://taza.ae/\">Taza</a>, a free map of Dubai homes with what they sell and rent for. The tariff is DEWA's, checked on <span id=\"checked\"></span>. This page sends nothing anywhere: the sums run in your browser.",
      months: ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
      aed: "AED {n}", ayear: "AED {n} a year", range: "Between AED {a} and AED {b}, depending on the unit, the air leaks and the shading",
      ofwhich: "of which cooling AED {n}", coolbill: "cooling bill AED {n}",
      degree: "One degree warmer on the thermostat: about AED {n} less a year ({p}%).",
      degreeup: "At {t} °C this home needs almost no cooling in the model.",
      kwh: "{n} kWh", chart: "Electricity bill by month, AED: cooling and everything else",
      chartdc: "Cost by month, AED: district cooling bill and the electricity bill",
      points: {coast: "By the sea, the old town and the creek", coast_west: "Coast to the south-west, towards Jebel Ali",
        suburbs: "Suburbs behind the coast", inland: "Inland, towards the desert"},
      orient: {mixed: "Different sides", north: "North", east: "East", south: "South", west: "West"},
      dc: "<p><strong>District cooling.</strong> Your electricity bill no longer carries the cooling. Instead the provider bills AED {c} for every ton-hour of cooling used, a fuel surcharge of AED {f1} to {f2} per ton-hour, and AED {d} a year for each ton of contracted capacity, used or not. These are the tariffs Empower published in its 2022 prospectus; other providers publish the structure and not the rates.</p><p>This home: {t} tons contracted (the model's own figure is its peak load plus 15%; agreements are often sized higher, so enter yours), {h} ton-hours a year. Consumption AED {u} a year, capacity AED {k} a year{who}. Fan coil units inside the flat still run on your DEWA meter and are not counted.</p>",
      whome: "", whoowner: " (paid by the owner in this case)",
      as: ["Weather: hourly air temperature and humidity of {period} from the ERA5 reanalysis for this part of the city, not a forecast. ERA5 runs about one degree cooler than the airport on summer afternoons, which the hot case allows for.",
        "The home: {area} m² of floor, {wall} m² of outside wall of which {win}% is glass{roof}, {people} people.",
        "The typical case: a unit that moves {cop} kWh of heat per kWh of electricity, half an air change an hour, blinds that stop {shade}% of the sun, windows open instead of cooling when it is at least {margin} °C cooler outside than the setting.",
        "The thermostat stays at one setting all day and all year. A home left empty and switched off over the summer costs less than this.",
        "Electricity is priced with DEWA's residential slab tariff ({s1}, {s2}, {s3} and {s4} fils per kWh, band by band), the fuel surcharge of {fs} fils and 5% VAT. Cooling is the difference between the bill with it and without it."],
      roof: ", {r} m² of roof"
    },
    ar: {
      h1: "كم يضيف التكييف إلى فاتورة الكهرباء في دبي",
      lead: "هذا نموذج حسابي وليس قراءة عدّاد: سجل درجات الحرارة لكل ساعة، وميزان حراري مبسّط للمنزل، وتعرفة الشرائح الرسمية لهيئة كهرباء ومياه دبي. كل الافتراضات مذكورة أدناه وفي المستودع.",
      home: "المنزل", envelope: "طريقة البناء", thermostat: "درجة التكييف", system: "مصدر التبريد",
      own: "مكيّفات خاصة", district: "تبريد المناطق", cap: "رسم السعة السنوي يدفعه",
      capme: "أنا", capowner: "المالك", tons: "السعة المتعاقد عليها بالطن، من اتفاقية التبريد", tonserr: "أدخل رقماً بين 0.1 و60 طناً. إلى ذلك الحين يُستخدم تقدير النموذج.", othererr: "أدخل رقماً بين 0 و5000 ك.و.س في الشهر. إلى ذلك الحين يُستخدم الرقم المعتاد للمنزل.", heroalt: "مجسّم لغرفة معيشة: شمس العصر عبر النافذة ومكيّف على الجدار", more: "إعدادات أخرى", point: "المنطقة من المدينة",
      orientation: "اتجاه النوافذ", other: "كهرباء كل ما عدا التكييف، كيلوواط ساعة في الشهر",
      period: "طقس السنوات", yearh: "التكييف خلال سنة", aug: "فاتورة الكهرباء في أغسطس",
      jan: "فاتورة الكهرباء في يناير", lcool: "التكييف", lrest: "كل ما عداه",
      lrange: "من منزل مقتصد إلى منزل حار كثير التسرّب", tableh: "شهراً بشهر", cmonth: "الشهر",
      ckwh: "التكييف، ك.و.س", ccool: "التكييف، درهم", cbill: "فاتورة الكهرباء، درهم", total: "السنة",
      billnote: "الفاتورة للكهرباء فقط مع رسم الوقود وضريبة القيمة المضافة 5%. المياه والصرف الصحي ورسم السكن ورسم العدّاد تظهر في فاتورة الهيئة نفسها وليست محسوبة هنا.",
      ash: "افتراضات الحساب",
      aslink: "الطريقة وكل الثوابت والمقارنة مع الإحصاءات الرسمية في <a href=\"https://github.com/taza-ae/dubai-cooling-costs\">المستودع</a>. للمياه والصرف الصحي ورسم السكن انظر <a href=\"https://github.com/taza-ae/dubai-home-running-costs\">dubai-home-running-costs</a>.",
      foot: "من إعداد <a href=\"https://taza.ae/\">Taza</a>، خريطة مجانية لمنازل دبي وأسعار بيعها وإيجارها. التعرفة تعرفة هيئة كهرباء ومياه دبي، تاريخ التحقق <span id=\"checked\"></span>. هذه الصفحة لا ترسل أي بيانات: الحساب يجري في متصفحك.",
      months: ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"],
      aed: "{n} درهم", ayear: "{n} درهم في السنة", range: "بين {a} و{b} درهم، بحسب المكيّف وتسرّب الهواء والتظليل",
      ofwhich: "منها التكييف {n} درهم", coolbill: "فاتورة التبريد {n} درهم",
      degree: "رفع درجة التكييف درجة واحدة يوفّر نحو {n} درهم في السنة ({p}%).",
      degreeup: "عند {t} °م لا يكاد هذا المنزل يحتاج إلى تبريد في النموذج.",
      kwh: "{n} ك.و.س", chart: "فاتورة الكهرباء شهرياً بالدرهم: التكييف وكل ما عداه",
      chartdc: "التكلفة شهرياً بالدرهم: فاتورة تبريد المناطق وفاتورة الكهرباء",
      points: {coast: "قرب البحر، المدينة القديمة والخور", coast_west: "الساحل جنوب غرب المدينة باتجاه جبل علي",
        suburbs: "الضواحي خلف الساحل", inland: "الداخل باتجاه الصحراء"},
      orient: {mixed: "جهات مختلفة", north: "الشمال", east: "الشرق", south: "الجنوب", west: "الغرب"},
      dc: "<p><strong>تبريد المناطق.</strong> لا تعود فاتورة الكهرباء تحمل التبريد. يحاسبك المزوّد بـ{c} درهم عن كل طن ساعة تبريد مستهلكة، ورسم وقود من {f1} إلى {f2} درهم لكل طن ساعة، و{d} درهم في السنة عن كل طن من السعة المتعاقد عليها سواء استُخدمت أم لا. هذه تعرفة «إمباور» المنشورة في نشرة الاكتتاب لعام 2022؛ المزوّدون الآخرون ينشرون بنية الرسوم دون الأسعار.</p><p>هذا المنزل: {t} طن متعاقد عليه (رقم النموذج هو الحمل الأقصى زائد 15%؛ الاتفاقيات تُحدَّد غالباً بسعة أعلى، فأدخل سعتك)، {h} طن ساعة في السنة. الاستهلاك {u} درهم في السنة، والسعة {k} درهم في السنة{who}. وحدات المراوح داخل الشقة تبقى على عدّاد الكهرباء وليست محسوبة.</p>",
      whome: "", whoowner: " (يدفعها المالك في هذه الحالة)",
      as: ["الطقس: درجة حرارة الهواء والرطوبة لكل ساعة في السنوات {period} من بيانات ERA5 لهذه المنطقة من المدينة، وليس توقعاً. بيانات ERA5 أبرد بنحو درجة من قياسات المطار في ظهيرة الصيف، والحالة الحارة تأخذ ذلك في الحساب.",
        "المنزل: {area} م² مساحة، {wall} م² جدران خارجية منها {win}% زجاج{roof}، {people} أشخاص.",
        "الحالة النموذجية: مكيّف ينقل {cop} ك.و.س من الحرارة لكل ك.و.س كهرباء، نصف تبديل هواء في الساعة، ستائر تحجب {shade}% من الشمس، وتُفتح النوافذ بدل التبريد إذا كان الخارج أبرد من الدرجة المضبوطة بـ{margin} °م على الأقل.",
        "درجة التكييف ثابتة طوال اليوم وطوال السنة. المنزل المغلق والمطفأ تكييفه في الصيف يكلّف أقل من ذلك.",
        "الكهرباء محسوبة بتعرفة الشرائح السكنية للهيئة ({s1} و{s2} و{s3} و{s4} فلساً لكل ك.و.س، شريحة بعد شريحة) ورسم الوقود {fs} فلس وضريبة 5%. تكلفة التكييف هي الفرق بين الفاتورة معه وبدونه."],
      roof: "، {r} م² سقف"
    }
  };

  function t(key, vars) {
    var s = TXT[lang][key];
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
    fill($("point"), Object.keys(D.climate), function (k) { return TXT[lang].points[k]; }, keep);
    fill($("orientation"), ["mixed", "north", "east", "south", "west"], function (k) { return TXT[lang].orient[k]; }, keep);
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
    var W = 640, H = 250, L = 38, R = 6, top = 10, bottom = 26, rtl = lang === "ar";
    var tot = function (r, i) { return r.months[i].bill_without_cooling_aed + r.months[i].cooling_cost_aed; };
    var max = 0, i;
    for (i = 0; i < 12; i++) max = Math.max(max, tot(hi, i), tot(c, i));
    var step = [20, 50, 100, 200, 500, 1000, 2000, 5000].filter(function (s) { return max / s <= 5; })[0] || 10000;
    var topv = Math.ceil(max / step) * step, ph = H - top - bottom, pw = W - L - R, bw = pw / 12;
    var y = function (v) { return top + ph - v / topv * ph; };
    var s = "<svg viewBox=\"0 0 " + W + " " + H + "\" xmlns=\"http://www.w3.org/2000/svg\">";
    for (var v = 0; v <= topv; v += step) {
      s += "<line x1=\"" + L + "\" x2=\"" + (W - R) + "\" y1=\"" + y(v) + "\" y2=\"" + y(v) + "\" stroke=\"var(--line)\"/>";
      s += "<text x=\"" + (rtl ? W - R : L - 5) + "\" y=\"" + (y(v) + (rtl ? -3 : 4)) + "\" text-anchor=\"end\">" + n0(v) + "</text>";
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
      s += "<text x=\"" + cx + "\" y=\"" + (H - 8) + "\" text-anchor=\"middle\">" + (lang === "ar" ? (i + 1) : TXT.en.months[i]) + "</text>";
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
    $("tons").placeholder = n1(c.capacity_tons);
    $("year").textContent = t("ayear", {n: n0(c.year.cooling_cost_aed)});
    $("yearrange").textContent = t("range", {a: n0(lo.year.cooling_cost_aed), b: n0(hi.year.cooling_cost_aed)});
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
      rows += "<tr><td>" + TXT[lang].months[i] + "</td><td class=\"n\">" + (dc ? "–" : n0(m[i].cooling_kwh)) +
        "</td><td class=\"n\">" + n0(m[i].cooling_cost_aed) + "</td><td class=\"n\">" + n0(m[i].bill_aed) + "</td></tr>";
    }
    $("rows").innerHTML = rows;
    $("tk").textContent = dc ? "–" : n0(c.year.cooling_kwh);
    $("tc").textContent = n0(c.year.cooling_cost_aed);
    $("tb").textContent = n0(c.year.bill_aed);

    var note = $("dcnote");
    note.hidden = !dc;
    if (dc) {
      var e = T.district_cooling.empower, use = 0, capc = 0, th = 0;
      m.forEach(function (r) { use += r.consumption_charge_aed; capc += r.capacity_charge_aed; th += r.ton_hours; });
      var full = M.estimate(Object.assign(inputs("central"), {capacity_paid_by_resident: true}));
      var capfull = full.months.reduce(function (a, r) { return a + r.capacity_charge_aed; }, 0);
      note.innerHTML = t("dc", {c: e.consumption_aed_per_ton_hour, f1: e.fuel_surcharge_aed_per_ton_hour_range[0],
        f2: e.fuel_surcharge_aed_per_ton_hour_range[1], d: n0(e.capacity_aed_per_ton_year),
        t: n1(inputs("central").contracted_tons || c.capacity_tons),
        h: n0(th), u: n0(use), k: n0(capfull), who: t(state.cap === "me" ? "whome" : "whoowner")});
    }

    var s = c.inputs.scenario, h = c.inputs.home, sl = T.dewa.electricity_slabs.value;
    var vars = {period: $("period").value.replace("-", "–"), area: h.floor_area_m2, wall: h.outside_wall_m2,
      win: n0(h.window_share * 100), roof: h.roof_m2 ? t("roof", {r: h.roof_m2}) : "", people: h.people, cop: s.cop,
      shade: n0((1 - s.window_shading) * 100), margin: s.open_window_margin_c,
      s1: n0(sl[0].aed_per_kwh * 100), s2: n0(sl[1].aed_per_kwh * 100), s3: n0(sl[2].aed_per_kwh * 100),
      s4: n0(sl[3].aed_per_kwh * 100), fs: n0(T.dewa.fuel_surcharge_aed_per_kwh.value * 100)};
    $("as").innerHTML = TXT[lang].as.map(function (line) {
      for (var k in vars) line = line.split("{" + k + "}").join(vars[k]);
      return "<li>" + line + "</li>";
    }).join("");
  }

  function setLang(l) {
    lang = l;
    document.documentElement.lang = l;
    document.documentElement.dir = l === "ar" ? "rtl" : "ltr";
    $("l-en").classList.toggle("on", l === "en");
    $("l-ar").classList.toggle("on", l === "ar");
    document.querySelectorAll("[data-t]").forEach(function (el) { el.innerHTML = TXT[l][el.getAttribute("data-t")]; });
    document.querySelectorAll("[data-alt]").forEach(function (el) { el.alt = TXT[l][el.getAttribute("data-alt")]; });
    $("checked").textContent = T.dewa.checked;
    fillAll(true);
    draw();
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
  $("l-en").addEventListener("click", function () { setLang("en"); });
  $("l-ar").addEventListener("click", function () { setLang("ar"); });
  setLang((location.hash === "#ar" || /^ar\b/.test(navigator.language || "")) ? "ar" : "en");
})();
