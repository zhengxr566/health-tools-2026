"""食材营养性价比：价格 × 营养素的计算和配图（SVG，简/繁）。

用法（在仓库根目录）：
    python scripts/build_food_value.py          # 生成图和 data/food_value_figures.json
    python scripts/build_food_value.py --print  # 另外打印文章里用到的所有表格数字

输出：
    static/img/food-protein-cost.svg、.hant.svg     —— 每 10 g 蛋白质的价格
    static/img/food-nutrient-per-yuan.svg、.hant.svg —— 1 元钱的营养覆盖率
    data/food_value_figures.json —— 尺寸、alt、说明文字和所在页面，app.py 读取后并入 FIGURES / PAGE_FIGURES

价格（元，零售，按购买时的毛重）：
    M = 商务部“36 个大中城市食用农产品零售价格”，2026 年 10 月 19–25 日
    N = 农业农村部“全国 500 个县集贸市场”监测，2026 年 11 月第 1 周（11 月 5 日）
    F = 福州市发改委“主副食品集超均价”，2026 年 10 月 29 日
    C = 许昌市发改委“主要食品价格表”，2026 年 5 月 29 日
    X = 信阳市浉河区发改委“主要食品价格监测表”，2026 年 4 月 14 日
营养素（每 100 g 可食部）：
    db:<名称> = 本站 data/nutrition_foods.json（台湾食药署食品营养成分资料库 / USDA FoodData Central SR Legacy）
    其余为生重数值，取自 USDA FoodData Central SR Legacy（猪后腿肉、去骨牛肉按偏瘦部位取整估算）
可食部比例为常见估计值（去壳、去骨、去皮、去根等），实际随品种和处理方式变化。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from i18n_hant import to_hant_text  # noqa: E402

IMG = ROOT / "static" / "img"
PAGE = "/guide/food-nutrition-cost"
FONT = {
    "hans": "'PingFang SC','Microsoft YaHei','Noto Sans SC','Noto Sans CJK SC',sans-serif",
    "hant": "'PingFang TC','Microsoft JhengHei','Noto Sans TC','Noto Sans CJK TC',sans-serif",
}
LANGS = ("hans", "hant")
INK, SOFT, GRID = "#1f2937", "#6b7280", "#e5e7eb"
GROUP_COLOR = {"主食": "#e8b23a", "豆奶蛋": "#198754", "肉鱼": "#d1495b", "蔬菜": "#4f7fe0",
               "水果": "#e8833a", "油脂": "#9ca3af"}

_DB_RAW = json.loads((ROOT / "data" / "nutrition_foods.json").read_text(encoding="utf-8"))
_DB = {f["n"]: dict(zip(_DB_RAW["keys"], f["v"])) for f in _DB_RAW["foods"]}
NUTS = ("kcal", "protein", "fiber", "calcium", "iron", "potassium", "magnesium", "zinc", "vit_a", "vit_c")


def db(name: str) -> list[float]:
    d = _DB[name]
    return [d[k] for k in NUTS]


# (名称, 类别, 价格 元/kg 毛重, 可食部比例, 价格来源, [kcal, 蛋白质 g, 膳食纤维 g, 钙 mg, 铁 mg, 钾 mg, 镁 mg, 锌 mg, 维生素 A μg RAE, 维生素 C mg])
FOODS = [
    ("大米", "主食", 6.43, 1.00, "M", [360, 7.1, 1.3, 28, 0.8, 115, 25, 1.1, 0, 0]),
    ("面粉", "主食", 6.00, 1.00, "M", [364, 10.3, 2.7, 15, 1.2, 107, 22, 0.7, 0, 0]),
    ("土豆", "主食", 2.15 * 2, 0.90, "F", [77, 2.0, 2.1, 12, 0.8, 425, 23, 0.3, 0, 19.7]),
    ("黄豆（干）", "豆奶蛋", 4.18 * 2, 1.00, "X", [446, 36.5, 9.3, 277, 15.7, 1797, 280, 4.9, 1, 6]),
    ("老豆腐", "豆奶蛋", 2.57 * 2, 1.00, "C", db("老豆腐")),
    ("鸡蛋", "豆奶蛋", 12.13, 0.88, "M", [143, 12.6, 0, 56, 1.8, 138, 12, 1.3, 160, 0]),
    # 纯牛奶 2.71 元/250 ml → 10.84 元/L，按密度 1.03 换算成每公斤
    ("纯牛奶", "豆奶蛋", 2.71 * 4 / 1.03, 1.00, "F", db("全脂牛奶")),
    ("花生米", "豆奶蛋", 6.92 * 2, 1.00, "X", [567, 25.8, 8.5, 92, 4.6, 705, 168, 3.3, 0, 0]),
    ("猪后腿肉", "肉鱼", 22.64, 1.00, "M", [190, 19.0, 0, 6, 0.9, 330, 21, 2.0, 2, 0]),
    ("白条鸡（整鸡）", "肉鱼", 25.34, 0.70, "M", [215, 18.6, 0, 11, 0.9, 189, 20, 1.3, 41, 0]),
    ("草鱼（活鱼）", "肉鱼", 23.14, 0.55, "M", [127, 17.8, 0, 41, 1.2, 333, 29, 1.5, 9, 1.6]),
    ("牛肉（去骨）", "肉鱼", 78.36, 1.00, "N", [125, 21.5, 0, 5, 2.3, 340, 22, 4.5, 0, 0]),
    ("大白菜", "蔬菜", 2.97, 0.90, "M", db("大白菜")),
    ("圆白菜", "蔬菜", 2.09 * 2, 0.86, "F", db("卷心菜")),
    ("胡萝卜", "蔬菜", 2.28 * 2, 0.96, "F", db("胡萝卜")),
    ("洋葱", "蔬菜", 4.82, 0.90, "M", db("洋葱")),
    ("茄子", "蔬菜", 6.30, 0.93, "M", db("茄子")),
    ("黄瓜", "蔬菜", 3.18 * 2, 0.92, "F", db("黄瓜")),
    ("空心菜", "蔬菜", 3.67 * 2, 0.76, "F", db("空心菜")),
    ("西红柿", "蔬菜", 4.19 * 2, 0.97, "F", db("番茄")),
    ("菠菜", "蔬菜", 8.64, 0.90, "M", db("菠菜")),
    ("西兰花", "蔬菜", 8.37, 0.83, "M", db("西兰花")),
    ("香蕉", "水果", 4.30 * 2, 0.60, "F", db("香蕉")),
    ("脐橙", "水果", 4.77 * 2, 0.74, "F", db("橙子")),
    ("苹果", "水果", 7.96 * 2, 0.80, "F", db("苹果")),
    # 大豆油 58.75 元/5 L，密度约 0.92
    ("大豆油", "油脂", 58.75 / 5 / 0.92, 1.00, "F", db("食用油（大豆油）")),
]

# 成人每日参考量：中国营养学会《中国居民膳食营养素参考摄入量（2023 版）》18–49 岁男女取中间值
DV = {"protein": 60, "fiber": 25, "calcium": 800, "iron": 15, "potassium": 2000,
      "magnesium": 330, "zinc": 10, "vit_a": 715, "vit_c": 100}


def compute() -> list[dict]:
    rows = []
    for name, group, price, edible, src, v in FOODS:
        n = dict(zip(NUTS, v))
        price_edible = price / edible                 # 元 / kg 可食部
        grams = 1000 / price_edible                   # 1 元买到的可食部克数
        per_yuan = {k: n[k] * grams / 100 for k in NUTS}
        cover = {k: min(per_yuan[k] / DV[k], 1.0) for k in DV}
        rows.append({
            "name": name, "group": group, "price": price, "edible": edible, "src": src,
            "price_edible": price_edible, "grams_per_yuan": grams,
            "per100": n, "per_yuan": per_yuan,
            "yuan_per_10g_protein": 10 / per_yuan["protein"] if n["protein"] > 0 else None,
            "yuan_per_1000kcal": 1000 / per_yuan["kcal"] if n["kcal"] > 0 else None,
            "nr9": sum(cover.values()) / len(cover) * 100,
            "cover": {k: c * 100 for k, c in cover.items()},
        })
    return rows


# 一日菜单（毛重 g，牛奶为 ml）：按《中国居民膳食指南（2022）》平衡膳食宝塔的量
MENU = [("大米", 150), ("面粉", 50), ("土豆", 100), ("老豆腐", 100), ("鸡蛋", 57), ("纯牛奶", 300),
        ("花生米", 10), ("猪后腿肉", 50), ("草鱼（活鱼）", 100), ("大白菜", 150), ("胡萝卜", 100),
        ("菠菜", 100), ("圆白菜", 150), ("脐橙", 250), ("大豆油", 25)]


def menu_summary(rows: list[dict], menu=MENU) -> dict:
    by = {r["name"]: r for r in rows}
    cost, tot = 0.0, {k: 0.0 for k in NUTS}
    items = []
    for name, g in menu:
        r = by[name]
        grams = g * (1.03 if name == "纯牛奶" else 1)    # 牛奶 ml → g
        c = r["price"] * grams / 1000
        cost += c
        items.append((name, g, c))
        for k in NUTS:
            tot[k] += r["per100"][k] * grams * r["edible"] / 100
    return {"cost": cost, "items": items, "total": tot, "pct": {k: tot[k] / DV[k] * 100 for k in DV}}


# ---------------------------------------------------------------------------
def L(lang, s):
    return to_hant_text(s) if lang == "hant" else s


def tx(x, y, s, size=13, fill=INK, anchor="start", weight="normal"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}">{escape(str(s))}</text>')


def doc(w, h, lang, title, body):
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT[lang]}" role="img">',
        f"<title>{escape(title)}</title>", f"<desc>{escape(title)}</desc>",
        f'<rect width="{w}" height="{h}" fill="#ffffff"/>', *body,
        f'<text x="{w - 14}" y="{h - 12}" text-anchor="end" font-size="12" fill="#9ca3af">calmyhealth.com</text>',
        "</svg>", ""])


def hbar(lang, title, sub, items, vmax, step, fmt, note, legend_groups):
    """items: [(label, value, group)]，从上到下画横条。"""
    W, rowh, top, l, r = 760, 26, 112, 150, 70
    H = top + rowh * len(items) + 74
    X = lambda v: l + v / vmax * (W - l - r)
    body = [tx(24, 40, L(lang, title), 21, weight="bold"), tx(24, 64, L(lang, sub), 12.5, SOFT)]
    lx = 24
    for g in legend_groups:
        body.append(f'<rect x="{lx}" y="80" width="12" height="12" rx="2" fill="{GROUP_COLOR[g]}"/>')
        body.append(tx(lx + 17, 91, L(lang, g), 12, SOFT))
        lx += 30 + 13 * len(g)
    v = 0
    while v <= vmax + 1e-9:
        body.append(f'<line x1="{X(v):.1f}" y1="{top - 6}" x2="{X(v):.1f}" y2="{top + rowh * len(items)}" stroke="{GRID}"/>')
        body.append(tx(X(v), top + rowh * len(items) + 18, fmt(v, axis=True), 11.5, SOFT, "middle"))
        v += step
    for i, (label, val, g) in enumerate(items):
        y = top + i * rowh
        body.append(tx(l - 10, y + 17, L(lang, label), 13, INK, "end"))
        w = max(X(min(val, vmax)) - l, 1.5)
        body.append(f'<rect x="{l}" y="{y + 5}" width="{w:.1f}" height="{rowh - 10}" rx="3" fill="{GROUP_COLOR[g]}"/>')
        body.append(tx(l + w + 6, y + 17, fmt(val), 12, INK))
    body.append(tx(24, H - 32, L(lang, note), 11, SOFT))
    return W, H, doc(W, H, lang, L(lang, title), body)


def chart_protein(lang, rows):
    items = sorted((r for r in rows if r["per100"]["protein"] >= 5), key=lambda r: r["yuan_per_10g_protein"])
    return hbar(lang, "每 10 g 蛋白质要花多少钱",
                "按可食部计算：价格 ÷ 可食部比例 ÷ 每 100 g 蛋白质 × 10；价格为 2026 年 10–11 月中国大陆零售参考价",
                [(r["name"], r["yuan_per_10g_protein"], r["group"]) for r in items], 4.0, 0.5,
                lambda v, axis=False: f"{v:.1f}" if axis else f"{v:.2f} 元",
                "米面的蛋白质缺少赖氨酸，利用率低于豆类、蛋奶和肉鱼，最好和它们搭配着吃。",
                ["豆奶蛋", "主食", "肉鱼"])


def chart_nr9(lang, rows):
    items = sorted((r for r in rows if r["group"] != "油脂"), key=lambda r: -r["nr9"])
    return hbar(lang, "1 元钱能买到多少营养",
                "1 元钱的食物能满足一天所需 9 种营养素的平均百分比（每种最多计 100%）",
                [(r["name"], r["nr9"], r["group"]) for r in items], 60, 10,
                lambda v, axis=False: f"{v:.0f}%",
                "9 种营养素：蛋白质、膳食纤维、钙、铁、钾、镁、锌、维生素 A、维生素 C；参考量按中国 DRIs 2023 成人中间值。",
                ["豆奶蛋", "蔬菜", "主食", "水果", "肉鱼"])


FIGS = {
    "food-protein-cost": (chart_protein,
                          "蛋白质性价比条形图：大米、面粉、黄豆、豆腐、鸡蛋、牛奶、花生、猪肉、鸡肉、草鱼、牛肉每 10 g 蛋白质的价格",
                          "每 10 g 蛋白质的价格（按可食部计算，2026 年 10–11 月中国大陆零售参考价）。黄豆和豆腐最便宜，牛肉最贵。"),
    "food-nutrient-per-yuan": (chart_nr9,
                               "营养性价比条形图：25 种食材每 1 元能满足一天 9 种营养素需要的平均百分比",
                               "1 元钱能买到的营养：黄豆遥遥领先，其次是胡萝卜、花生和便宜的深色、十字花科蔬菜；肉类和苹果的营养性价比最低。"),
}


def main():
    rows = compute()
    meta = {}
    for key, (fn, alt, cap) in FIGS.items():
        for lang in LANGS:
            w, h, svg = fn(lang, rows)
            (IMG / f"{key}{'' if lang == 'hans' else '.' + lang}.svg").write_text(svg, encoding="utf-8", newline="\n")
        meta[key] = {"w": w, "h": h, "page": PAGE, "alt": alt, "caption": cap}
    (ROOT / "data" / "food_value_figures.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1),
                                                          encoding="utf-8", newline="\n")
    print("wrote", len(FIGS) * len(LANGS), "charts")
    if "--print" in sys.argv:
        print_tables(rows)


def print_tables(rows):
    print(f"\n{'食物':<10}{'元/kg':>7}{'可食':>6}{'可食元/kg':>9}{'g/元':>6}{'kcal/元':>8}{'蛋白g/元':>8}{'元/10g蛋白':>10}{'元/1000kcal':>11}{'NR9':>6}")
    for r in sorted(rows, key=lambda r: -r["nr9"]):
        p10 = f"{r['yuan_per_10g_protein']:.2f}" if r["yuan_per_10g_protein"] else "-"
        print(f"{r['name']:<10}{r['price']:>7.2f}{r['edible']:>6.0%}{r['price_edible']:>9.2f}{r['grams_per_yuan']:>6.0f}"
              f"{r['per_yuan']['kcal']:>8.0f}{r['per_yuan']['protein']:>8.1f}{p10:>10}{r['yuan_per_1000kcal']:>11.2f}{r['nr9']:>6.1f}")
        print("     ", {k: round(v) for k, v in r["cover"].items()})
    m = menu_summary(rows)
    print(f"\n一日菜单：{m['cost']:.2f} 元")
    for name, g, c in m["items"]:
        print(f"  {name} {g} → {c:.2f}")
    print("  营养：", {k: round(v, 1) for k, v in m["total"].items()})
    print("  达成率：", {k: round(v) for k, v in m["pct"].items()})


if __name__ == "__main__":
    main()
