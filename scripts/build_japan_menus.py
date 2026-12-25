"""生成《日本学校午餐和医院餐》文章的两张图（简体、繁体、日语）和 data/japan_menus_figures.json。

用法（在仓库根目录）：python scripts/build_japan_menus.py
数字照原表转录：
  いわき市 三和学校給食共同調理場 令和8年5月分 学校給食予定献立表（小学校）
  岩手県立南光病院 病棟献立表〈常食1800〉8/21〜8/25
"""
from __future__ import annotations

import json

from make_figures import BRAND, IMG_DIR, INK, LANGS, LINE, ROOT, SOFT, svg_doc, text

PAGE = "/guide/japan-school-hospital-meals"
ORANGE, BLUE = "#e8833a", "#4f7fe0"

# (日, 食塩相当量 g)
SCHOOL_SALT = [(1, 2.4), (7, 2.0), (8, 1.9), (11, 2.3), (12, 2.5), (13, 2.2), (14, 2.0), (15, 1.8), (18, 2.6),
               (19, 2.2), (20, 2.2), (21, 2.6), (22, 2.0), (25, 2.1), (26, 2.2), (27, 2.8), (28, 2.0), (29, 2.6)]
# (日期, 米饭早餐, 面包早餐) 全天食盐 g
HOSPITAL_SALT = [("8/21", 6.7, 9.0), ("8/22", 6.5, 8.5), ("8/23", 6.7, 8.4), ("8/24", 6.1, 8.5), ("8/25", 5.4, 7.2)]


def fig_school(ja: bool, lang: str) -> str:
    s = (lambda zh, jp: jp if ja else zh)
    x0, y0, h, top = 56, 270, 170, 3.0
    y = lambda v: y0 - h * v / top
    b = [text(24, 40, s("一顿学校午餐有多少盐", "給食1食の食塩相当量"), lang, 21, weight="bold"),
         text(24, 64, s("福岛县磐城市小学，2026 年 5 月的 18 顿午餐（食盐，克）",
                        "福島県いわき市の小学校、2026年5月の18食（食塩相当量、g）"), lang, 12.5, SOFT)]
    for v in (0, 1, 2, 3):
        b.append(f'<line x1="{x0}" y1="{y(v):.1f}" x2="736" y2="{y(v):.1f}" stroke="{LINE}"/>')
        b.append(text(x0 - 8, round(y(v) + 4, 1), str(v), lang, 11.5, SOFT, "end"))
    step = 680 / len(SCHOOL_SALT)
    for i, (d, v) in enumerate(SCHOOL_SALT):
        x = x0 + i * step + 5
        c = BRAND if v < 2 else ORANGE if v >= 2.4 else "#9ca3af"
        b.append(f'<rect x="{x:.1f}" y="{y(v):.1f}" width="{step - 10:.1f}" height="{y0 - y(v):.1f}" rx="3" fill="{c}"/>')
        b.append(text(round(x + step / 2 - 5, 1), round(y(v) + (15 if v < 2 else -5), 1), f"{v:.1f}", lang, 11,
                      "#ffffff" if v < 2 else INK, "middle"))
        b.append(text(round(x + step / 2 - 5, 1), y0 + 17, s(f"{d}日", f"{d}日"), lang, 11, SOFT, "middle"))
    b.append(f'<line x1="{x0}" y1="{y(2):.1f}" x2="736" y2="{y(2):.1f}" stroke="#dc2626" stroke-dasharray="5 4"/>')
    b.append(text(24, 312, s("红色虚线：8～9 岁的标准（每餐不到 2 克）。绿色：低于 2 克；橙色：2.4 克以上，原表提醒当天晚餐少吃盐。",
                             "赤の点線：8〜9歳の基準（1食2 g未満）。緑：2 g未満。オレンジ：2.4 g以上で、献立表に「夕食は塩分ひかえめに」とある日。"),
                  lang, 11, SOFT))
    title = s("一顿学校午餐有多少盐", "給食1食の食塩相当量")
    return svg_doc(760, 344, b, lang, title, title)


def fig_hospital(ja: bool, lang: str) -> str:
    s = (lambda zh, jp: jp if ja else zh)
    x0, scale = 96, 58
    b = [text(24, 40, s("早餐吃米饭还是面包，全天的盐差多少", "朝食がごはんの日とパンの日、1日の食塩の差"), lang, 21, weight="bold"),
         text(24, 64, s("岩手县立南光病院普通饮食，午餐和晚餐相同（全天食盐，克）",
                        "岩手県立南光病院の常食1800。昼食と夕食は同じ（1日の食塩相当量、g）"), lang, 12.5, SOFT)]
    b.append(f'<rect x="{x0}" y="80" width="14" height="12" rx="2" fill="{BRAND}"/>' + text(x0 + 20, 91, s("米饭早餐", "朝食ごはん"), lang, 12.5))
    b.append(f'<rect x="{x0 + 120}" y="80" width="14" height="12" rx="2" fill="{ORANGE}"/>' + text(x0 + 140, 91, s("面包早餐", "朝食パン"), lang, 12.5))
    for v in range(0, 11, 2):
        b.append(f'<line x1="{x0 + v * scale}" y1="104" x2="{x0 + v * scale}" y2="326" stroke="{LINE}"/>')
        b.append(text(x0 + v * scale, 342, str(v), lang, 11.5, SOFT, "middle"))
    for i, (d, r, p) in enumerate(HOSPITAL_SALT):
        y = 112 + i * 43
        b.append(text(x0 - 10, y + 20, d, lang, 13, INK, "end"))
        for j, (v, c) in enumerate(((r, BRAND), (p, ORANGE))):
            b.append(f'<rect x="{x0}" y="{y + j * 16}" width="{v * scale:.1f}" height="14" rx="3" fill="{c}"/>')
            b.append(text(round(x0 + v * scale + 6, 1), y + j * 16 + 11, f"{v:.1f}", lang, 11.5))
    title = s("早餐吃米饭还是面包，全天的盐差多少", "朝食がごはんの日とパンの日、1日の食塩の差")
    return svg_doc(760, 372, b, lang, title, title)


META = {
    "japan-school-lunch-salt": {
        "w": 760, "h": 344, "page": PAGE,
        "alt": "日本磐城市小学 18 顿午餐的食盐含量柱状图，最低 1.8 克，最高 2.8 克，只有 2 顿低于 2 克",
        "caption": "同一所调理场的 18 顿午餐，食盐 1.8～2.8 克，平均 2.2 克。",
        "ja": {"w": 760, "h": 344,
               "alt": "いわき市の小学校給食18食の食塩相当量の棒グラフ。最少1.8 g、最多2.8 gで、2 g未満は2食",
               "caption": "同じ調理場の給食18食。食塩相当量は1.8〜2.8 g、平均2.2 g。"}},
    "japan-hospital-breakfast-salt": {
        "w": 760, "h": 372, "page": PAGE,
        "alt": "日本南光病院 5 天菜单的全天食盐条形图：米饭早餐 5.4～6.7 克，面包早餐 7.2～9.0 克",
        "caption": "5 天平均：米饭早餐 6.3 克，面包早餐 8.3 克，相差约 2 克。",
        "ja": {"w": 760, "h": 372,
               "alt": "南光病院5日分の1日の食塩相当量の棒グラフ。朝食ごはんは5.4〜6.7 g、朝食パンは7.2〜9.0 g",
               "caption": "5日間の平均は、朝食ごはんが6.3 g、朝食パンが8.3 gで、差は約2 g。"}},
}

if __name__ == "__main__":
    for key, fn in (("japan-school-lunch-salt", fig_school), ("japan-hospital-breakfast-salt", fig_hospital)):
        for lang in LANGS:
            out = IMG_DIR / f"{key}{'' if lang == 'hans' else '.' + lang}.svg"
            out.write_text(fn(lang == "ja", lang), encoding="utf-8", newline="\n")
    (ROOT / "data" / "japan_menus_figures.json").write_text(
        json.dumps(META, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    a = [v for _, v in SCHOOL_SALT]
    print("school avg", round(sum(a) / len(a), 2), "hospital avg",
          [round(sum(r[i] for r in HOSPITAL_SALT) / 5, 2) for i in (1, 2)])
