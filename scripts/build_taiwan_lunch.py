"""生成《台湾学校午餐》文章的两张图（简体、繁体、日语）和 data/taiwan_lunch_figures.json。

用法（在仓库根目录）：python scripts/build_taiwan_lunch.py
钙含量来自台北市明德国小公开的 2025 年 10～12 月菜单（60 个供餐日）；食物的钙来自 data/nutrition_foods.json。
"""
from __future__ import annotations

import json

from make_figures import BRAND, IMG_DIR, INK, LANGS, LINE, ROOT, SOFT, svg_doc, text

PAGE = "/guide/taiwan-school-lunch"
ORANGE, GRAY, RED = "#e8833a", "#9ca3af", "#dc2626"

# 每天午餐的钙（mg），m=有鲜奶，f=有水果，n=两者都没有
DAYS = [(370.7, "m"), (357.4, "m"), (294.2, "m"), (291.0, "m"), (283.0, "m"), (281.2, "m"), (275.9, "n"),
        (269.5, "f"), (269.2, "m"), (268.3, "m"), (257.3, "m"), (251.1, "f"), (246.8, "f"), (240.5, "f"),
        (237.3, "f"), (232.5, "m"), (229.8, "f"), (208.3, "f"), (206.8, "f"), (202.7, "f"), (202.0, "f"),
        (196.8, "f"), (193.2, "n"), (187.9, "f"), (185.5, "f"), (184.1, "f"), (174.7, "f"), (172.6, "n"),
        (167.8, "f"), (161.4, "f"), (158.4, "f"), (158.4, "f"), (157.0, "m"), (156.1, "f"), (155.4, "f"),
        (154.0, "n"), (148.8, "f"), (148.3, "m"), (144.8, "n"), (144.6, "n"), (143.9, "f"), (143.3, "f"),
        (140.1, "n"), (137.5, "n"), (136.8, "n"), (135.8, "f"), (135.3, "f"), (132.9, "m"), (129.1, "n"),
        (125.7, "f"), (124.2, "n"), (121.5, "n"), (119.5, "f"), (116.9, "f"), (111.9, "f"), (111.5, "f"),
        (106.9, "n"), (104.6, "f"), (104.2, "f"), (101.5, "f")]

# (简体, 繁体版用词, 日语, 食物编号, 克数)
FOODS = [("低脂牛奶 1 杯（240 ml）", "低脂鲜乳 1 杯（240 ml）", "低脂肪牛乳 1杯（240 ml）", 31, 240),
         ("黑芝麻粉 1 汤匙（10 g）", None, "黒ごま粉 大さじ1（10 g）", 95, 10),
         ("老豆腐 1 块（100 g）", "传统豆腐 1 块（100 g）", "木綿豆腐（台湾の伝統豆腐） 100 g", 36, 100),
         ("小白菜（100 g）", None, "小白菜（100 g）", 59, 100),
         ("豆腐干 1 块（35 g）", "五香豆干 1 块（35 g）", "豆干（押し豆腐） 1枚（35 g）", 38, 35),
         ("菠菜（100 g）", None, "ほうれん草（100 g）", 56, 100),
         ("无糖豆浆 1 杯（250 ml）", None, "無糖豆乳 1杯（250 ml）", 34, 250),
         ("嫩豆腐半盒（150 g）", None, "絹ごし豆腐 半丁（150 g）", 37, 150)]


def food_calcium() -> dict[int, float]:
    d = json.loads((ROOT / "data" / "nutrition_foods.json").read_text(encoding="utf-8"))
    i = d["keys"].index("calcium")
    return {f["id"]: f["v"][i] for f in d["foods"]}


def fig_calcium(ja: bool, lang: str) -> str:
    s = (lambda zh, jp: jp if ja else zh)
    x0, top, base, k, step = 56, 112, 372, 0.65, 11.3
    title = s("60 顿午餐，每顿有多少钙", "給食60食のカルシウム量")
    b = [text(24, 40, title, lang, 21, weight="bold"),
         text(24, 64, s(f"台北市一所{'国小' if lang == 'hant' else '小学'}，2025 年 10～12 月，从多到少排列（毫克）",
                        "台北市の小学校1校、2025年10〜12月、多い順（mg）"), lang, 12.5, SOFT)]
    for i, (c, zh, jp) in enumerate(((BRAND, "有鲜奶的日子（13 天）", "牛乳あり（13日）"),
                                     (ORANGE, "有水果、没有鲜奶（34 天）", "果物あり・牛乳なし（34日）"),
                                     (GRAY, "两样都没有（13 天）", "どちらもなし（13日）"))):
        x = 24 + i * 232
        b.append(f'<rect x="{x}" y="80" width="12" height="12" rx="2" fill="{c}"/>')
        b.append(text(x + 18, 91, s(zh, jp), lang, 12.5, INK))
    for v in (0, 100, 200, 300):
        y = base - v * k
        b.append(f'<line x1="{x0}" y1="{y}" x2="736" y2="{y}" stroke="{LINE}"/>')
        b.append(text(x0 - 8, y + 4, str(v), lang, 11.5, SOFT, "end"))
    col = {"m": BRAND, "f": ORANGE, "n": GRAY}
    for i, (v, t) in enumerate(DAYS):
        b.append(f'<rect x="{x0 + 4 + i * step:.1f}" y="{base - v * k:.1f}" width="8.6" height="{v * k:.1f}" rx="1.5" fill="{col[t]}"/>')
    for v, zh, jp in ((330, "4～6 年级标准 330", "4〜6年生の基準 330"), (270, "1～3 年级标准 270", "1〜3年生の基準 270")):
        y = base - v * k
        b.append(f'<line x1="{x0}" y1="{y}" x2="736" y2="{y}" stroke="{RED}" stroke-dasharray="5 4"/>')
        b.append(text(736, y - 6, s(zh, jp), lang, 12, RED, "end"))
    b.append(text(24, base + 28, s("每根柱子是一天。达到 270 毫克的有 7 天，其中 6 天有鲜奶。",
                                   "棒1本が1日。270 mg以上は7日で、うち6日は牛乳がある日。"), lang, 11.5, SOFT))
    return svg_doc(760, base + 46, b, lang, title, title)


def fig_foods(ja: bool, lang: str) -> str:
    ca = food_calcium()
    x0, k, top = 236, 1.7, 84
    title = "身近な食品のカルシウム量" if ja else "常见食物一份有多少钙"
    b = [text(24, 40, title, lang, 21, weight="bold"),
         text(24, 64, "可食部、mg。台湾の食品成分データから計算" if ja else "可食部分，毫克，按台湾食品营养成分资料计算", lang, 12.5, SOFT)]
    for i, (zh, tw, jp, fid, g) in enumerate(FOODS):
        y, v = top + i * 29, ca[fid] * g / 100
        name = jp if ja else (tw or zh) if lang == "hant" else zh
        b.append(text(x0 - 10, y + 15, name, lang, 12.5, INK, "end"))
        b.append(f'<rect x="{x0}" y="{y}" width="{v * k:.1f}" height="20" rx="3" fill="{BRAND if v >= 90 else GRAY}"/>')
        b.append(text(round(x0 + v * k + 8, 1), y + 15, f"{v:.0f}", lang, 12.5))
    return svg_doc(760, top + len(FOODS) * 29 + 24, b, lang, title, title)


H1, H2 = 418, 84 + len(FOODS) * 29 + 24
META = {
    "taiwan-lunch-calcium": {
        "w": 760, "h": H1, "page": PAGE,
        "alt": "台北市一所学校 60 顿午餐的钙含量柱状图：最高 370.7 毫克，最低 101.5 毫克，只有 7 天达到 270 毫克",
        "caption": "60 天平均 185 毫克；有鲜奶的 13 天平均 257 毫克，其余 47 天平均 165 毫克。",
        "ja": {"w": 760, "h": H1,
               "alt": "台北市の小学校の給食60食のカルシウム量。最大370.7 mg、最小101.5 mgで、270 mg以上は7日だけ",
               "caption": "60日の平均は185 mg。牛乳がある13日は257 mg、ほかの47日は165 mg。"}},
    "calcium-foods": {
        "w": 760, "h": H2, "page": PAGE,
        "alt": "常见食物一份的钙含量条形图：低脂牛奶一杯 230 毫克，黑芝麻粉一汤匙 145 毫克，传统豆腐 100 克 140 毫克，嫩豆腐半盒约 20 毫克",
        "caption": "同样是豆制品，嫩豆腐和豆浆的钙少得多。",
        "ja": {"w": 760, "h": H2,
               "alt": "食品1食分のカルシウム量。低脂肪牛乳1杯230 mg、黒ごま粉大さじ1で145 mg、木綿豆腐100 gで140 mg、絹ごし豆腐半丁は約20 mg",
               "caption": "同じ大豆製品でも、木綿豆腐や豆干は絹ごし豆腐や豆乳よりカルシウムがずっと多い。"}},
}

if __name__ == "__main__":
    v = [d[0] for d in DAYS]
    print("n", len(v), "mean", round(sum(v) / len(v), 1), ">=270", sum(x >= 270 for x in v), ">=330", sum(x >= 330 for x in v))
    for key, fn in (("taiwan-lunch-calcium", fig_calcium), ("calcium-foods", fig_foods)):
        for lang in LANGS:
            out = IMG_DIR / f"{key}{'' if lang == 'hans' else '.' + lang}.svg"
            out.write_text(fn(lang == "ja", lang), encoding="utf-8", newline="\n")
    (ROOT / "data" / "taiwan_lunch_figures.json").write_text(
        json.dumps(META, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
