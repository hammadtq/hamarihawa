// The two calculators in "When Lahore loses power, what do generators emit?".
// The page holds the article in three languages; each gets its own controls. The emission factors, the
// Gulberg III reading, the square and the AQI breakpoints come from data.json and are written in here by
// build_public.py, with each language's words (strings.<lang>.json).
(() => {
  const DATA = /*DATA*/ null;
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
