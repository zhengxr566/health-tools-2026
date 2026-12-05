"""食材营养性价比：价格 × 营养素的计算和配图（SVG，简/繁/日）。

用法（在仓库根目录）：
    python scripts/build_food_value.py              # 生成图和 data/food_value_figures.json
    python scripts/build_food_value.py --print cn   # 另外打印某个地区（cn / tw / jp）文章里用到的数字

每个地区一套独立的数据（价格、营养素、参考摄入量、一日菜单），对应文章的一个语言版本：
    cn  中国大陆（人民币）  → 简体版
    tw  台湾（新台币）      → 繁体版
    jp  日本（日元）        → 日语版

输出：
    static/img/food-protein-cost{,.hant,.ja}.svg       —— 每 10 g 蛋白质的价格
    static/img/food-nutrient-per-yuan{,.hant,.ja}.svg  —— 1 元（10 新台币 / 100 日元）的营养覆盖率
    data/food_value_figures.json —— 尺寸、alt、说明文字和所在页面，app.py 读取后并入 FIGURES / PAGE_FIGURES

营养素：每 100 g 可食部，[kcal, 蛋白质 g, 膳食纤维 g, 钙 mg, 铁 mg, 钾 mg, 镁 mg, 锌 mg, 维生素 A μg RAE, 维生素 C mg]。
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
    "ja": "'Hiragino Sans','Hiragino Kaku Gothic ProN','Noto Sans JP','Yu Gothic','Meiryo',sans-serif",
}
INK, SOFT, GRID = "#1f2937", "#6b7280", "#e5e7eb"
GROUP_COLOR = {"grain": "#e8b23a", "soy": "#198754", "meat": "#d1495b", "veg": "#4f7fe0",
               "fruit": "#e8833a", "oil": "#9ca3af"}

_DB_RAW = json.loads((ROOT / "data" / "nutrition_foods.json").read_text(encoding="utf-8"))
_DB = {f["n"]: dict(zip(_DB_RAW["keys"], f["v"])) for f in _DB_RAW["foods"]}
NUTS = ("kcal", "protein", "fiber", "calcium", "iron", "potassium", "magnesium", "zinc", "vit_a", "vit_c")
DV_KEYS = NUTS[1:]


def db(name: str) -> list[float]:
    d = _DB[name]
    return [d[k] for k in NUTS]


# ---------------------------------------------------------------------------
# 中国大陆（人民币）
# 价格（元，零售，按购买时的毛重）：
#   M = 商务部“36 个大中城市食用农产品零售价格”，2026 年 10 月 19–25 日
#   N = 农业农村部“全国 500 个县集贸市场”监测，2026 年 11 月第 1 周（11 月 5 日）
#   F = 福州市发改委“主副食品集超均价”，2026 年 10 月 29 日
#   C = 许昌市发改委“主要食品价格表”，2026 年 5 月 29 日
#   X = 信阳市浉河区发改委“主要食品价格监测表”，2026 年 4 月 14 日
# 营养素：db:<名称> = 本站 data/nutrition_foods.json；其余为生重数值，取自 USDA FoodData Central SR Legacy
# （猪后腿肉、去骨牛肉按偏瘦部位取整估算）
CN_FOODS = [
    # (名称, 类别, 价格 元/kg 毛重, 可食部比例, 价格来源, 营养素)
    ("大米", "grain", 6.43, 1.00, "M", [360, 7.1, 1.3, 28, 0.8, 115, 25, 1.1, 0, 0]),
    ("面粉", "grain", 6.00, 1.00, "M", [364, 10.3, 2.7, 15, 1.2, 107, 22, 0.7, 0, 0]),
    ("土豆", "grain", 2.15 * 2, 0.90, "F", [77, 2.0, 2.1, 12, 0.8, 425, 23, 0.3, 0, 19.7]),
    ("黄豆（干）", "soy", 4.18 * 2, 1.00, "X", [446, 36.5, 9.3, 277, 15.7, 1797, 280, 4.9, 1, 6]),
    ("老豆腐", "soy", 2.57 * 2, 1.00, "C", db("老豆腐")),
    ("鸡蛋", "soy", 12.13, 0.88, "M", [143, 12.6, 0, 56, 1.8, 138, 12, 1.3, 160, 0]),
    # 纯牛奶 2.71 元/250 ml → 10.84 元/L，按密度 1.03 换算成每公斤
    ("纯牛奶", "soy", 2.71 * 4 / 1.03, 1.00, "F", db("全脂牛奶")),
    ("花生米", "soy", 6.92 * 2, 1.00, "X", [567, 25.8, 8.5, 92, 4.6, 705, 168, 3.3, 0, 0]),
    ("猪后腿肉", "meat", 22.64, 1.00, "M", [190, 19.0, 0, 6, 0.9, 330, 21, 2.0, 2, 0]),
    ("白条鸡（整鸡）", "meat", 25.34, 0.70, "M", [215, 18.6, 0, 11, 0.9, 189, 20, 1.3, 41, 0]),
    ("草鱼（活鱼）", "meat", 23.14, 0.55, "M", [127, 17.8, 0, 41, 1.2, 333, 29, 1.5, 9, 1.6]),
    ("牛肉（去骨）", "meat", 78.36, 1.00, "N", [125, 21.5, 0, 5, 2.3, 340, 22, 4.5, 0, 0]),
    ("大白菜", "veg", 2.97, 0.90, "M", db("大白菜")),
    ("圆白菜", "veg", 2.09 * 2, 0.86, "F", db("卷心菜")),
    ("胡萝卜", "veg", 2.28 * 2, 0.96, "F", db("胡萝卜")),
    ("洋葱", "veg", 4.82, 0.90, "M", db("洋葱")),
    ("茄子", "veg", 6.30, 0.93, "M", db("茄子")),
    ("黄瓜", "veg", 3.18 * 2, 0.92, "F", db("黄瓜")),
    ("空心菜", "veg", 3.67 * 2, 0.76, "F", db("空心菜")),
    ("西红柿", "veg", 4.19 * 2, 0.97, "F", db("番茄")),
    ("菠菜", "veg", 8.64, 0.90, "M", db("菠菜")),
    ("西兰花", "veg", 8.37, 0.83, "M", db("西兰花")),
    ("香蕉", "fruit", 4.30 * 2, 0.60, "F", db("香蕉")),
    ("脐橙", "fruit", 4.77 * 2, 0.74, "F", db("橙子")),
    ("苹果", "fruit", 7.96 * 2, 0.80, "F", db("苹果")),
    # 大豆油 58.75 元/5 L，密度约 0.92
    ("大豆油", "oil", 58.75 / 5 / 0.92, 1.00, "F", db("食用油（大豆油）")),
]
# 中国营养学会《中国居民膳食营养素参考摄入量（2023 版）》18–49 岁男女取中间值
CN_DV = {"protein": 60, "fiber": 25, "calcium": 800, "iron": 15, "potassium": 2000,
         "magnesium": 330, "zinc": 10, "vit_a": 715, "vit_c": 100}
# 一日菜单（毛重 g，牛奶为 ml）：按《中国居民膳食指南（2022）》平衡膳食宝塔的量
CN_MENU = [("大米", 150), ("面粉", 50), ("土豆", 100), ("老豆腐", 100), ("鸡蛋", 57), ("纯牛奶", 300),
           ("花生米", 10), ("猪后腿肉", 50), ("草鱼（活鱼）", 100), ("大白菜", 150), ("胡萝卜", 100),
           ("菠菜", 100), ("圆白菜", 150), ("脐橙", 250), ("大豆油", 25)]

# ---------------------------------------------------------------------------
# 日本（日元）
# 价格（円，含税零售，按购买时的毛重）：
#   K = 総務省「小売物価統計調査」熊本市 2026 年 9 月（熊本県公表「熊本市における主要品の小売価格」）
#   B = 農林水産省「食品価格動向調査（果樹）」全国平均 2026 年 11 月 9–11 日
# 营养素：主要按文部科学省「日本食品標準成分表（八訂）増補 2023 年」取整（日本品种与中国差异较大，
#   如さつまいも为黄肉、β-胡萝卜素很少）；じゃがいも、牛乳以外的乳类按本站数据。
# 鶏卵：L サイズ 10 個约 650 g；納豆：45–50 g × 3 パック按 150 g。
JP_FOODS = [
    ("米（コシヒカリ）", "grain", 3705 / 5, 1.00, "K", [342, 6.1, 0.5, 5, 0.8, 89, 23, 1.4, 0, 0]),
    ("食パン", "grain", 586, 1.00, "K", [248, 8.9, 4.2, 22, 0.5, 86, 18, 0.5, 0, 0]),
    ("小麦粉", "grain", 431, 1.00, "K", [349, 8.3, 2.5, 20, 0.5, 110, 12, 0.3, 0, 0]),
    ("じゃがいも", "grain", 529, 0.90, "K", [77, 2.0, 2.1, 12, 0.8, 425, 23, 0.3, 0, 19.7]),
    ("さつまいも", "grain", 671, 0.91, "K", [126, 1.2, 2.2, 36, 0.6, 480, 24, 0.2, 2, 29]),
    ("豆腐（木綿）", "soy", 231, 1.00, "K", [73, 7.0, 1.1, 93, 1.5, 110, 57, 0.6, 0, 0]),
    ("納豆", "soy", 121 / 0.15, 1.00, "K", [190, 16.5, 6.7, 90, 3.3, 660, 100, 1.9, 0, 0]),
    ("鶏卵", "soy", 322 / 0.65, 0.86, "K", [142, 12.2, 0, 46, 1.5, 130, 10, 1.1, 210, 0]),
    ("牛乳", "soy", 290 / 1.03, 1.00, "K", [61, 3.3, 0, 110, 0.02, 150, 10, 0.4, 38, 1]),
    ("鶏肉（もも）", "meat", 1520, 1.00, "K", [190, 16.6, 0, 5, 0.6, 290, 21, 1.6, 40, 3]),
    ("豚肉（バラ）", "meat", 3210, 1.00, "K", [366, 14.4, 0, 3, 0.6, 240, 15, 1.8, 11, 1]),
    ("牛肉（国産）", "meat", 7400, 1.00, "K", [380, 14.1, 0, 4, 1.0, 230, 14, 3.7, 12, 1]),
    ("いわし（丸）", "meat", 1310, 0.40, "K", [156, 19.2, 0, 74, 2.1, 270, 30, 1.6, 8, 0]),
    ("あじ（丸）", "meat", 1740, 0.45, "K", [112, 19.7, 0, 66, 0.6, 360, 34, 1.1, 7, 0]),
    ("さば（丸）", "meat", 2100, 0.50, "K", [211, 20.6, 0, 6, 1.2, 330, 30, 1.1, 37, 1]),
    ("キャベツ", "veg", 213, 0.85, "K", [21, 1.3, 1.8, 42, 0.3, 200, 14, 0.2, 4, 41]),
    ("だいこん", "veg", 274, 0.90, "K", [15, 0.5, 1.4, 24, 0.2, 230, 10, 0.2, 0, 12]),
    ("はくさい", "veg", 325, 0.94, "K", [13, 0.8, 1.3, 43, 0.3, 220, 10, 0.2, 8, 19]),
    ("たまねぎ", "veg", 350, 0.94, "K", [33, 1.0, 1.5, 17, 0.3, 150, 9, 0.2, 0, 7]),
    ("にんじん", "veg", 450, 0.97, "K", [35, 0.7, 2.8, 28, 0.2, 300, 10, 0.2, 720, 6]),
    ("きゅうり", "veg", 841, 0.98, "K", [13, 1.0, 1.1, 26, 0.3, 200, 15, 0.2, 28, 14]),
    ("トマト", "veg", 914, 0.97, "K", [20, 0.7, 1.0, 7, 0.2, 210, 9, 0.1, 45, 15]),
    ("ねぎ", "veg", 922, 0.60, "K", [35, 1.4, 2.5, 36, 0.3, 200, 13, 0.3, 7, 14]),
    ("バナナ", "fruit", 405, 0.60, "B", [93, 1.1, 1.1, 6, 0.3, 360, 32, 0.2, 5, 16]),
    ("みかん", "fruit", 782, 0.80, "K", [49, 0.7, 1.0, 21, 0.2, 150, 11, 0.1, 84, 32]),
    ("りんご", "fruit", 810, 0.85, "K", [53, 0.1, 1.4, 3, 0.1, 120, 3, 0, 1, 4]),
    ("食用油", "oil", 419, 1.00, "K", [886, 0, 0, 0, 0, 0, 0, 0, 0, 0]),
]
# 厚生労働省「日本人の食事摂取基準（2025 年版）」18–49 歳男女の推奨量・目安量のおおよその中間値
JP_DV = {"protein": 58, "fiber": 20, "calcium": 725, "iron": 9, "potassium": 2250,
         "magnesium": 320, "zinc": 9.5, "vit_a": 750, "vit_c": 100}
JP_MENU = [("米（コシヒカリ）", 180), ("食パン", 60), ("じゃがいも", 100), ("豆腐（木綿）", 100), ("納豆", 50),
           ("鶏卵", 65), ("牛乳", 200), ("鶏肉（もも）", 70), ("いわし（丸）", 100), ("キャベツ", 100),
           ("にんじん", 50), ("たまねぎ", 50), ("はくさい", 100), ("だいこん", 100), ("みかん", 100),
           ("バナナ", 100), ("食用油", 15)]

# ---------------------------------------------------------------------------
# 台湾（新台币）
# 价格（元，零售，按购买时的毛重；1 台斤 = 600 g，元/台斤 × 5/3 = 元/kg）：
#   T = 台中市政府经济发展局“公有零售市场每日蔬果价格表”，13 个公有零售市场，
#       2026 年 11 月 20 日–12 月 3 日所有市场、所有日期的中位数（0 视为未查到；少数市场有明显的单位录入错误，所以不用平均数）
#   P = 台北市市场处“台北市公有零售市场行情”2026 年 9 月份（月均价；台中没有的品种）
#   E = 行政院“15 项民生必需品卖场价格参考资讯”，双北 4 家卖场，2026 年 11 月（沙拉油 11 月未陈列，用 10 月）
#   R = 农业部农粮署“全国单日平均粮价”，粳种白米零售价，2026 年 12 月 2 日
# 豆腐、干黄豆、花生、苹果：以上官方调查都没有零售价，所以台湾版不列。
# 营养素：同大陆版；没有的按 USDA FoodData Central SR Legacy（生重）取整。
TJ = 5 / 3  # 元/台斤 → 元/kg
TW_FOODS = [
    ("白米（粳米）", "grain", 47.88, 1.00, "R", [360, 7.1, 1.3, 28, 0.8, 115, 25, 1.1, 0, 0]),
    ("面粉", "grain", 55, 1.00, "E", [364, 10.3, 2.7, 15, 1.2, 107, 22, 0.7, 0, 0]),
    ("马铃薯", "grain", 53 * TJ, 0.90, "P", [77, 2.0, 2.1, 12, 0.8, 425, 23, 0.3, 0, 19.7]),
    ("鸡蛋", "soy", 47 * TJ, 0.88, "T", [143, 12.6, 0, 56, 1.8, 138, 12, 1.3, 160, 0]),
    # 鲜乳：卖场 5 款 1.8–1.9 L 装 11 月参考价的中位数 172 元/1,857 ml，按密度 1.03 换算成每公斤
    ("鲜乳", "soy", 172 / 1.857 / 1.03, 1.00, "E", db("全脂牛奶")),
    ("猪后腿肉", "meat", 140 * TJ, 1.00, "T", [190, 19.0, 0, 6, 0.9, 330, 21, 2.0, 2, 0]),
    ("肉鸡（全鸡）", "meat", 100 * TJ, 0.70, "T", [215, 18.6, 0, 11, 0.9, 189, 20, 1.3, 41, 0]),
    ("吴郭鱼（全鱼）", "meat", 72 * TJ, 0.50, "T", [96, 20.1, 0, 10, 0.6, 302, 27, 0.3, 0, 0]),
    ("鲭鱼（全鱼）", "meat", 124 * TJ, 0.60, "P", [205, 18.6, 0, 12, 1.6, 314, 76, 0.6, 50, 0.4]),
    ("牛腱（冷冻）", "meat", 245 * TJ, 1.00, "T", [125, 21.5, 0, 5, 2.3, 340, 22, 4.5, 0, 0]),
    ("结球白菜", "veg", 40 * TJ, 0.90, "T", db("大白菜")),
    ("高丽菜", "veg", 40 * TJ, 0.86, "T", db("卷心菜")),
    ("胡萝卜", "veg", 33 * TJ, 0.96, "T", db("胡萝卜")),
    ("洋葱", "veg", 30 * TJ, 0.90, "T", db("洋葱")),
    ("空心菜", "veg", 42 * TJ, 0.76, "T", db("空心菜")),
    ("小黄瓜", "veg", 50 * TJ, 0.92, "T", db("黄瓜")),
    ("花椰菜", "veg", 42 * TJ, 0.70, "T", [25, 1.9, 2.0, 22, 0.4, 299, 15, 0.3, 0, 48]),
    ("茄子", "veg", 90 * TJ, 0.93, "P", db("茄子")),
    ("番茄", "veg", 108 * TJ, 0.97, "P", db("番茄")),
    ("菠菜", "veg", 146 * TJ, 0.90, "P", db("菠菜")),
    ("香蕉", "fruit", 34 * TJ, 0.60, "T", db("香蕉")),
    ("柳橙", "fruit", 34 * TJ, 0.74, "T", db("橙子")),
    # 台糖大豆沙拉油 169 元/3 L（10 月），密度约 0.92
    ("大豆沙拉油", "oil", 169 / 3 / 0.92, 1.00, "E", db("食用油（大豆油）")),
]
# 卫生福利部国民健康署《国人膳食营养素参考摄取量》第八版，19–50 岁男女的中间值；
# 膳食纤维按每 1,000 kcal 14 g、一天约 1,800 kcal 取 25 g
TW_DV = {"protein": 65, "fiber": 25, "calcium": 1000, "iron": 12.5, "potassium": 2650,
         "magnesium": 350, "zinc": 13.5, "vit_a": 550, "vit_c": 100}
# 一日菜单（毛重 g，鲜乳为 ml）：按国健署《每日饮食指南》（2018）成人约 1,800 kcal 的份数
TW_MENU = [("白米（粳米）", 150), ("面粉", 50), ("马铃薯", 100), ("鸡蛋", 60), ("鲜乳", 480),
           ("猪后腿肉", 70), ("鲭鱼（全鱼）", 100), ("结球白菜", 150), ("高丽菜", 150), ("胡萝卜", 100),
           ("空心菜", 100), ("柳橙", 200), ("香蕉", 100), ("大豆沙拉油", 20)]

REGIONS = {
    "cn": {"foods": CN_FOODS, "dv": CN_DV, "menu": CN_MENU, "unit": 1, "milk": "纯牛奶"},
    # 台湾按 10 元新台币计算“1 单位钱”的营养覆盖率（约 2.2 元人民币，与 1 元人民币、100 日元同一量级）
    "tw": {"foods": TW_FOODS, "dv": TW_DV, "menu": TW_MENU, "unit": 10, "milk": "鲜乳"},
    # 日本按 100 円计算“1 单位钱”的营养覆盖率，价格量级与 1 元人民币接近
    "jp": {"foods": JP_FOODS, "dv": JP_DV, "menu": JP_MENU, "unit": 100, "milk": "牛乳"},
}


def compute(region: str = "cn") -> list[dict]:
    R = REGIONS[region]
    dv, unit = R["dv"], R["unit"]
    rows = []
    for name, group, price, edible, src, v in R["foods"]:
        n = dict(zip(NUTS, v))
        price_edible = price / edible                 # 每 kg 可食部的价格
        grams = 1000 / price_edible * unit            # 1 单位钱（1 元 / 10 新台币 / 100 円）买到的可食部克数
        per = {k: n[k] * grams / 100 for k in NUTS}
        cover = {k: min(per[k] / dv[k], 1.0) for k in DV_KEYS}
        rows.append({
            "name": name, "group": group, "price": price, "edible": edible, "src": src,
            "price_edible": price_edible, "grams_per_unit": grams, "per100": n, "per_unit": per,
            # 每 10 g 蛋白质、每 1,000 kcal 的价格（元 / 円）
            "cost_10g_protein": 10 / per["protein"] * unit if n["protein"] > 0 else None,
            "cost_1000kcal": 1000 / per["kcal"] * unit if n["kcal"] > 0 else None,
            "nr9": sum(cover.values()) / len(cover) * 100,
            "cover": {k: c * 100 for k, c in cover.items()},
        })
    return rows


def menu_summary(region: str, rows: list[dict]) -> dict:
    R = REGIONS[region]
    by = {r["name"]: r for r in rows}
    cost, tot, items = 0.0, {k: 0.0 for k in NUTS}, []
    for name, g in R["menu"]:
        r = by[name]
        grams = g * (1.03 if name == R["milk"] else 1)    # 牛奶 ml → g
        c = r["price"] * grams / 1000
        cost += c
        items.append((name, g, c))
        for k in NUTS:
            tot[k] += r["per100"][k] * grams * r["edible"] / 100
    return {"cost": cost, "items": items, "total": tot, "pct": {k: tot[k] / R["dv"][k] * 100 for k in DV_KEYS}}


# ---------------------------------------------------------------------------
# 图
TEXT = {
    "cn": {
        "groups": {"grain": "主食", "soy": "豆奶蛋", "meat": "肉鱼", "veg": "蔬菜", "fruit": "水果", "oil": "油脂"},
        "p_title": "每 10 g 蛋白质要花多少钱",
        "p_sub": "按可食部计算：价格 ÷ 可食部比例 ÷ 每 100 g 蛋白质 × 10；价格为 2026 年 10–11 月中国大陆零售参考价",
        "p_note": "米面的蛋白质缺少赖氨酸，利用率低于豆类、蛋奶和肉鱼，最好和它们搭配着吃。",
        "p_fmt": lambda v, axis=False: f"{v:.1f}" if axis else f"{v:.2f} 元",
        "p_max": 4.0, "p_step": 0.5,
        "n_title": "1 元钱能买到多少营养",
        "n_sub": "1 元钱的食物能满足一天所需 9 种营养素的平均百分比（每种最多计 100%）",
        "n_note": "9 种营养素：蛋白质、膳食纤维、钙、铁、钾、镁、锌、维生素 A、维生素 C；参考量按中国 DRIs 2023 成人中间值。",
        "n_max": 60, "n_step": 10,
    },
    "tw": {
        "groups": {"grain": "主食", "soy": "蛋、奶", "meat": "肉、鱼", "veg": "蔬菜", "fruit": "水果", "oil": "油脂"},
        "p_title": "每 10 g 蛋白质要花多少钱",
        "p_sub": "按可食部计算：价格 ÷ 可食部比例 ÷ 每 100 g 蛋白质 × 10；价格为 2026 年 9–12 月台湾公有市场、卖场零售价",
        "p_note": "米面的蛋白质缺少赖氨酸，利用率低于豆类、蛋奶和肉鱼，最好和它们搭配着吃。",
        "p_fmt": lambda v, axis=False: f"{v:.0f}" if axis else f"{v:.1f} 元",
        "p_max": 20, "p_step": 5,
        "n_title": "10 元能买到多少营养",
        "n_sub": "10 元新台币的食物能满足一天所需 9 种营养素的平均百分比（每种最多计 100%）",
        "n_note": "9 种营养素：蛋白质、膳食纤维、钙、铁、钾、镁、锌、维生素 A、维生素 C；参考量按台湾 DRIs 第八版成人中间值。",
        "n_max": 20, "n_step": 5,
    },
    "jp": {
        "groups": {"grain": "主食", "soy": "大豆・卵・乳", "meat": "肉・魚", "veg": "野菜", "fruit": "果物", "oil": "油脂"},
        "p_title": "たんぱく質10 gあたりの値段",
        "p_sub": "可食部で計算：価格÷可食部の割合÷100 gあたりのたんぱく質×10。価格は2026年9〜11月の日本の小売価格",
        "p_note": "米や小麦のたんぱく質はリシンが少なく、大豆・卵・乳・肉・魚と組み合わせると利用効率が上がります。",
        "p_fmt": lambda v, axis=False: f"{v:.0f}" if axis else f"{v:.0f}円",
        "p_max": 550, "p_step": 100,
        "n_title": "100円で買える栄養",
        "n_sub": "100円分の食品で、1日に必要な9つの栄養素を平均何％満たせるか（1つの栄養素は最大100％）",
        "n_note": "9栄養素：たんぱく質・食物繊維・カルシウム・鉄・カリウム・マグネシウム・亜鉛・ビタミンA・C（食事摂取基準2025年版、成人）",
        "n_max": 40, "n_step": 10,
    },
}
LANG_REGION = {"hans": "cn", "hant": "tw", "ja": "jp"}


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


def hbar(lang, title, sub, items, vmax, step, fmt, note, legend_groups, group_names, left=150):
    """items: [(label, value, group)]，从上到下画横条。"""
    L = (lambda s: to_hant_text(s)) if lang == "hant" else (lambda s: s)
    W, rowh, top, l, r = 760, 26, 112, left, 70
    H = top + rowh * len(items) + 74
    X = lambda v: l + v / vmax * (W - l - r)
    body = [tx(24, 40, L(title), 21, weight="bold"), tx(24, 64, L(sub), 12.5, SOFT)]
    lx = 24
    for g in legend_groups:
        name = L(group_names[g])
        body.append(f'<rect x="{lx}" y="80" width="12" height="12" rx="2" fill="{GROUP_COLOR[g]}"/>')
        body.append(tx(lx + 17, 91, name, 12, SOFT))
        lx += 30 + 13 * len(name)
    v = 0
    while v <= vmax + 1e-9:
        body.append(f'<line x1="{X(v):.1f}" y1="{top - 6}" x2="{X(v):.1f}" y2="{top + rowh * len(items)}" stroke="{GRID}"/>')
        body.append(tx(X(v), top + rowh * len(items) + 18, fmt(v, axis=True), 11.5, SOFT, "middle"))
        v += step
    for i, (label, val, g) in enumerate(items):
        y = top + i * rowh
        body.append(tx(l - 10, y + 17, L(label), 13, INK, "end"))
        w = max(X(min(val, vmax)) - l, 1.5)
        body.append(f'<rect x="{l}" y="{y + 5}" width="{w:.1f}" height="{rowh - 10}" rx="3" fill="{GROUP_COLOR[g]}"/>')
        body.append(tx(l + w + 6, y + 17, fmt(val), 12, INK))
    body.append(tx(24, H - 32, L(note), 11, SOFT))
    return W, H, doc(W, H, lang, L(title), body)


def chart_protein(lang, rows):
    T = TEXT[LANG_REGION[lang]]
    items = sorted((r for r in rows if r["per100"]["protein"] >= 5), key=lambda r: r["cost_10g_protein"])
    groups = [g for g in ("soy", "grain", "meat") if any(r["group"] == g for r in items)]
    return hbar(lang, T["p_title"], T["p_sub"], [(r["name"], r["cost_10g_protein"], r["group"]) for r in items],
                T["p_max"], T["p_step"], T["p_fmt"], T["p_note"], groups, T["groups"])


def chart_nr9(lang, rows):
    T = TEXT[LANG_REGION[lang]]
    items = sorted((r for r in rows if r["group"] != "oil"), key=lambda r: -r["nr9"])
    return hbar(lang, T["n_title"], T["n_sub"], [(r["name"], r["nr9"], r["group"]) for r in items],
                T["n_max"], T["n_step"], lambda v, axis=False: f"{v:.0f}%", T["n_note"],
                ["soy", "veg", "grain", "fruit", "meat"], T["groups"])


FIGS = {
    "food-protein-cost": (
        chart_protein,
        "蛋白质性价比条形图：大米、面粉、黄豆、豆腐、鸡蛋、花生、猪肉、鸡肉、草鱼、牛肉每 10 g 蛋白质的价格",
        "每 10 g 蛋白质的价格（按可食部计算，2026 年 10–11 月中国大陆零售参考价）。黄豆和豆腐最便宜，牛肉最贵。",
        "たんぱく質のコスパの棒グラフ：米・食パン・小麦粉・豆腐・納豆・卵・鶏肉・豚肉・牛肉・いわし・あじ・さばのたんぱく質10 gあたりの値段",
        "たんぱく質10 gあたりの値段（可食部で計算、2026年9〜11月の日本の小売価格）。豆腐・卵・納豆・小麦粉が安く、国産牛肉は豆腐の約16倍です。",
        "蛋白质性价比条形图：白米、面粉、鸡蛋、猪后腿肉、全鸡、吴郭鱼、鲭鱼、牛腱每 10 g 蛋白质的价格（新台币）",
        "每 10 g 蛋白质的价格（按可食部计算，2026 年 9–12 月台湾零售价）。面粉、白米、鸡蛋最便宜，鲭鱼和牛腱约是鸡蛋的 2.6–2.7 倍。",
    ),
    "food-nutrient-per-yuan": (
        chart_nr9,
        "营养性价比条形图：25 种食材每 1 元能满足一天 9 种营养素需要的平均百分比",
        "1 元钱能买到的营养：黄豆遥遥领先，其次是胡萝卜、花生和便宜的深色、十字花科蔬菜；肉类和苹果的营养性价比最低。",
        "栄養のコスパの棒グラフ：26食品について、100円分で1日に必要な9つの栄養素を平均何％満たせるか",
        "100円で買える栄養：豆腐・キャベツ・にんじん・だいこん・はくさいなどの安い野菜と大豆製品が上位で、牛肉・豚バラ・果物は低めです。",
        "营养性价比条形图：22 种食材每 10 元新台币能满足一天 9 种营养素需要的平均百分比",
        "10 元能买到的营养：胡萝卜、空心菜、鸡蛋、面粉和白米排在前面，高丽菜、柳橙、花椰菜也很划算；肉鱼、茄子和番茄较低。",
    ),
}


# 计算器（/food-value）里价格输入框的单位：(显示的单位, 每单位多少 kg 毛重)。没写的按地区默认单位。
TOOL_UNIT_DEFAULT = {"cn": ("斤", 0.5), "tw": ("台斤", 0.6), "jp": ("100 g", 0.1)}
TOOL_UNITS = {
    "cn": {"纯牛奶": ("L", 1.03), "大豆油": ("L", 0.92)},
    "tw": {"白米（粳米）": ("公斤", 1.0), "面粉": ("公斤", 1.0), "鲜乳": ("公升", 1.03), "大豆沙拉油": ("公升", 0.92)},
    "jp": {"米（コシヒカリ）": ("5 kg", 5.0), "食パン": ("1斤（約340 g）", 0.34), "小麦粉": ("1 kg", 1.0),
           "豆腐（木綿）": ("1丁（約350 g）", 0.35), "納豆": ("3パック（150 g）", 0.15),
           "鶏卵": ("10個（約650 g）", 0.65), "牛乳": ("1 L", 1.03), "食用油": ("1,000 g", 1.0)},
}


def tool_data() -> dict:
    """/food-value 计算器用的数据：每种食材的默认价格（按输入单位）、可食部比例和每 100 g 营养素。"""
    out = {}
    for reg, R in REGIONS.items():
        foods = []
        for name, group, price, edible, src, v in R["foods"]:
            ulabel, ukg = TOOL_UNITS[reg].get(name, TOOL_UNIT_DEFAULT[reg])
            p = price * ukg
            foods.append({"n": name, "g": group, "p": round(p, 2 if p < 100 else 0), "u": ulabel, "k": ukg,
                          "e": edible, "v": [round(x, 2) for x in v]})
        out[reg] = {"unit": R["unit"], "dv": R["dv"], "keys": list(NUTS), "foods": foods}
    return out


def main():
    rows = {reg: compute(reg) for reg in REGIONS}
    (ROOT / "data" / "food_value_tool.json").write_text(json.dumps(tool_data(), ensure_ascii=False, separators=(",", ":")),
                                                        encoding="utf-8", newline="\n")
    meta = {}
    for key, (fn, alt, cap, alt_ja, cap_ja, alt_tw, cap_tw) in FIGS.items():
        dims = {}
        for lang in ("hans", "hant", "ja"):
            w, h, svg = fn(lang, rows[LANG_REGION[lang]])
            dims[lang] = (w, h)
            (IMG / f"{key}{'' if lang == 'hans' else '.' + lang}.svg").write_text(svg, encoding="utf-8", newline="\n")
        meta[key] = {"w": dims["hans"][0], "h": dims["hans"][1], "page": PAGE, "alt": alt, "caption": cap,
                     "hant": {"w": dims["hant"][0], "h": dims["hant"][1], "alt": alt_tw, "caption": cap_tw},
                     "ja": {"w": dims["ja"][0], "h": dims["ja"][1], "alt": alt_ja, "caption": cap_ja}}
    (ROOT / "data" / "food_value_figures.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1),
                                                          encoding="utf-8", newline="\n")
    print("wrote", len(FIGS) * 3, "charts")
    if "--print" in sys.argv:
        reg = sys.argv[sys.argv.index("--print") + 1] if len(sys.argv) > sys.argv.index("--print") + 1 else "cn"
        print_tables(reg, rows[reg])


def print_tables(reg, rows):
    unit = REGIONS[reg]["unit"]
    print(f"\n[{reg}] 1 单位钱 = {unit}")
    print(f"{'食物':<12}{'价/kg':>8}{'可食':>6}{'可食价/kg':>10}{'g/单位':>8}{'蛋白/单位':>9}{'价/10g蛋白':>10}{'价/1000kcal':>11}{'NR9':>6}")
    for r in sorted(rows, key=lambda r: -r["nr9"]):
        p10 = f"{r['cost_10g_protein']:.2f}" if r["cost_10g_protein"] else "-"
        print(f"{r['name']:<12}{r['price']:>8.2f}{r['edible']:>6.0%}{r['price_edible']:>10.2f}{r['grams_per_unit']:>8.0f}"
              f"{r['per_unit']['protein']:>9.1f}{p10:>10}{r['cost_1000kcal']:>11.2f}{r['nr9']:>6.1f}")
        print("     ", {k: round(v) for k, v in r["cover"].items()})
    m = menu_summary(reg, rows)
    print(f"\n一日菜单：{m['cost']:.2f}")
    for name, g, c in m["items"]:
        print(f"  {name} {g} → {c:.2f}")
    print("  营养：", {k: round(v, 1) for k, v in m["total"].items()})
    print("  达成率：", {k: round(v) for k, v in m["pct"].items()})


if __name__ == "__main__":
    main()
