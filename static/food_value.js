/* 食材营养性价比计算器（/food-value）。数据和文字由页面里的两个 JSON 提供：
   #fvData：scripts/build_food_value.py 生成的 data/food_value_tool.json 中当前地区的部分
   #fvText：界面文字（简体 / 繁体 / 日语各自的模板里写） */
(function () {
  var D = JSON.parse(document.getElementById('fvData').textContent);
  var T = JSON.parse(document.getElementById('fvText').textContent);
  var $ = function (id) { return document.getElementById(id); };
  var IDX = {}; D.keys.forEach(function (k, i) { IDX[k] = i; });
  var DV_KEYS = ['protein', 'fiber', 'calcium', 'iron', 'potassium', 'magnesium', 'zinc', 'vit_a', 'vit_c'];
  var COLOR = { grain: '#e8b23a', soy: '#198754', meat: '#d1495b', veg: '#4f7fe0', fruit: '#f08c3a', oil: '#8a94a6' };
  var STORE = 'calmy_food_value_' + T.region;

  var saved = {};
  try { saved = JSON.parse(localStorage.getItem(STORE) || '{}'); } catch (e) { saved = {}; }
  var foods = D.foods.map(function (f) {
    var p = saved[f.n];
    return { f: f, price: (typeof p === 'number' && p > 0) ? p : f.p };
  });
  var group = 'all';

  function fmt(v, digits) {
    return v.toLocaleString(T.locale, { minimumFractionDigits: digits, maximumFractionDigits: digits });
  }
  function money(v) { return T.money.replace('{v}', fmt(v, v < 10 && T.digits < 2 ? T.digits + 1 : T.digits)); }

  // 可食部每 kg 的价格
  function edibleKg(it) { return it.price / it.f.k / it.f.e; }

  // 返回 {v: 数值, text: 显示文字}；v 为 null 表示这种食物不含该营养素
  function metric(it, m) {
    var pe = edibleKg(it), n = it.f.v;
    if (m === 'protein') {
      var pr = n[IDX.protein];
      return pr > 0.5 ? { v: pe / pr, text: money(pe / pr) } : { v: null };
    }
    if (m === 'kcal') {
      var kc = n[IDX.kcal];
      return kc > 0 ? { v: pe * 100 / kc, text: money(pe * 100 / kc) } : { v: null };
    }
    if (m === 'nr9') {
      var grams = 1000 / pe * D.unit, s = 0;
      DV_KEYS.forEach(function (k) { s += Math.min(n[IDX[k]] * grams / 100 / D.dv[k], 1); });
      var pct = s / DV_KEYS.length * 100;
      return { v: pct, text: fmt(pct, 0) + '%' };
    }
    // 只吃这一种食物，吃够一天参考量的该营养素要花多少钱
    var k = m.slice(3), per100 = n[IDX[k]];
    if (!(per100 > 0)) return { v: null };
    var g = D.dv[k] / per100 * 100;           // 需要的可食部克数
    var cost = pe * g / 1000;
    return { v: cost, text: money(cost), grams: g };
  }

  function amountText(g) {
    return g >= 1000 ? T.kg.replace('{v}', fmt(g / 1000, 1)) : T.g.replace('{v}', fmt(g, 0));
  }

  function render() {
    var m = $('fvMetric').value, higher = (m === 'nr9');
    var rows = foods.filter(function (it) { return group === 'all' || it.f.g === group; })
      .map(function (it) { var r = metric(it, m); r.it = it; return r; });
    var ok = rows.filter(function (r) { return r.v !== null; });
    var none = rows.filter(function (r) { return r.v === null; });
    ok.sort(function (a, b) { return higher ? b.v - a.v : a.v - b.v; });
    var vmax = Math.max.apply(null, ok.map(function (r) { return r.v; }).concat([1e-9]));
    // 花费类指标差距常达几十倍，用平方根刻度让便宜的食物也看得出差别
    var scale = function (v) { return higher ? v / vmax : Math.sqrt(v / vmax); };

    $('fvHint').textContent = T.hint[m.indexOf('dv_') === 0 ? 'dv' : m];
    var html = ok.concat(none).map(function (r, i) {
      var it = r.it, f = it.f, edited = Math.abs(it.price - f.p) > 1e-9;
      var bar = r.v === null ? '<span class="text-muted small">' + T.none + '</span>'
        : '<div class="fv-bar"><span style="width:' + Math.max(2, scale(r.v) * 100).toFixed(1) + '%;background:' + COLOR[f.g] + '"></span></div>';
      var liquid = /L|公升/.test(f.u);      // 牛奶按毫升显示（密度约 1.03）
      var extra = (r.grams && r.v !== null) ? '<small>' + T.need.replace('{v}',
        liquid ? T.ml.replace('{v}', fmt(r.grams / f.e / 1.03, 0)) : amountText(r.grams / f.e)) + '</small>' : '';
      return '<div class="fv-row">' +
        '<div class="fv-name"><span class="fv-rank">' + (r.v === null ? '–' : i + 1) + '</span>' +
          '<i style="background:' + COLOR[f.g] + '"></i>' + f.n +
          '<small>' + T.edible.replace('{v}', money(edibleKg(it))) + (f.e < 1 ? T.ediblePct.replace('{v}', Math.round(f.e * 100)) : '') + '</small></div>' +
        '<label class="fv-price"><input type="number" inputmode="decimal" min="0" step="any" data-n="' + f.n + '" value="' + +it.price.toFixed(2) + '"' +
          (edited ? ' class="edited"' : '') + ' aria-label="' + f.n + ' ' + T.priceLabel + '"><span>' + T.per.replace('{u}', f.u) + '</span></label>' +
        '<div class="fv-val">' + bar + '<b>' + (r.v === null ? '' : r.text) + '</b>' + extra + '</div>' +
        '</div>';
    }).join('');
    $('fvList').innerHTML = html;

    var top = ok.slice(0, 3).map(function (r) { return '<b>' + r.it.f.n + '</b>（' + r.text + '）'; });
    $('fvTop').innerHTML = top.length ? T.top.replace('{v}', top.join(T.sep)) : '';
    var nEdited = foods.filter(function (it) { return Math.abs(it.price - it.f.p) > 1e-9; }).length;
    $('fvEdited').textContent = nEdited ? T.edited.replace('{n}', nEdited) : '';
    $('fvReset').classList.toggle('d-none', !nEdited);
  }

  function save() {
    var out = {};
    foods.forEach(function (it) { if (Math.abs(it.price - it.f.p) > 1e-9) out[it.f.n] = it.price; });
    try { localStorage.setItem(STORE, JSON.stringify(out)); } catch (e) { /* 隐私模式下忽略 */ }
  }

  $('fvList').addEventListener('change', function (e) {
    var el = e.target;
    if (!el.dataset || !el.dataset.n) return;
    var v = parseFloat(el.value);
    foods.forEach(function (it) {
      if (it.f.n === el.dataset.n) it.price = (v > 0) ? v : it.f.p;
    });
    save();
    // 重新渲染会替换输入框；按 Tab 跳到下一个价格时，把焦点还给那个输入框
    setTimeout(function () {
      var a = document.activeElement, n = a && a.dataset ? a.dataset.n : null;
      render();
      if (n) {
        var next = [].filter.call($('fvList').querySelectorAll('input[data-n]'), function (x) { return x.dataset.n === n; })[0];
        if (next) { next.focus(); next.select(); }
      }
    }, 0);
  });
  $('fvMetric').addEventListener('change', render);
  $('fvGroups').addEventListener('click', function (e) {
    var b = e.target.closest('button[data-g]');
    if (!b) return;
    group = b.dataset.g;
    [].forEach.call($('fvGroups').querySelectorAll('button'), function (x) {
      x.classList.toggle('active', x === b);
      x.setAttribute('aria-pressed', x === b ? 'true' : 'false');
    });
    render();
  });
  $('fvReset').addEventListener('click', function () {
    foods.forEach(function (it) { it.price = it.f.p; });
    save(); render();
  });
  render();
})();
