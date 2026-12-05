"""最便宜的营养达标食谱：线性规划（“最低成本膳食问题”）的计算和配图（SVG，简/繁/日）。

用法（在仓库根目录）：
    python scripts/build_cheapest_diet.py              # 生成图和 data/cheapest_diet_figures.json
    python scripts/build_cheapest_diet.py --print cn   # 另外打印某个地区（cn / tw / jp）文章里用到的数字

价格、可食部、营养素和参考摄入量都来自 scripts/build_food_value.py 的三套地区数据：
    cn 中国大陆 → 简体版；tw 台湾 → 繁体版；jp 日本 → 日语版

模型：变量 = 每种食材一天买多少克（毛重）；目标 = 总价最低；约束：
    1. 9 种营养素（蛋白质、膳食纤维、钙、铁、钾、镁、锌、维生素 A、维生素 C）都达到参考量
    2. 热量 1,800–2,000 kcal
三个方案逐步加约束：
    A 理论最低：只有 1、2
    B 吃得下：再加每种食物和每类食物的份量上限（例如鸡蛋最多 2 个、单种蔬菜最多 300 g）
    C 按膳食指南：再加当地膳食指南各类食物的建议量（下限和上限）
另外计算：方案 C 去掉某一种营养素的要求能省多少钱（这种营养素“贵不贵”），以及女性铁参考量下的价格。
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import build_food_value as fv  # noqa: E402

IMG = ROOT / "static" / "img"
PAGE = "/guide/cheapest-balanced-diet"
KCAL = (1800, 2000)
DV_KEYS = fv.DV_KEYS

# ---------------------------------------------------------------------------
# 每个地区：食材分类（按 build_food_value 里的名称）、份量上限、膳食指南建议量
# 份量上限（方案 B、C）：按毛重 g；牛奶按 ml 写，计算时 ×1.03 换成 g
# 膳食指南建议量（方案 C）：按可食部 g（牛奶为 ml，豆类为“大豆当量”g）
REGION_RULES = {
    "cn": {
        "kind": {"大米": "grain", "面粉": "grain", "土豆": "potato", "黄豆（干）": "soy", "老豆腐": "soy",
                 "鸡蛋": "egg", "纯牛奶": "milk", "花生米": "nut", "猪后腿肉": "meat", "白条鸡（整鸡）": "meat",
                 "牛肉（去骨）": "meat", "草鱼（活鱼）": "fish"},
        # 大豆当量：《中国居民膳食指南（2022）》25 g 大豆 ≈ 72.5 g 北豆腐
        "soy_eq": {"黄豆（干）": 1.0, "老豆腐": 25 / 72.5},
        "egg_g": 57,
        # 《中国居民膳食指南（2022）》平衡膳食宝塔（成人）
        "guide": {"grain": (200, 300), "potato": (50, 100), "veg": (300, 500), "fruit": (200, 350),
                  "meat": (40, 75), "fish": (40, 75), "egg": (40, 55), "milk": (300, 500),  # 蛋 40–50 g，放宽到 1 个蛋
                  "soy_nut": (25, 35), "oil": (25, 30)},
        "female_iron": 18,  # 中国 DRIs 2023，18–49 岁女性 RNI
    },
    "tw": {
        "kind": {"白米（粳米）": "grain", "面粉": "grain", "马铃薯": "potato", "鸡蛋": "egg", "鲜乳": "milk",
                 "猪后腿肉": "meat", "肉鸡（全鸡）": "meat", "牛腱（冷冻）": "meat",
                 "吴郭鱼（全鱼）": "fish", "鲭鱼（全鱼）": "fish"},
        "soy_eq": {},
        "egg_g": 60,
        # 国健署《每日饮食指南》（2018）约 1,800 kcal：全谷杂粮 3 碗、豆鱼蛋肉 5 份、乳品 1.5–2 杯、
        # 蔬菜 3–5 份、水果 2–4 份、油脂 4–5 茶匙（另有坚果 1 份，台湾版没有坚果价格）
        "guide": {"grain": (150, 300), "potato": (0, 150), "veg": (300, 500), "fruit": (200, 400),
                  "protein_serv": (5, 6), "egg": (50, 60), "milk": (360, 480), "oil": (20, 25)},
        "female_iron": 15,  # 台湾 DRIs 第八版，19–50 岁女性
    },
    "jp": {
        "kind": {"米（コシヒカリ）": "grain", "食パン": "grain", "小麦粉": "grain", "じゃがいも": "potato",
                 "さつまいも": "potato", "豆腐（木綿）": "soy", "納豆": "soy", "鶏卵": "egg", "牛乳": "milk",
                 "鶏肉（もも）": "meat", "豚肉（バラ）": "meat", "牛肉（国産）": "meat",
                 "いわし（丸）": "fish", "あじ（丸）": "fish", "さば（丸）": "fish"},
        # 大豆製品は「豆腐 100 g ≈ 納豆 40 g（主菜 1 つ）」程度として、豆腐換算で数える
        "soy_eq": {"豆腐（木綿）": 1.0, "納豆": 2.5},
        "egg_g": 65,
        # 健康日本21（第三次）：野菜 350 g、果物 200 g；食事バランスガイド：牛乳・乳製品 2 つ（牛乳 200 ml）、
        # 主菜 3–5 つ（卵・魚・肉・大豆製品を 1 つ以上ずつ）
        "guide": {"grain": (150, 300), "potato": (0, 150), "veg": (350, 500), "fruit": (200, 300),
                  "meat": (50, 100), "fish": (50, 100), "egg": (50, 65), "milk": (200, 400),
                  "soy_nut": (100, 200), "oil": (10, 20)},
        "female_iron": 10.5,  # 日本人の食事摂取基準 2025、月経ありの女性
    },
}


def cap_gross(name: str, group: str, kind: str | None) -> float:
    """方案 B 的单种食物上限（毛重 g）。"""
    if group == "oil":
        return 30
    if kind == "egg":
        return 130      # 约 2 个
    if kind == "milk":
        return 500 * 1.03
    if name == "黄豆（干）":
        return 50
    if kind == "nut":
        return 30
    if kind == "soy":
        return 300 if "豆腐" in name else 100
    if kind in ("grain",):
        return 350
    if kind == "potato":
        return 300
    if group == "meat":
        return 150
    return 300          # 单种蔬菜、水果


def min_serving(r: dict) -> float:
    """取整菜单里，一种食材如果用，至少用多少（毛重 g，牛奶 ml）。"""
    if r["group"] == "oil":
        return 10
    if r["kind"] == "milk":
        return 100
    if r["kind"] in ("nut",) or r["name"] == "黄豆（干）":
        return 20
    if r["group"] == "meat":
        return 40
    return 50


# ---------------------------------------------------------------------------
def model(region: str):
    R, rules = fv.REGIONS[region], REGION_RULES[region]
    rows = fv.compute(region)
    for r in rows:
        r["kind"] = rules["kind"].get(r["name"], r["group"])
    cost = np.array([r["price"] / 1000 for r in rows])                                    # 每 g 毛重
    A = {k: np.array([r["per100"][k] * r["edible"] / 100 for r in rows]) for k in fv.NUTS}  # 每 g 毛重
    edible = np.array([r["edible"] for r in rows])
    return R, rules, rows, cost, A, edible


def solve(region: str, plan: str, dv_override: dict | None = None, drop: str | None = None, integer: bool = False):
    R, rules, rows, cost, A, edible = model(region)
    dv = {**R["dv"], **(dv_override or {})}
    A_ub, b_ub = [], []

    def le(vec, lim):
        A_ub.append(np.asarray(vec, float)); b_ub.append(lim)

    def ge(vec, lim):
        A_ub.append(-np.asarray(vec, float)); b_ub.append(-lim)

    for k in DV_KEYS:
        if k != drop:
            ge(A[k], dv[k])
    ge(A["kcal"], KCAL[0])
    le(A["kcal"], KCAL[1])

    milk_g = lambda r: 1 / 1.03 if r["kind"] == "milk" else 1.0   # 可食部 g → ml
    sel = lambda pred: np.array([edible[i] * milk_g(r) if pred(r) else 0.0 for i, r in enumerate(rows)])

    if plan in ("B", "C"):
        le(sel(lambda r: r["group"] == "veg") / edible.clip(1e-9), 700)
        le(sel(lambda r: r["group"] == "fruit") / edible.clip(1e-9), 400)
        le(sel(lambda r: r["kind"] in ("grain", "potato")) / edible.clip(1e-9), 500)
        le(sel(lambda r: r["group"] == "meat") / edible.clip(1e-9), 250)
    if plan == "C":
        g = rules["guide"]
        groups = {
            "grain": lambda r: r["kind"] == "grain", "potato": lambda r: r["kind"] == "potato",
            "veg": lambda r: r["group"] == "veg", "fruit": lambda r: r["group"] == "fruit",
            "meat": lambda r: r["kind"] == "meat", "fish": lambda r: r["kind"] == "fish",
            "egg": lambda r: r["kind"] == "egg", "milk": lambda r: r["kind"] == "milk",
            "oil": lambda r: r["group"] == "oil",
        }
        for key, pred in groups.items():
            if key in g:
                lo, hi = g[key]
                vec = sel(pred)
                if lo:
                    ge(vec, lo)
                le(vec, hi)
        if "soy_nut" in g:
            vec = np.array([edible[i] * (rules["soy_eq"].get(r["name"], 1.0 if r["kind"] == "nut" else 0.0))
                            for i, r in enumerate(rows)])
            ge(vec, g["soy_nut"][0])
            le(vec, g["soy_nut"][1])
        if "protein_serv" in g:
            # 台湾“豆鱼蛋肉类”1 份：蛋 1 个（约 55 g）、肉或鱼 35 g（可食部）
            vec = np.array([edible[i] * (1 / 55 if r["kind"] == "egg" else 1 / 35 if r["kind"] in ("meat", "fish") else 0)
                            for i, r in enumerate(rows)])
            ge(vec, g["protein_serv"][0])
            le(vec, g["protein_serv"][1])
    caps = np.array([cap_gross(r["name"], r["group"], r["kind"]) if plan in ("B", "C") else np.inf for r in rows])
    if integer:
        # 取整菜单：以“份”为变量（一般 10 g、鸡蛋 1 个、牛奶 10 ml），用整数规划直接求最便宜的取整组合，
        # 这样取整以后营养素和膳食指南的约束仍然全部满足
        unit = np.array([rules["egg_g"] if r["kind"] == "egg" else 10 * 1.03 if r["kind"] == "milk" else 10.0
                         for r in rows])
        n = len(rows)
        ymax = np.floor(caps / unit + 1e-9)
        # 用到的食材至少一份（0/1 变量 z）：避免出现“苹果 10 g”这种没法买、没法做的量
        ymin = np.array([1 if r["kind"] == "egg" else min_serving(r) / (10 * 1.03 if r["kind"] == "milk" else 10)
                         for r in rows])
        M = np.hstack([np.array(A_ub) * unit, np.zeros((len(b_ub), n))])
        link_hi = np.hstack([np.eye(n), -np.diag(ymax)])    # y - ymax·z ≤ 0
        link_lo = np.hstack([-np.eye(n), np.diag(ymin)])    # ymin·z - y ≤ 0
        res = milp(np.concatenate([cost * unit, np.zeros(n)]),
                   constraints=[LinearConstraint(M, -np.inf, np.array(b_ub)),
                                LinearConstraint(np.vstack([link_hi, link_lo]), -np.inf, 0)],
                   integrality=np.ones(2 * n), bounds=Bounds(0, np.concatenate([ymax, np.ones(n)])))
        if res.status != 0:
            raise SystemExit(f"{region} {plan} (integer): {res.message}")
        res.x = res.x[:n]
        x = np.round(res.x) * unit
        return {"cost": float(cost @ x), "x": x, "rows": rows, "totals": {k: float(A[k] @ x) for k in fv.NUTS},
                "dv": dv, "units": np.round(res.x)}
    res = linprog(cost, A_ub=np.array(A_ub), b_ub=np.array(b_ub), bounds=[(0, c) for c in caps], method="highs")
    if res.status != 0:
        raise SystemExit(f"{region} {plan}: {res.message}")
    x = res.x
    return {"cost": float(res.fun), "x": x, "rows": rows, "totals": {k: float(A[k] @ x) for k in fv.NUTS},
            "dv": dv}


def rounded_menu(region: str) -> dict:
    """方案 C 的取整菜单（整数规划）：克数为 10 g 的倍数，鸡蛋按个，牛奶按 10 ml。"""
    R = fv.REGIONS[region]
    sol = solve(region, "C", integer=True)
    out = []
    for i, r in enumerate(sol["rows"]):
        gr, u = sol["x"][i], sol["units"][i]
        if u <= 0:
            continue
        label = int(u) if r["kind"] == "egg" else int(round(u * 10))   # 鸡蛋：个；牛奶：ml；其余：g
        out.append((r, gr, label))
    tot = {k: sum(r["per100"][k] * r["edible"] * gr / 100 for r, gr, _ in out) for k in fv.NUTS}
    return {"items": [(r["name"], r["kind"], r["group"], label, r["price"] * gr / 1000) for r, gr, label in out],
            "cost": sum(r["price"] * gr / 1000 for r, gr, _ in out),
            "totals": tot, "pct": {k: tot[k] / R["dv"][k] * 100 for k in DV_KEYS}}


def analyse(region: str) -> dict:
    R = fv.REGIONS[region]
    plans = {p: solve(region, p) for p in "ABC"}
    base = plans["C"]["cost"]
    drop = {k: base - solve(region, "C", drop=k)["cost"] for k in DV_KEYS}
    drop_b = {k: plans["B"]["cost"] - solve(region, "B", drop=k)["cost"] for k in DV_KEYS}
    female = solve(region, "C", dv_override={"iron": REGION_RULES[region]["female_iron"]})["cost"]
    menu_prev = fv.menu_summary(region, fv.compute(region))
    return {"plans": plans, "drop": drop, "drop_b": drop_b, "female": female, "menu": rounded_menu(region),
            "prev_menu": menu_prev["cost"], "unit": R["unit"]}


# ---------------------------------------------------------------------------
# 图
NUT_NAME = {
    "hans": {"protein": "蛋白质", "fiber": "膳食纤维", "calcium": "钙", "iron": "铁", "potassium": "钾",
             "magnesium": "镁", "zinc": "锌", "vit_a": "维生素 A", "vit_c": "维生素 C"},
    "ja": {"protein": "たんぱく質", "fiber": "食物繊維", "calcium": "カルシウム", "iron": "鉄", "potassium": "カリウム",
           "magnesium": "マグネシウム", "zinc": "亜鉛", "vit_a": "ビタミンA", "vit_c": "ビタミンC"},
}
TEXT = {
    "cn": {
        "c_title": "一天吃够营养，最少要花多少钱",
        "c_sub": "9 种营养素都达到参考量、热量 1,800–2,000 kcal；2026 年 10–11 月中国大陆零售价",
        "c_labels": ["A 理论最低（不限量）", "B 每种食物限量", "C 按膳食指南搭配", "取整后的实际菜单", "上一篇的均衡菜单"],
        "c_note": "A、B、C 由线性规划求出；实际菜单用整数规划把份量取到 10 g、鸡蛋按个，营养素仍全部达标。",
        "fmt": lambda v, axis=False: f"{v:.0f}" if axis else f"{v:.1f} 元",
        "s_title": "最便宜的均衡菜单，钱花在哪",
        "s_sub": "取整后的实际菜单（约 {cost} 元）按食物类别分的花费",
        "s_note": "牛奶、蔬菜和水果占了一半以上；只为营养素达标的话，最少约 6.4 元就够。",
        "s_fmt": lambda v, axis=False: f"{v:.1f}" if axis else f"{v:.2f} 元",
    },
    "tw": {
        "c_title": "一天吃够营养，最少要花多少钱",
        "c_sub": "9 种营养素都达到参考量、热量 1,800–2,000 kcal；2026 年 9–12 月台湾零售价（新台币）",
        "c_labels": ["A 理论最低（不限量）", "B 每种食物限量", "C 按每日饮食指南搭配", "取整后的实际菜单", "上一篇的均衡菜单"],
        "c_note": "A、B、C 由线性规划求出；上一篇的菜单没有豆制品，铁和锌未达标，所以反而便宜。",
        "fmt": lambda v, axis=False: f"{v:.0f}" if axis else f"{v:.0f} 元",
        "s_title": "最便宜的均衡菜单，钱花在哪",
        "s_sub": "取整后的实际菜单（约 {cost} 元）按食物类别分的花费",
        "s_note": "蔬菜和鲜乳占了一半以上；台湾版没有豆制品价格，钙、镁、锌只能靠这些较贵的食物补。",
        "s_fmt": lambda v, axis=False: f"{v:.0f}" if axis else f"{v:.0f} 元",
    },
    "jp": {
        "c_title": "1日の栄養をそろえる最低の食費",
        "c_sub": "9つの栄養素がすべて推奨量・目安量に届き、1,800〜2,000 kcal。2026年9〜11月の日本の小売価格",
        "c_labels": ["A 理論上の最安（量の制限なし）", "B 1品ごとに量を制限", "C 食事バランスに沿う", "量を整えた実際の献立", "前回記事のバランス献立"],
        "c_note": "A・B・Cは線形計画法で計算。前回の献立は食物繊維・カルシウムなどが目標に届いていないため比較用です。",
        "fmt": lambda v, axis=False: f"{v:.0f}" if axis else f"{v:.0f}円",
        "s_title": "最安のバランス献立、お金は何に使われているか",
        "s_sub": "量を整えた実際の献立（約{cost}円）を食品の種類別に分けた金額",
        "s_note": "米・パン、魚、果物、牛乳で約3分の2。栄養素だけなら最安約550円です。",
        "s_fmt": lambda v, axis=False: f"{v:.0f}" if axis else f"{v:.0f}円",
    },
}
LANG_REGION = {"hans": "cn", "hant": "tw", "ja": "jp"}
PLAN_COLOR = ["oil", "fruit", "soy", "soy", "veg"]


def nice_max(v: float) -> tuple[float, float]:
    """坐标轴上限和刻度间隔：刻度取 1/2/5 × 10^n，最多 6 格。"""
    raw = v * 1.12
    mag = 10 ** math.floor(math.log10(raw / 6))
    for m in (1, 2, 5, 10, 20):
        step = m * mag
        if math.ceil(raw / step) <= 6:
            return math.ceil(raw / step) * step, step
    return raw, raw


def chart_cost(lang: str, a: dict):
    T = TEXT[LANG_REGION[lang]]
    vals = [a["plans"]["A"]["cost"], a["plans"]["B"]["cost"], a["plans"]["C"]["cost"], a["menu"]["cost"], a["prev_menu"]]
    items = [(lab, v, PLAN_COLOR[i]) for i, (lab, v) in enumerate(zip(T["c_labels"], vals))]
    vmax, step = nice_max(max(vals))
    return fv.hbar(lang, T["c_title"], T["c_sub"], items, vmax, step, T["fmt"], T["c_note"], [], {}, left=260)


# 取整菜单按食物类别汇总：(类别, 简体名, 日语名, 颜色组)
SPEND_CATS = [("grain", "主食、薯类", "主食・いも", "grain"), ("soy", "豆类、坚果", "大豆製品", "soy"),
              ("egg", "鸡蛋", "卵", "soy"), ("milk", "牛奶", "牛乳", "soy"), ("meat", "肉", "肉", "meat"),
              ("fish", "鱼", "魚", "meat"), ("veg", "蔬菜", "野菜", "veg"), ("fruit", "水果", "果物", "fruit"),
              ("oil", "油", "油", "oil")]


def spend_by_cat(menu: dict) -> dict:
    cat = lambda kind, group: ("grain" if kind in ("grain", "potato") else "soy" if kind in ("soy", "nut")
                               else kind if kind in ("egg", "milk", "meat", "fish") else group)
    out = {}
    for name, kind, group, label, c in menu["items"]:
        k = cat(kind, group)
        out[k] = out.get(k, 0.0) + c
    return out


def chart_spend(lang: str, a: dict):
    T = TEXT[LANG_REGION[lang]]
    sp = spend_by_cat(a["menu"])
    items = sorted(((ja if lang == "ja" else hans, sp[k], col) for k, hans, ja, col in SPEND_CATS if sp.get(k)),
                   key=lambda t: -t[1])
    vmax, step = nice_max(max(v for _, v, _ in items))
    sub = T["s_sub"].format(cost=f"{a['menu']['cost']:.0f}")
    return fv.hbar(lang, T["s_title"], sub, items, vmax, step, T["s_fmt"], T["s_note"], [], {}, left=150)


FIGS = {
    "cheapest-diet-cost": (
        chart_cost,
        {"hans": ("最低成本膳食条形图：理论最低、限量、按膳食指南、取整菜单和上一篇均衡菜单的每日花费（人民币）",
                  "一天吃够 9 种营养素的花费：不限量时理论上不到 5 元，但只能吃黄豆和几种菜；按膳食指南搭配约 {C} 元。"),
         "hant": ("最低成本膳食条形图：理论最低、限量、按每日饮食指南、取整菜单和上一篇均衡菜单的每日花费（新台币）",
                  "一天吃够 9 种营养素的花费：按每日饮食指南搭配约 {C} 元，比上一篇的菜单贵，因为这次铁和锌也要达标。"),
         "ja": ("最低コストの食事の棒グラフ：理論上の最安、量を制限、食事バランスに沿う、整えた献立、前回の献立の1日の食費",
                "9つの栄養素をそろえる1日の食費：食事バランスに沿って組むと約{C}円です。")},
    ),
    "cheapest-diet-spend": (
        chart_spend,
        {"hans": ("条形图：最便宜的均衡一日菜单按食物类别分的花费",
                  "这份约 15 元的菜单里，蔬菜、牛奶和水果占了六成；油和豆类几乎不花钱。"),
         "hant": ("条形图：最便宜的均衡一日菜单按食物类别分的花费",
                  "这份约 247 元的菜单里，蔬菜和鲜乳占了一半以上，肉类（牛腱）次之。"),
         "ja": ("棒グラフ：最安のバランス献立1日分を食品の種類別に分けた金額",
                "約930円の献立のうち、米・パン、魚、果物、牛乳で約3分の2。油と卵はわずかです。")},
    ),
}


def main():
    res = {reg: analyse(reg) for reg in fv.REGIONS}
    meta = {}
    for key, (fn, texts) in FIGS.items():
        dims = {}
        for lang in ("hans", "hant", "ja"):
            a = res[LANG_REGION[lang]]
            w, h, svg = fn(lang, a)
            dims[lang] = (w, h)
            (IMG / f"{key}{'' if lang == 'hans' else '.' + lang}.svg").write_text(svg, encoding="utf-8", newline="\n")
        fmt = {lang: {"C": f"{res[LANG_REGION[lang]]['plans']['C']['cost']:.0f}"} for lang in dims}
        meta[key] = {"w": dims["hans"][0], "h": dims["hans"][1], "page": PAGE,
                     "alt": texts["hans"][0], "caption": texts["hans"][1].format(**fmt["hans"]),
                     "hant": {"w": dims["hant"][0], "h": dims["hant"][1], "alt": texts["hant"][0],
                              "caption": texts["hant"][1].format(**fmt["hant"])},
                     "ja": {"w": dims["ja"][0], "h": dims["ja"][1], "alt": texts["ja"][0],
                            "caption": texts["ja"][1].format(**fmt["ja"])}}
    (ROOT / "data" / "cheapest_diet_figures.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1),
                                                             encoding="utf-8", newline="\n")
    print("wrote", len(FIGS) * 3, "charts")
    if "--print" in sys.argv:
        i = sys.argv.index("--print")
        regs = [sys.argv[i + 1]] if len(sys.argv) > i + 1 else list(fv.REGIONS)
        for reg in regs:
            print_region(reg, res[reg])


def print_region(reg: str, a: dict):
    print(f"\n========== [{reg}]")
    for p in "ABC":
        s = a["plans"][p]
        print(f"-- plan {p}: {s['cost']:.2f}")
        for i in np.argsort(-s["x"]):
            if s["x"][i] > 0.5:
                r = s["rows"][i]
                print(f"   {r['name']:<10}{s['x'][i]:7.0f} g {r['price'] * s['x'][i] / 1000:7.2f}")
        t = s["totals"]
        print("   kcal", round(t["kcal"]), {k: round(t[k] / s["dv"][k] * 100) for k in DV_KEYS})
    print("-- drop each nutrient (saving):", {k: round(v, 2) for k, v in a["drop"].items()})
    print(f"-- female iron: {a['female']:.2f}  (+{a['female'] - a['plans']['C']['cost']:.2f})")
    m = a["menu"]
    print(f"-- rounded menu: {m['cost']:.2f}")
    for name, kind, group, label, c in m["items"]:
        print(f"   {name:<10}{kind:<7}{label:>6} {c:7.2f}")
    print("   kcal", round(m["totals"]["kcal"]), {k: round(v) for k, v in m["pct"].items()})
    print("   totals", {k: round(v, 1) for k, v in m["totals"].items()})
    print(f"-- previous article menu: {a['prev_menu']:.2f}")


if __name__ == "__main__":
    main()
