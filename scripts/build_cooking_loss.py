"""生成《蔬菜煮过之后营养还剩多少》文章的两张图（简体、繁体、日语）和 data/cooking_loss_figures.json。

用法（在仓库根目录）：python scripts/build_cooking_loss.py
保留率 = 烹调后每 100 g 含量 × 重量变化率 ÷ 生的每 100 g 含量，由本站根据日本文部科学省
《日本食品标准成分表（八订）增补 2023 年》计算；超过 100% 的按 100% 处理。
"""
from __future__ import annotations

import json

from make_figures import BRAND, IMG_DIR, INK, LANGS, LINE, ROOT, SOFT, svg_doc, text

PAGE = "/guide/vegetable-cooking-nutrient-loss"
ORANGE, BLUE = "#e8833a", "#3b82c4"

# 83 组水煮对照的中位数：(简体, 日语, 全部)
MEDIAN = [("维生素 K", "ビタミンK", 97), ("钙", "カルシウム", 94), ("β-胡萝卜素", "β-カロテン当量", 93),
          ("铁", "鉄", 83), ("镁", "マグネシウム", 77), ("叶酸", "葉酸", 72), ("钾", "カリウム", 65),
          ("维生素 B1", "ビタミンB1", 60), ("维生素 C", "ビタミンC", 47)]

# 维生素 C：(简体, 繁体版用词, 日语, 水煮 %, 油炒 %)
PAIRS = [("圆白菜", "高丽菜", "キャベツ", 40, 99), ("韭菜", None, "にら", 36, 92),
         ("绿豆芽", None, "緑豆もやし", 24, 76), ("黑豆芽（黑吉豆）", None, "ブラックマッペもやし", 17, 65),
         ("大葱（葱白）", None, "根深ねぎ", 71, 100), ("豌豆苗", "豆苗", "豆苗", 21, 50),
         ("西兰花", "青花菜", "ブロッコリー", 44, 71), ("洋葱", None, "玉ねぎ", 64, 90),
         ("黄豆芽", None, "大豆もやし", 21, 46), ("茄子", None, "なす", 25, 38),
         ("胡萝卜（去皮）", "红萝卜（去皮）", "にんじん（皮なし）", 87, 86), ("芦笋", None, "アスパラガス", 100, 84)]


def fig_median(ja: bool, lang: str) -> str:
    x0, k, top = 150, 5.0, 84
    title = "ゆでた野菜に残る栄養の割合" if ja else "蔬菜煮过之后，各种营养还剩多少"
    b = [text(24, 40, title, lang, 21, weight="bold"),
         text(24, 64, "野菜83組の中央値（%）。重量の変化を含めて計算" if ja else "83 组蔬菜的中位数（%），已把重量变化算进去", lang, 12.5, SOFT)]
    for i, (zh, jp, v) in enumerate(MEDIAN):
        y = top + i * 29
        c = BRAND if v >= 90 else BLUE if v >= 70 else ORANGE
        b.append(text(x0 - 10, y + 15, jp if ja else zh, lang, 12.5, INK, "end"))
        b.append(f'<rect x="{x0}" y="{y}" width="{100 * k}" height="20" rx="3" fill="{LINE}" opacity="0.55"/>')
        b.append(f'<rect x="{x0}" y="{y}" width="{v * k:.0f}" height="20" rx="3" fill="{c}"/>')
        b.append(text(x0 + 100 * k + 10, y + 15, f"{v}%", lang, 12.5))
    return svg_doc(760, H1, b, lang, title, title)


def fig_pairs(ja: bool, lang: str) -> str:
    x0, k, top = 178, 5.1, 118
    title = "ビタミンC：ゆでる場合と炒める場合" if ja else "维生素 C：水煮和油炒差多少"
    b = [text(24, 40, title, lang, 21, weight="bold"),
         text(24, 64, "生の量を100%としたときの残存率" if ja else "以生的时候为 100%，烹调后还剩的比例", lang, 12.5, SOFT)]
    for x, c, zh, jp in ((24, ORANGE, "水煮（倒掉水）", "ゆで（ゆで汁は捨てる）"), (220, BRAND, "油炒", "油いため")):
        b.append(f'<circle cx="{x + 6}" cy="86" r="6" fill="{c}"/>')
        b.append(text(x + 18, 91, jp if ja else zh, lang, 12.5, INK))
    bottom = top + len(PAIRS) * 27 - 6
    for v in range(0, 101, 25):
        b.append(f'<line x1="{x0 + v * k:.1f}" y1="{top - 8}" x2="{x0 + v * k:.1f}" y2="{bottom}" stroke="{LINE}"/>')
        b.append(text(round(x0 + v * k, 1), bottom + 17, f"{v}%", lang, 11.5, SOFT, "middle"))
    for i, (zh, tw, jp, boil, fry) in enumerate(PAIRS):
        y = top + 5 + i * 27
        name = jp if ja else (tw or zh) if lang == "hant" else zh
        xb, xf = x0 + boil * k, x0 + fry * k
        b.append(text(x0 - 12, y + 4, name, lang, 12.5, INK, "end"))
        b.append(f'<line x1="{xb:.1f}" y1="{y}" x2="{xf:.1f}" y2="{y}" stroke="#cbd5e1" stroke-width="4"/>')
        for v, x, c in ((boil, xb, ORANGE), (fry, xf, BRAND)):
            b.append(f'<circle cx="{x:.1f}" cy="{y}" r="6" fill="{c}"/>')
        lo, hi = sorted((boil, fry))
        b.append(text(round(x0 + lo * k - 10, 1), y + 4, str(lo), lang, 11.5, SOFT, "end"))
        b.append(text(round(x0 + hi * k + 10, 1), y + 4, str(hi), lang, 11.5, SOFT))
    return svg_doc(760, H2, b, lang, title, title)


H1, H2 = 84 + len(MEDIAN) * 29 + 30, 118 + len(PAIRS) * 27 + 48
META = {
    "cooking-loss-median": {
        "w": 760, "h": H1, "page": PAGE,
        "alt": "83 组蔬菜水煮后营养保留率的中位数：维生素 K 97%，钙 94%，β-胡萝卜素 93%，铁 83%，镁 77%，叶酸 72%，钾 65%，维生素 B1 60%，维生素 C 47%",
        "caption": "怕水的是维生素 C、维生素 B1 和钾；脂溶性的维生素 K 和胡萝卜素几乎不受影响。",
        "ja": {"w": 760, "h": H1,
               "alt": "野菜83組をゆでた後の残存率の中央値。ビタミンK 97%、カルシウム94%、β-カロテン93%、鉄83%、マグネシウム77%、葉酸72%、カリウム65%、ビタミンB1 60%、ビタミンC 47%",
               "caption": "水に弱いのはビタミンC、B1、カリウム。脂溶性のビタミンKとカロテンはほとんど減りません。"}},
    "cooking-boil-vs-fry": {
        "w": 760, "h": H2, "page": PAGE,
        "alt": "12 种蔬菜水煮和油炒后维生素 C 保留率对比，水煮中位数 38%，油炒 80%，只有胡萝卜和芦笋水煮不输油炒",
        "caption": "12 种蔬菜里有 10 种，油炒留下的维生素 C 明显更多。",
        "ja": {"w": 760, "h": H2,
               "alt": "野菜12種のビタミンC残存率。ゆでの中央値38%、油いための中央値80%。にんじんとアスパラガスだけは、ゆでても差がないか上回る",
               "caption": "12種のうち10種で、炒めたほうがビタミンCが多く残りました。"}},
}

if __name__ == "__main__":
    for key, fn in (("cooking-loss-median", fig_median), ("cooking-boil-vs-fry", fig_pairs)):
        for lang in LANGS:
            out = IMG_DIR / f"{key}{'' if lang == 'hans' else '.' + lang}.svg"
            out.write_text(fn(lang == "ja", lang), encoding="utf-8", newline="\n")
    (ROOT / "data" / "cooking_loss_figures.json").write_text(
        json.dumps(META, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
