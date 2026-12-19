// The two calculators in "When Lahore loses power, what do generators emit?".
// The page holds the article in three languages; each gets its own controls. The emission factors, the
// Gulberg III reading, the square and the AQI breakpoints come from data.json and are written in here by
// build_public.py, with each language's words (strings.<lang>.json).
(() => {
  const DATA = {"factors": {"PM10": 0.508555, "NOx": 7.234605}, "box": {"reference_ug_m3": 148.9, "litres_per_hour_per_set": 40, "pm25_assumed_fraction_of_pm10": 1, "cases": [{"engines": 50, "minutes": 60, "side_m": 1500, "height_m": 45.0, "wind_m_s": 2.21, "emissions_ug_s": 2825305.5555555555, "added_ug_m3": 18.84537674542869, "illustrative_total_ug_m3": 167.7453767454287, "percent_increase": 12.65639808289368}, {"engines": 50, "minutes": 12, "side_m": 1500, "height_m": 45.0, "wind_m_s": 2.21, "emissions_ug_s": 2825305.5555555555, "added_ug_m3": 12.383072173954545, "illustrative_total_ug_m3": 161.28307217395457, "percent_increase": 8.316368149062823}, {"engines": 50, "minutes": 30, "side_m": 1500, "height_m": 45.0, "wind_m_s": 2.21, "emissions_ug_s": 2825305.5555555555, "added_ug_m3": 17.604110034269837, "illustrative_total_ug_m3": 166.50411003426984, "percent_increase": 11.822773696621784}, {"engines": 10, "minutes": 60, "side_m": 1500, "height_m": 45.0, "wind_m_s": 2.21, "emissions_ug_s": 565061.1111111111, "added_ug_m3": 3.769075349085739, "illustrative_total_ug_m3": 152.66907534908574, "percent_increase": 2.5312796165787366}, {"engines": 100, "minutes": 60, "side_m": 1500, "height_m": 45.0, "wind_m_s": 2.21, "emissions_ug_s": 5650611.111111111, "added_ug_m3": 37.69075349085738, "illustrative_total_ug_m3": 186.5907534908574, "percent_increase": 25.31279616578736}, {"engines": 50, "minutes": 60, "side_m": 1500, "height_m": 100, "wind_m_s": 2.21, "emissions_ug_s": 2825305.5555555555, "added_ug_m3": 8.480419535442913, "illustrative_total_ug_m3": 157.3804195354429, "percent_increase": 5.695379137302157}, {"engines": 50, "minutes": 60, "side_m": 1500, "height_m": 200, "wind_m_s": 2.21, "emissions_ug_s": 2825305.5555555555, "added_ug_m3": 4.240209767721456, "illustrative_total_ug_m3": 153.14020976772147, "percent_increase": 2.8476895686510786}, {"engines": 50, "minutes": 60, "side_m": 3000, "height_m": 45.0, "wind_m_s": 2.21, "emissions_ug_s": 2825305.5555555555, "added_ug_m3": 8.802055017134919, "illustrative_total_ug_m3": 157.7020550171349, "percent_increase": 5.911386848310892}, {"engines": 50, "minutes": 60, "side_m": 1500, "height_m": 45.0, "wind_m_s": 1, "emissions_ug_s": 2825305.5555555555, "added_ug_m3": 38.059253602049615, "illustrative_total_ug_m3": 186.9592536020496, "percent_increase": 25.560277771692153}], "index": {"breakpoints_pm_low_high_index_low_high": [[0, 9, 0, 50], [9.1, 35.4, 51, 100], [35.5, 55.4, 101, 150], [55.5, 125.4, 151, 200], [125.5, 225.4, 201, 300], [225.5, 325.4, 301, 500]], "first_hour_extra_ug_m3": 15.386487914130205, "end_extra_ug_m3": 18.84537674542869, "rows": [{"reference": "gulberg_iii", "assumed_constant_ug_m3": 148.9, "start_index": 224, "first_hour_mean_ug_m3": 164.28648791413022, "first_hour_index": 239, "end_ug_m3": 167.7453767454287, "end_index": 243}, {"reference": "gulberg_iii_2047", "assumed_constant_ug_m3": 150.5, "start_index": 226, "first_hour_mean_ug_m3": 165.8864879141302, "first_hour_index": 241, "end_ug_m3": 169.3453767454287, "end_index": 244}, {"reference": "hypothetical", "assumed_constant_ug_m3": 225.4, "start_index": 300, "first_hour_mean_ug_m3": 240.78648791413022, "first_hour_index": 331, "end_ug_m3": 244.2453767454287, "end_index": 338}], "hours": 1, "additional_engines": 50, "measured_engine_count": null, "verified_outage": null}}, "str": {"en": {"js_bubble_none": "No additional generators", "js_bubble_hour": "What if {n} more generators ran for an hour?", "js_bubble_min": "What if {n} more generators ran for {m} minutes?", "js_relative": "{p}% above the reading", "js_at_end": "Illustration after {m} minutes", "js_circle_alt": "The centre shows the measured reading of {ref} µg/m³. The orange ring adds {p}% to its area in this example.", "js_air_inputs": "{n} additional generators · 250 kVA each · 75% load · 40 L/hour each. Test area {km} km × {km} km, mixing depth {h} m, wind {u} m/s.", "js_calc_invalid": "Check the values. Total running time per set must fit within 24 hours a day.", "js_calc_head": "{h} hours per set each day · {l} litres a day", "js_calc_main": "{pm} kg of particles and {nox} kg of nitrogen oxides over {d} days", "js_calc_main_1": "{pm} kg of particles and {nox} kg of nitrogen oxides over 1 day", "js_calc_tail": "{l} litres of diesel at a cost of Rs {c}. Half as much time on diesel would save {half} litres."}, "ur": {"js_bubble_none": "کوئی اضافی جنریٹر نہیں", "js_bubble_hour": "اگر {n} مزید جنریٹر ایک گھنٹہ چلیں تو؟", "js_bubble_min": "اگر {n} مزید جنریٹر {m} منٹ چلیں تو؟", "js_relative": "ریڈنگ سے {p}% زیادہ", "js_at_end": "{m} منٹ بعد کی فرضی صورت", "js_circle_alt": "درمیان میں {ref} µg/m³ کی ناپی گئی ریڈنگ ہے۔ اس مثال میں نارنجی حلقہ اس کے رقبے میں {p}% اضافہ کرتا ہے۔", "js_air_inputs": "{n} اضافی جنریٹر · ہر ایک ⁦250 kVA⁩ · 75% لوڈ · ہر ایک 40 لیٹر فی گھنٹہ۔ آزمائشی رقبہ {km} کلومیٹر × {km} کلومیٹر، آمیزش کی گہرائی {h} میٹر، ہوا {u} میٹر فی سیکنڈ۔", "js_calc_invalid": "اعداد دوبارہ دیکھیں۔ ہر جنریٹر کے چلنے کا کل وقت دن کے 24 گھنٹوں کے اندر ہونا چاہیے۔", "js_calc_head": "ہر جنریٹر روزانہ {h} گھنٹے · روزانہ {l} لیٹر", "js_calc_main": "{d} دنوں میں {pm} کلوگرام ذرات اور {nox} کلوگرام نائٹروجن آکسائیڈز", "js_calc_main_1": "1 دن میں {pm} کلوگرام ذرات اور {nox} کلوگرام نائٹروجن آکسائیڈز", "js_calc_tail": "{l} لیٹر ڈیزل، جس کی لاگت {c} روپے ہے۔ ڈیزل پر چلنے کا وقت آدھا ہو تو {half} لیٹر بچیں گے۔"}, "hi": {"js_bubble_none": "कोई अतिरिक्त जनरेटर नहीं", "js_bubble_hour": "अगर {n} और जनरेटर एक घंटा चलें तो?", "js_bubble_min": "अगर {n} और जनरेटर {m} मिनट चलें तो?", "js_relative": "रीडिंग से {p}% ऊपर", "js_at_end": "{m} मिनट बाद की मिसाल", "js_circle_alt": "बीच का हिस्सा {ref} µg/m³ की नापी गई रीडिंग दिखाता है। इस मिसाल में नारंगी घेरा उसके क्षेत्रफल में {p}% जोड़ता है।", "js_air_inputs": "{n} अतिरिक्त जनरेटर · हर एक 250 kVA · 75% लोड · हर एक 40 लीटर/घंटा। परखा गया इलाक़ा {km} km × {km} km, मिश्रण की गहराई {h} m, हवा {u} m/s।", "js_calc_invalid": "आंकड़े जाँचें। हर जनरेटर के चलने का कुल समय दिन के 24 घंटों के अंदर होना चाहिए।", "js_calc_head": "हर जनरेटर रोज़ {h} घंटे · रोज़ {l} लीटर", "js_calc_main": "{d} दिन में {pm} kg कण और {nox} kg नाइट्रोजन ऑक्साइड", "js_calc_main_1": "1 दिन में {pm} kg कण और {nox} kg नाइट्रोजन ऑक्साइड", "js_calc_tail": "{l} लीटर डीज़ल, जिसकी लागत {c} रुपये है। डीज़ल पर आधा समय होता तो {half} लीटर बचते।"}}};
  const factors = DATA.factors, box = DATA.box;
  const fill = (s, v) => s.replace(/\{(\w+)\}/g, (_, k) => v[k]);
  const format = n => n.toLocaleString('en-US', {maximumFractionDigits: 3});
  const text = s => { const d = document.createElement('span'); d.textContent = s; return d.innerHTML; };

  function fuel(root, S) {
    const fields = [...root.querySelectorAll('.fields input')];
    const output = root.querySelector('[data-k="result"]');
    const save = root.querySelector('[data-k="export"]');
    if (!fields.length || !output || !save) return;
    let record;
    function calculate() {
      const [sets, rate, starts, minutes, days, price] = fields.map(el => el.valueAsNumber);
      save.disabled = fields.some(el => !el.value || !el.checkValidity()) || starts * minutes > 1440;
      if (save.disabled) { output.textContent = S.js_calc_invalid; return; }
      const hours = starts * minutes / 60;
      const litres = sets * rate * hours * days;
      const spend = Math.round(litres * price * 100) / 100;
      const pm = litres * factors.PM10 / 100, nox = litres * factors.NOx / 100;
      record = {status: 'Hypothetical, no measured air impact', sets, litres_per_hour: rate, starts_per_day: starts,
        minutes_per_run: minutes, days, diesel_litres: litres, pkr_per_litre: price, diesel_cost_pkr: spend, customer_share: null,
        PM10_kg: pm, NOx_kg: nox, kg_per_100_litres: factors,
        source: 'https://www.epa.gov/sites/default/files/2020-10/documents/c03s03.pdf#page=6'};
      output.innerHTML = '<b>' + text(fill(S.js_calc_head, {h: format(hours), l: format(sets * rate * hours)})) + '</b>' +
        '<strong>' + text(fill(days === 1 ? S.js_calc_main_1 : S.js_calc_main, {pm: format(pm), nox: format(nox), d: days})) + '</strong>' +
        text(fill(S.js_calc_tail, {l: format(litres), c: format(spend), half: format(litres / 2)}));
    }
    fields.forEach(el => el.addEventListener('input', calculate));
    root.querySelectorAll('[data-case]').forEach(btn => btn.addEventListener('click', () => {
      if (btn.dataset.case === 'reset') fields.forEach(el => el.value = el.defaultValue);
      else btn.dataset.case.split(',').forEach((v, i) => fields[i + 2].value = v);
      calculate();
    }));
    save.addEventListener('click', () => {
      const a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([JSON.stringify(record, null, 2)], {type: 'application/json'}));
      a.download = 'diesel-scenario.json'; a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    });
    calculate();
  }

  function circle(root, S) {
    const ref = box.reference_ug_m3, base = box.cases[0];
    const el = k => root.querySelector('[data-k="' + k + '"]');
    const inputs = [...root.querySelectorAll('.bubble-controls select')];
    if (inputs.length !== 5 || !el('extra')) return;
    function usIndex(pm) {
      const c = Math.floor(pm * 10) / 10;
      const [low, high, from, to] = box.index.breakpoints_pm_low_high_index_low_high.find(([a, b]) => a <= c && c <= b);
      return Math.round(from + (to - from) * (c - low) / (high - low));
    }
    function redraw() {
      const [n, minutes, km, h, u] = inputs.map(sel => Number(sel.value));
      const side = km * 1000;
      const q = n * base.emissions_ug_s / base.engines;
      const extra = -q * Math.expm1(-u * minutes * 60 / side) / (u * side * h);
      const k = u / side;
      const at60 = extra * Math.exp(-k * (3600 - minutes * 60));
      const mean = (q / (u * side * h) * minutes * 60 - at60 / k) / 3600;
      el('aqi-values').textContent = usIndex(ref) + ' → ' + usIndex(ref + mean);
      const percent = (100 * extra / ref).toFixed(1);
      // The blue radius is fixed. The upper ranges of the selectors still fit the viewBox.
      el('extra').setAttribute('r', 116 * Math.sqrt(1 + extra / ref));
      el('bubble-title').textContent = n === 0 ? S.js_bubble_none :
        fill(minutes === 60 ? S.js_bubble_hour : S.js_bubble_min, {n, m: minutes});
      el('delta').textContent = '+' + extra.toFixed(1) + ' µg/m³';
      el('relative').textContent = fill(S.js_relative, {p: percent});
      el('combined').textContent = (ref + extra).toFixed(1) + ' µg/m³';
      el('at-end').textContent = fill(S.js_at_end, {m: minutes});
      el('circle-alt').setAttribute('aria-label', fill(S.js_circle_alt, {ref, p: percent}));
      el('air-inputs').textContent = fill(S.js_air_inputs, {n, km, h, u});
    }
    inputs.forEach(sel => sel.addEventListener('change', redraw));
    el('restore-air').addEventListener('click', () => {
      [base.engines, base.minutes, base.side_m / 1000, base.height_m, base.wind_m_s].forEach((v, i) => inputs[i].value = v);
      redraw();
    });
    redraw();
  }

  function start() {
    document.querySelectorAll('article[data-lang]').forEach(root => {
      const S = DATA.str[root.dataset.lang] || DATA.str.en;
      fuel(root, S); circle(root, S);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
