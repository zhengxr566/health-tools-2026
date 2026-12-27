"""生成《日本便利店怎么吃》文章的两张图（简体、繁体、日语）和 data/konbini_figures.json。

用法（在仓库根目录）：python scripts/build_konbini.py
数字由本站根据 LAWSON 官网商品页（2026-12-27 查看，单人份商品 309 件）统计，只保留汇总值。
"""
from __future__ import annotations

import json

from make_figures import BRAND, IMG_DIR, INK, LANGS, LINE, ROOT, SOFT, svg_doc, text

PAGE = "/guide/japan-convenience-store-meals"
ORANGE, GRAY = "#e8833a", "#9ca3af"

# (简体, 日语, 件数, 食盐中位数, 最低, 最高)
SALT = [("面条、乌冬、荞麦面", "めん類", 17, 6.54, 2.14, 9.87),
        ("意大利面", "パスタ", 12, 4.08, 2.39, 7.22),
        ("便当、盖饭", "弁当・丼", 26, 3.53, 1.72, 7.48),
        ("汤", "スープ", 9, 3.10, 1.93, 6.01),
        ("焗饭、焗通心粉", "グラタン・ドリア", 7, 2.90, 1.70, 3.40),
        ("三明治", "サンドイッチ", 28, 1.935, 1.36, 3.81),
        ("咸面包", "惣菜パン", 24, 1.70, 0.90, 3.30),
        ("寿司卷、稻荷寿司", "寿司", 11, 1.69, 1.34, 3.45),
        ("沙拉", "サラダ", 24, 1.645, 0.22, 4.09),
        ("炸鸡等热食", "揚げ物・焼き鳥", 36, 1.55, 0.40, 2.80),
        ("饭团", "おにぎり", 30, 1.505, 0.64, 2.97),
        ("甜面包", "菓子パン", 29, 0.70, 0.30, 1.80)]

# (简体, 日语, 每 100 日元的蛋白质 g, 是否单件商品)
PROTEIN = [("纳豆（3 盒装，149 日元）", "納豆（3パック、149円）", 6.8 * 3 / 149 * 100, True),
           ("即食鸡胸肉（289 日元）", "サラダチキン（289円）", 30.3 / 289 * 100, True),
           ("水煮鲭鱼罐头（329 日元）", "さば水煮缶（329円）", 24.5 / 329 * 100, True),
           ("去骨炭烤鸡肉（259 日元）", "炭火焼チキン 骨なし（259円）", 18.6 / 259 * 100, True),
           ("小块炸鸡 5 个（288 日元）", "からあげクン 5個（288円）", 14.4 / 288 * 100, True),
           ("面条类的中位数", "めん類の中央値", 3.9, False),
           ("便当、盖饭的中位数", "弁当・丼の中央値", 3.4, False),
           ("三明治的中位数", "サンドイッチの中央値", 3.0, False),
           ("饭团的中位数", "おにぎりの中央値", 2.3, False),
           ("沙拉的中位数", "サラダの中央値", 2.0, False)]


def fig_salt(ja: bool, lang: str) -> str:
    s = (lambda zh, jp: jp if ja else zh)
    x0, k, top = 190, 52, 92
    title = s("便利店一份食物有多少盐", "コンビニ食品1食分の食塩相当量")
    b = [text(24, 40, title, lang, 21, weight="bold"),
         text(24, 64, s("LAWSON 253 件单人份商品（食盐，克）。圆点是中位数，横线是最低到最高",
                        "ローソンの1食分の商品253点（g）。点は中央値、横線は最小〜最大"), lang, 12.5, SOFT)]
    bottom = top + len(SALT) * 27
    for v in range(0, 11, 2):
        b.append(f'<line x1="{x0 + v * k}" y1="{top - 8}" x2="{x0 + v * k}" y2="{bottom}" stroke="{LINE}"/>')
        b.append(text(x0 + v * k, bottom + 17, str(v), lang, 11.5, SOFT, "middle"))
    for i, (zh, jp, n, m, lo, hi) in enumerate(SALT):
        y = top + 8 + i * 27
        c = ORANGE if m >= 2.5 else BRAND
        b.append(text(x0 - 12, y + 4, s(zh, jp), lang, 12.5, INK, "end"))
        b.append(f'<line x1="{x0 + lo * k:.1f}" y1="{y}" x2="{x0 + hi * k:.1f}" y2="{y}" stroke="{c}" stroke-width="5" '
                 f'stroke-linecap="round" opacity="0.3"/>')
        b.append(f'<circle cx="{x0 + m * k:.1f}" cy="{y}" r="6" fill="{c}"/>')
        b.append(text(round(x0 + hi * k + 10, 1), y + 4, f"{m:.1f}", lang, 12, INK))
    b.append(f'<line x1="{x0 + 2.5 * k}" y1="{top - 8}" x2="{x0 + 2.5 * k}" y2="{bottom}" stroke="#dc2626" stroke-dasharray="5 4"/>')
    b.append(text(24, bottom + 42, s("红色虚线：2.5 克，约为日本成年男性一天目标（不到 7.5 克）的三分之一。右侧数字为中位数。",
                                     "赤の点線：2.5 g。成人男性の1日の目標量（7.5 g未満）の約3分の1。右の数字は中央値。"), lang, 11, SOFT))
    return svg_doc(760, bottom + 74, b, lang, title, title)


def fig_protein(ja: bool, lang: str) -> str:
    s = (lambda zh, jp: jp if ja else zh)
    x0, k, top = 222, 34, 84
    title = s("100 日元能买到多少蛋白质", "100円で買えるたんぱく質の量")
    b = [text(24, 40, title, lang, 21, weight="bold"),
         text(24, 64, s("LAWSON 商品，含税价（蛋白质，克）。灰色是整类商品的中位数",
                        "ローソンの商品、税込価格（たんぱく質、g）。灰色は分類ごとの中央値"), lang, 12.5, SOFT)]
    for i, (zh, jp, v, one) in enumerate(PROTEIN):
        y = top + i * 29
        b.append(text(x0 - 10, y + 15, s(zh, jp), lang, 12.5, INK, "end"))
        b.append(f'<rect x="{x0}" y="{y}" width="{v * k:.1f}" height="20" rx="3" fill="{BRAND if one else GRAY}"/>')
        b.append(text(round(x0 + v * k + 8, 1), y + 15, f"{v:.1f}", lang, 12.5))
    return svg_doc(760, top + len(PROTEIN) * 29 + 40, b, lang, title, title)


H1, H2 = 92 + len(SALT) * 27 + 74, 84 + len(PROTEIN) * 29 + 40
META = {
    "konbini-salt": {
        "w": 760, "h": H1, "page": PAGE,
        "alt": "日本 LAWSON 各类食物的食盐含量图：面条类中位数 6.5 克最高，意大利面 4.1 克，便当 3.5 克，饭团 1.5 克，甜面包 0.7 克",
        "caption": "同一类商品之间差别也很大：面条类最低 2.1 克，最高 9.9 克。",
        "ja": {"w": 760, "h": H1,
               "alt": "ローソンの商品分類別の食塩相当量。中央値はめん類6.5 g、パスタ4.1 g、弁当3.5 g、おにぎり1.5 g、菓子パン0.7 g",
               "caption": "同じ分類でも差が大きく、めん類は最小2.1 g、最大9.9 g。"}},
    "konbini-protein": {
        "w": 760, "h": H2, "page": PAGE,
        "alt": "每 100 日元蛋白质含量条形图：纳豆 13.7 克，即食鸡胸肉 10.5 克，鲭鱼罐头 7.4 克，便当中位数 3.4 克，饭团中位数 2.3 克",
        "caption": "纳豆按 3 盒合计计算；其余单件商品按一份计算。",
        "ja": {"w": 760, "h": H2,
               "alt": "100円あたりのたんぱく質の棒グラフ。納豆13.7 g、サラダチキン10.5 g、さば缶7.4 g、弁当の中央値3.4 g、おにぎりの中央値2.3 g",
               "caption": "納豆は3パックの合計、ほかの単品は1食分で計算。"}},
}

if __name__ == "__main__":
    print("n", sum(r[2] for r in SALT))
    for key, fn in (("konbini-salt", fig_salt), ("konbini-protein", fig_protein)):
        for lang in LANGS:
            out = IMG_DIR / f"{key}{'' if lang == 'hans' else '.' + lang}.svg"
            out.write_text(fn(lang == "ja", lang), encoding="utf-8", newline="\n")
    (ROOT / "data" / "konbini_figures.json").write_text(
        json.dumps(META, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
