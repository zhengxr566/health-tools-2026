"""生成《同龄人每天走多少步》文章的两张图（简体、繁体、日语）和 data/steps_age_figures.json。

用法（在仓库根目录）：python scripts/build_steps_age.py（加 --table 打印文章里的表格数字）
数据：日本厚生劳动省《国民健康・营养调查》。平均步数 = 2024 年和 2025 年平均值按人数加权；
分布 = 伽马分布估算，离散程度（标准差÷平均值）取 2017、2018、2019、2022、2023 年的合并值。
2024 年报告的标准差经过全国校正，明显偏小（同一报告的 BMI 标准差也小约四分之一），所以没有采用。
"""
from __future__ import annotations

import json
import math
import sys

from make_figures import BRAND, IMG_DIR, INK, LANGS, LINE, ROOT, SOFT, svg_doc, text

PAGE = "/guide/average-steps-by-age"
BLUE, PINK = "#3b82c4", "#e8833a"
AGES = [("20–29 岁", "20代"), ("30–39 岁", "30代"), ("40–49 岁", "40代"),
        ("50–59 岁", "50代"), ("60–69 岁", "60代"), ("70 岁以上", "70歳以上")]
# (n, mean) 2025 概要图12; 2024 报告第44表
Y25={"M":[(119,8505),(126,8135),(223,8246),(270,8170),(342,7522),(585,5689)],"F":[(110,6768),(159,5855),(259,7265),(368,7406),(396,6608),(722,4999)]}
Y24={"M":[(385,8802),(560,8880),(893,8671),(991,8472),(1209,8015),(2091,6219)],"F":[(467,7414),(642,6667),(1023,7259),(1262,7526),(1431,6852),(2583,5140)]}
OLD={"M":{2017:[(194,7904,4814),(290,7884,5038),(432,7662,4531),(367,7670,4403),(540,6744,4196),(680,5219,3728)],
2018:[(201,7913,4893),(296,8141,4448),(417,7556,4419),(400,7727,5209),(532,6463,3652),(654,5053,3695)],
2019:[(156,8301,5517),(189,8135,4725),(336,7734,4775),(340,7752,4570),(475,6759,4310),(628,5016,3682)],
2022:[(128,7445,5440),(185,7699,4854),(318,7345,4327),(322,7589,4486),(349,6361,4006),(610,4893,3555)],
2023:[(158,7714,5599),(231,7622,4801),(257,8039,4871),(370,7504,4841),(381,6159,3795),(588,5081,4268)]},
"F":{2017:[(180,6711,3579),(300,6543,3646),(487,6856,3590),(458,6857,3710),(602,5841,3265),(850,4368,3327)],
2018:[(209,6772,3617),(338,6298,3416),(444,6888,3480),(475,6809,3549),(607,6184,3475),(783,4317,3256)],
2019:[(171,6641,4179),(237,6816,3764),(384,6809,3920),(406,6841,4154),(517,5859,3618),(729,4225,3213)],
2022:[(163,6417,3584),(220,6383,3518),(342,6733,3515),(379,6754,3936),(397,6142,3768),(726,4422,3471)],
2023:[(145,6516,3855),(244,6160,3210),(304,7172,4218),(442,6449,3528),(445,5837,3348),(684,4000,2860)]}}


def gamma_cdf(a: float, x: float) -> float:
    if x <= 0:
        return 0.0
    term = total = 1 / a
    k = a
    for _ in range(2000):
        k += 1
        term *= x / k
        total += term
        if term < total * 1e-13:
            break
    return total * math.exp(-x + a * math.log(x) - math.lgamma(a))


def gamma_quantile(a: float, p: float) -> float:
    lo, hi = 0.0, 200.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if gamma_cdf(a, mid) < p else (lo, mid)
    return lo


def rows(sex: str) -> list[dict]:
    out = []
    for i in range(6):
        (n1, m1), (n2, m2) = Y24[sex][i], Y25[sex][i]
        mean = (n1 * m1 + n2 * m2) / (n1 + n2)
        old = [OLD[sex][y][i] for y in OLD[sex]]
        n = sum(o[0] for o in old)
        cv = math.sqrt(sum(o[0] * o[2] ** 2 for o in old) / n) / (sum(o[0] * o[1] for o in old) / n)
        a = 1 / cv ** 2
        th = mean / a
        out.append({"mean": mean, **{f"p{p}": th * gamma_quantile(a, p / 100) for p in (25, 50, 75, 90)},
                    **{f"ge{s}": 100 * (1 - gamma_cdf(a, s / th)) for s in (6000, 8000, 10000)}})
    return out


DATA = {s: rows(s) for s in "MF"}


def r100(v: float) -> int:
    return int(round(v / 100) * 100)


def legend(b, ja, lang, y):
    for x, c, zh, jp in ((24, BLUE, "男性", "男性"), (100, PINK, "女性", "女性")):
        b.append(f'<circle cx="{x + 6}" cy="{y}" r="6" fill="{c}"/>')
        b.append(text(x + 18, y + 5, jp if ja else zh, lang, 12.5, INK))


def fig_mean(ja: bool, lang: str) -> str:
    title = "年代別・1日の平均歩数" if ja else "各年龄段平均每天走多少步"
    b = [text(24, 40, title, lang, 21, weight="bold"),
         text(24, 64, "日本の20歳以上、約1万7千人（2024・2025年の調査を合算）" if ja
              else "日本 20 岁以上约 1.7 万人，2024 和 2025 年调查合并", lang, 12.5, SOFT)]
    legend(b, ja, lang, 88)
    base, k, x0 = 372, 0.027, 62
    for v in range(0, 10001, 2000):
        y = base - v * k
        b.append(f'<line x1="{x0}" y1="{y:.1f}" x2="736" y2="{y:.1f}" stroke="{LINE}"/>')
        b.append(text(x0 - 8, round(y + 4, 1), f"{v:,}", lang, 11.5, SOFT, "end"))
    for i, (zh, jp) in enumerate(AGES):
        cx = x0 + 58 + i * 112
        for s, c, dx in (("M", BLUE, -45), ("F", PINK, 1)):
            v = DATA[s][i]["mean"]
            h = v * k
            b.append(f'<rect x="{cx + dx}" y="{base - h:.1f}" width="44" height="{h:.1f}" rx="3" fill="{c}"/>')
            b.append(text(cx + dx + 22, round(base - h - 6, 1), f"{r100(v):,}", lang, 12, INK, "middle"))
        b.append(text(cx, base + 20, jp if ja else zh, lang, 12.5, INK, "middle"))
    return svg_doc(760, H1, b, lang, title, title)


def fig_range(ja: bool, lang: str) -> str:
    title = "同年代の真ん中の半分は何歩？" if ja else "同龄人里，中间一半的人走多少步"
    b = [text(24, 40, title, lang, 21, weight="bold"),
         text(24, 64, "帯は下位25%〜上位25%の範囲、白い線は中央値（推計）" if ja
              else "色带是从第 25% 到第 75% 的范围，白线是中位数（估算）", lang, 12.5, SOFT)]
    legend(b, ja, lang, 88)
    x0, k, top = 110, 0.0485, 118
    bottom = top + 6 * 52
    for v in range(0, 12001, 2000):
        x = x0 + v * k
        b.append(f'<line x1="{x:.1f}" y1="{top - 6}" x2="{x:.1f}" y2="{bottom}" stroke="{LINE}"/>')
        b.append(text(round(x, 1), bottom + 18, f"{v:,}", lang, 11.5, SOFT, "middle"))
    for i, (zh, jp) in enumerate(AGES):
        y = top + i * 52
        b.append(text(x0 - 12, y + 25, jp if ja else zh, lang, 12.5, INK, "end"))
        for s, c, dy in (("M", BLUE, 2), ("F", PINK, 23)):
            d = DATA[s][i]
            xa, xb, xm = (x0 + d[p] * k for p in ("p25", "p75", "p50"))
            b.append(f'<rect x="{xa:.1f}" y="{y + dy}" width="{xb - xa:.1f}" height="17" rx="4" fill="{c}"/>')
            b.append(f'<rect x="{xm - 1.5:.1f}" y="{y + dy}" width="3" height="17" fill="#ffffff"/>')
            b.append(text(round(xb + 8, 1), y + dy + 13, f"{r100(d['p50']):,}", lang, 11.5, SOFT))
    return svg_doc(760, H2, b, lang, title, title)


H1, H2 = 424, 118 + 6 * 52 + 48
META = {
    "steps-age-mean": {
        "w": 760, "h": H1, "page": PAGE,
        "alt": "日本各年龄段平均每天步数。男性：20 多岁 8,700，30 多岁 8,700，40 多岁 8,600，50 多岁 8,400，60 多岁 7,900，70 岁以上 6,100。女性：7,300、6,500、7,300、7,500、6,800、5,100",
        "caption": "20 到 59 岁变化不大，70 岁以后明显减少；各年龄段都是男性走得更多。",
        "ja": {"w": 760, "h": H1,
               "alt": "年代別の1日平均歩数。男性は20代8,700、30代8,700、40代8,600、50代8,400、60代7,900、70歳以上6,100。女性は7,300、6,500、7,300、7,500、6,800、5,100",
               "caption": "20〜50代はほぼ横ばいで、70歳以上で大きく減ります。どの年代も男性のほうが多く歩いています。"}},
    "steps-age-range": {
        "w": 760, "h": H2, "page": PAGE,
        "alt": "各年龄段步数的估算分布，色带为第 25% 到第 75% 的范围，数字为中位数，具体数值见下方表格",
        "caption": "色带右侧的数字是中位数。同一个年龄段里，走得多和走得少的人相差两倍以上。",
        "ja": {"w": 760, "h": H2,
               "alt": "年代別の歩数の分布（推計）。帯は25〜75パーセンタイル、数字は中央値。値は下の表を参照",
               "caption": "帯の右の数字は中央値。同じ年代でも、よく歩く人とあまり歩かない人では2倍以上の差があります。"}},
}

if __name__ == "__main__":
    if "--table" in sys.argv:
        for sx in "MF":
            for (zh, _), d in zip(AGES, DATA[sx]):
                print(sx, zh, *(r100(d[c]) for c in ("mean", "p25", "p50", "p75", "p90")), *(round(d[c]) for c in ("ge6000", "ge8000", "ge10000")))
        sys.exit()
    for key, fn in (("steps-age-mean", fig_mean), ("steps-age-range", fig_range)):
        for lang in LANGS:
            out = IMG_DIR / f"{key}{'' if lang == 'hans' else '.' + lang}.svg"
            out.write_text(fn(lang == "ja", lang), encoding="utf-8", newline="\n")
    (ROOT / "data" / "steps_age_figures.json").write_text(
        json.dumps(META, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
