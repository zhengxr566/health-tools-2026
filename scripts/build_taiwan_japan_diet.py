"""生成《台湾和日本，谁吃得更健康》的插图和表格数字。

用法（在仓库根目录）：python scripts/build_taiwan_japan_diet.py（加 --table 打印文章里的数字）
数据：
  台湾：国民健康署《国民营养健康调查 110–114 年（2021–2025）第三波总报告》（115 年 12 月 29 日勘误版）
        表 3.3.1（六大类食物份数）、3.3.2（加权人数）、3.4.3–3.4.13（营养素）、3.5.1（体重）、3.9.1（外食）。
  日本：厚生劳动省《令和 7 年（2025）国民健康・营养调查结果概要》表 3–6；
        《令和 6 年（2024）国民健康・营养调查报告》第 9 表之 2（各类食物提供的营养素）、第 10 表（每餐的来源）、第 14 表（体重）。
台湾只公布分年龄组的平均值，这里用表 3.3.2 的加权人数合成 19 岁以上的平均值。
用同一方法合成“蔬菜达 3 份”的比例得到 17.8%，和报告公布的 19 岁以上数字相同。
"""
from __future__ import annotations

import json
import sys

from make_figures import IMG_DIR, INK, LANGS, LINE, ROOT, SOFT, svg_doc, text

PAGE = "/guide/taiwan-japan-diet-comparison"
TW_C, JP_C = "#e8833a", "#3b82c4"
TW_T, JP_T = "#b45a14", "#24598c"

# 台湾：各年龄组 19–44、45–64、65–74、75 岁以上；T 全体 M 男 F 女
POP = {"T": (8099.1, 6862.0, 2532.4, 1462.6), "M": (4116.2, 3284.5, 1189.8, 624.5), "F": (3982.8, 3577.5, 1342.6, 838.1)}
TW = {
    "energy": {"T": (2167, 2048, 1902, 1691), "M": (2460, 2381, 2085, 2019), "F": (1864, 1742, 1740, 1447)},
    "protein": {"T": (95.4, 89.8, 83.2, 73.3), "M": (108.0, 102.9, 89.6, 88.2), "F": (82.5, 77.8, 77.6, 62.2)},
    "fat": {"T": (87.8, 79.5, 70.9, 61.5), "M": (99.2, 91.5, 75.5, 75.2), "F": (76.0, 68.5, 66.7, 51.3)},
    "carb": {"T": (243.0, 234.2, 231.9, 210.4), "M": (273.6, 265.4, 256.3, 242.0), "F": (211.5, 205.6, 210.3, 186.9)},
    "fiber": {"T": (14.2, 17.8, 19.2, 17.6), "M": (14.8, 18.3, 18.9, 19.6), "F": (13.6, 17.3, 19.4, 16.1)},
    "calcium": {"T": (546, 587, 616, 612), "M": (572, 637, 596, 673), "F": (520, 541, 635, 567)},
    "potassium": {"T": (2515, 2748, 2740, 2450), "M": (2698, 2951, 2806, 2829), "F": (2327, 2563, 2683, 2168)},
    "sodium": {"T": (3446, 3082, 2685, 2310), "M": (3881, 3524, 3009, 2666), "F": (2997, 2676, 2399, 2045)},
    "fat_pct": {"T": (35.9, 34.7, 32.4, 30.8), "M": (36.0, 35.0, 31.9, 32.3), "F": (35.7, 34.3, 32.9, 29.6)},
    "carb_pct": {"T": (46.2, 47.3, 50.0, 52.1), "M": (46.0, 47.0, 50.6, 50.2), "F": (46.5, 47.6, 49.5, 53.5)},
}
# 日本 2025 年，20 岁以上：全体、男、女
JP = {"energy": (1908, 2123, 1724), "protein": (72.1, 78.5, 66.7), "fat": (61.7, 66.8, 57.4), "carb": (248.1, 274.7, 225.4),
      "fiber": (18.5, 19.6, 17.6), "calcium": (493, 500, 487), "potassium": (2292, 2377, 2220), "sodium": (3819, 4161, 3527),
      "fat_pct": (28.8, 27.9, 29.5), "carb_pct": (56.0, 57.2, 55.0)}
# 日本 2025 年分年龄：20–29、30–39、50–59、65–74、75 岁以上；前两组按受访人数合成 20–39 岁
JP_AGE = {"energy": (1913, 1853, 1936, 1950, 1859), "protein": (70.6, 70.0, 72.0, 74.9, 71.3), "fat_pct": (30.0, 30.3, 30.0, 28.7, 26.9),
          "fiber": (16.2, 16.1, 17.6, 19.9, 19.8), "sodium": (3489, 3412, 3724, 4092, 3890)}
JP_N = (254, 336)
# 台湾六大类食物份数（全体，四个年龄组）
TW_SERV = {"grain": (12.5, 11.2, 11.1, 10.0), "protein": (9.3, 8.4, 7.1, 5.9), "dairy": (0.5, 0.5, 0.6, 0.8), "oil": (5.3, 4.3, 3.8, 3.3),
           "nut": (0.4, 0.8, 1.0, 0.8), "veg": (2.3, 2.6, 2.8, 2.6), "fruit": (0.8, 1.5, 1.8, 1.5)}
# 日本 2024 年 20 岁以上，按台湾“份”的定义换算：谷薯 15 g 碳水，豆鱼蛋肉 7 g 蛋白质，乳品 8 g 蛋白质，油脂坚果 5 g 脂肪，蔬菜 25 kcal，水果 60 kcal
JP_SERV = {"grain": (152.5 + 9.1) / 15, "protein": (5.7 + 12.1 + 18.1 + 5.5) / 7, "dairy": 4.5 / 8, "oil": (11.1 + 2.3) / 5,
           "nut": 1.1 / 5, "veg": 66 / 25, "fruit": 53 / 60}
WEIGHT = {"TW": (73.8, 59.1), "JP": (67.5, 53.2)}
# 外食（含外带、买现成）占有吃的餐次：台湾 19 岁以上；日本 20 岁以上 = (现成菜 + 外食 + 员工餐厅) / (100 − 没有正常吃)
OUT_TW = (51.0, 55.5, 38.7)
OUT_JP = tuple(sum(a) / (100 - b) * 100 for a, b in (((7.0, 0.9, 0.1), 13.2), ((13.0, 14.2, 5.7), 5.1), ((6.9, 2.7, 0.2), 1.1)))


def mean(vals, sex: str = "T") -> float:
    return sum(v * p for v, p in zip(vals, POP[sex])) / sum(POP[sex])


def tw(key: str) -> tuple[float, float, float]:
    return tuple(mean(TW[key][s], s) for s in "TMF")


def diff(key: str) -> float:
    return (tw(key)[0] / JP[key][0] - 1) * 100


def jp_age(key: str) -> list[float]:
    a, b, *rest = JP_AGE[key]
    return [(a * JP_N[0] + b * JP_N[1]) / sum(JP_N), *rest]



def legend(b: list[str], x: int, y: int, ja: bool, lang: str) -> None:
    for i, (c, s) in enumerate(((TW_C, "台湾"), (JP_C, "日本"))):
        b.append(f'<rect x="{x + i * 66}" y="{y}" width="13" height="13" rx="3" fill="{c}"/>')
        b.append(text(x + i * 66 + 19, y + 11, s, lang, 12.5, INK))


def fig_diff(ja: bool, lang: str) -> str:
    title = "台湾の成人は日本より何%多い？少ない？" if ja else "台湾成人比日本多吃多少"
    b = [text(24, 40, title, lang, 21, weight="bold"),
         text(24, 64, "1日の平均摂取量。日本を0としたときの台湾の差" if ja else "每天平均摄取量，以日本为 0，看台湾多或少百分之几", lang, 12.5, SOFT)]
    rows = [("fat", "脂質", "脂肪", "g"), ("protein", "たんぱく質", "蛋白质", "g"), ("calcium", "カルシウム", "钙", "mg"), ("potassium", "カリウム", "钾", "mg"),
            ("energy", "エネルギー", "热量", "kcal"), ("carb", "炭水化物", "碳水化合物", "g"), ("fiber", "食物繊維", "膳食纤维", "g")]
    x0, k = 270, 8.2
    b.append(f'<line x1="{x0}" y1="86" x2="{x0}" y2="{92 + len(rows) * 40}" stroke="{SOFT}" stroke-width="1.5"/>')
    b.append(text(738, 90, "台湾 / 日本", lang, 11.5, SOFT, "end"))
    for i, (key, j, z, u) in enumerate(rows):
        y, d = 100 + i * 40, diff(key)
        c, ct = (TW_C, TW_T) if d > 0 else (JP_C, JP_T)
        b.append(text(24, y + 17, j if ja else z, lang, 14.5, INK))
        b.append(f'<rect x="{x0 if d > 0 else x0 + d * k:.1f}" y="{y}" width="{abs(d) * k:.1f}" height="24" rx="3" fill="{c}"/>')
        b.append(text(round(x0 + d * k + (8 if d > 0 else -8), 1), y + 17, f"{'+' if d > 0 else '−'}{abs(d):.0f}%", lang, 14, ct, "start" if d > 0 else "end", "bold"))
        n = 1 if u == "g" else 0
        b.append(text(738, y + 17, f"{tw(key)[0]:,.{n}f} / {JP[key][0]:,.{n}f} {u}", lang, 12, SOFT, "end"))
    b.append(text(24, H1 - 38, "台湾19歳以上（2021〜2025年）、日本20歳以上（2025年）" if ja else "台湾 19 岁以上（2021–2025 年），日本 20 岁以上（2025 年）", lang, 11, SOFT))
    return svg_doc(760, H1, b, lang, title, title)


def fig_serv(ja: bool, lang: str) -> str:
    title = "同じ「1份」で比べた食品の量" if ja else "换成同样的“份”，各类食物吃多少"
    b = [text(24, 40, title, lang, 21, weight="bold"),
         text(24, 64, "成人・1日平均。日本の数値を台湾の「份」（サービング）に換算" if ja else "成人每天平均份数，日本的数据按台湾“份”的定义换算", lang, 12.5, SOFT)]
    legend(b, 24, 82, ja, lang)
    rows = [("grain", "穀類・いも類", "全谷杂粮"), ("protein", "豆・魚・卵・肉", "豆鱼蛋肉"), ("oil", "油脂", "油脂"), ("veg", "野菜", "蔬菜"),
            ("fruit", "果物", "水果"), ("nut", "種実類", "坚果种子"), ("dairy", "乳製品", "乳品")]
    x0, k = 170, 45
    for i, (key, j, z) in enumerate(rows):
        y = 116 + i * 46
        b.append(text(24, y + 21, j if ja else z, lang, 14, INK))
        for dy, v, c, ct in ((0, mean(TW_SERV[key]), TW_C, TW_T), (17, JP_SERV[key], JP_C, JP_T)):
            b.append(f'<rect x="{x0}" y="{y + dy}" width="{v * k:.1f}" height="15" rx="2" fill="{c}"/>')
            b.append(text(round(x0 + v * k + 6, 1), y + dy + 12, f"{v:.1f}", lang, 12, ct, weight="bold"))
    b.append(text(24, H2 - 38, "日本は2024年。油脂にはマヨネーズを含む" if ja else "日本为 2024 年，油脂包含蛋黄酱", lang, 11, SOFT))
    return svg_doc(760, H2, b, lang, title, title)


def fig_age(ja: bool, lang: str) -> str:
    title = "差が大きいのは若い世代" if ja else "差距主要在年轻人"
    b = [text(24, 40, title, lang, 21, weight="bold"),
         text(24, 64, "年代別の1日の平均摂取量" if ja else "各年龄段每天的平均摄取量", lang, 12.5, SOFT)]
    legend(b, 24, 82, ja, lang)
    ages = ("若年", "中年", "65〜74歳", "75歳以上") if ja else ("青壮年", "中年", "65–74 岁", "75 岁以上")
    base, h = 372, 220
    for p, (key, s, lo, hi, step) in enumerate((("energy", "エネルギー（kcal）" if ja else "热量（kcal）", 1500, 2300, 200),
                                                 ("protein", "たんぱく質（g）" if ja else "蛋白质（g）", 60, 100, 10))):
        x0 = 70 + p * 366
        y = lambda v: base - (v - lo) / (hi - lo) * h
        X = lambda i: x0 + 34 + i * 80
        b.append(text(x0 - 6, 132, s, lang, 14, INK, weight="bold"))
        for v in range(lo, hi + 1, step):
            b.append(f'<line x1="{x0}" y1="{y(v):.1f}" x2="{x0 + 306}" y2="{y(v):.1f}" stroke="{LINE}"/>')
            b.append(text(x0 - 6, round(y(v) + 4, 1), f"{v:,}", lang, 11, SOFT, "end"))
        t, j = TW[key]["T"], jp_age(key)
        for d, o, c, ct in ((j, t, JP_C, JP_T), (t, j, TW_C, TW_T)):
            b.append(f'<polyline points="{" ".join(f"{X(i):.1f},{y(v):.1f}" for i, v in enumerate(d))}" fill="none" stroke="{c}" stroke-width="3" stroke-linejoin="round"/>')
            for i, v in enumerate(d):
                b.append(f'<circle cx="{X(i)}" cy="{y(v):.1f}" r="4.5" fill="{c}"/>')
                b.append(text(X(i), round(y(v) + (-11 if v > o[i] else 21), 1), f"{v:,.0f}", lang, 12, ct, "middle", "bold"))
        for i, a in enumerate(ages):
            b.append(text(X(i), base + 20, a, lang, 12, INK, "middle"))
    b.append(text(24, base + 48, "若年：台湾19〜44歳・日本20〜39歳、中年：台湾45〜64歳・日本50〜59歳。縦軸は0から始まっていません" if ja
                  else "青壮年：台湾 19–44 岁、日本 20–39 岁；中年：台湾 45–64 岁、日本 50–59 岁。纵轴不是从 0 开始", lang, 11, SOFT))
    return svg_doc(760, H3, b, lang, title, title)


def fig_out(ja: bool, lang: str) -> str:
    title = "外で買った・外で食べた食事の割合" if ja else "三餐里，有多少是外食"
    b = [text(24, 40, title, lang, 21, weight="bold"),
         text(24, 64, "成人。持ち帰りや買ってきた弁当・惣菜を含む" if ja else "成人，包括外带和买现成的饭菜回家吃", lang, 12.5, SOFT)]
    legend(b, 24, 82, ja, lang)
    base, k = 316, 3.3
    for v in range(0, 61, 20):
        b.append(f'<line x1="56" y1="{base - v * k:.1f}" x2="736" y2="{base - v * k:.1f}" stroke="{LINE}"/>')
        b.append(text(50, round(base - v * k + 4, 1), f"{v}%", lang, 11, SOFT, "end"))
    for i, m in enumerate(("朝食", "昼食", "夕食") if ja else ("早餐", "午餐", "晚餐")):
        x = 104 + i * 222
        for dx, v, c, ct in ((0, OUT_TW[i], TW_C, TW_T), (68, OUT_JP[i], JP_C, JP_T)):
            b.append(f'<rect x="{x + dx}" y="{base - v * k:.1f}" width="60" height="{v * k:.1f}" rx="3" fill="{c}"/>')
            b.append(text(x + dx + 30, round(base - v * k - 8, 1), f"{v:.0f}%", lang, 15, ct, "middle", "bold"))
        b.append(text(x + 64, base + 22, m, lang, 14, INK, "middle"))
    b.append(text(24, base + 50, "台湾は「普段の1週間」の回答（2021〜2025年）、日本は調査日1日の記録（2024年、社員食堂などを含む）" if ja
                  else "台湾问的是平常一周（2021–2025 年）；日本是调查当天的记录（2024 年，含员工餐厅）", lang, 11, SOFT))
    return svg_doc(760, H4, b, lang, title, title)


H1, H2, H3, H4 = 440, 500, 454, 400
META = {
    "taiwan-japan-diet-diff": {
        "w": 760, "h": H1, "page": PAGE,
        "alt": "台湾成人每天平均摄取量和日本相比：脂肪多 30%，蛋白质多 25%，钙多 17%，钾多 15%，热量多 8%；碳水化合物少 5%，膳食纤维少 11%",
        "caption": "热量只多 8%，脂肪却多 30%。",
        "ja": {"w": 760, "h": H1,
               "alt": "台湾の成人の1日平均摂取量を日本と比べた差。脂質+30%、たんぱく質+25%、カルシウム+17%、カリウム+15%、エネルギー+8%、炭水化物−5%、食物繊維−11%",
               "caption": "エネルギーの差は8%ですが、脂質は30%多くなっています。"}},
    "taiwan-japan-diet-servings": {
        "w": 760, "h": H2, "page": PAGE,
        "alt": "台湾和日本成人每天各类食物的份数。全谷杂粮 11.6 对 10.8，豆鱼蛋肉 8.4 对 5.9，油脂 4.6 对 2.7，蔬菜 2.5 对 2.6，水果 1.2 对 0.9，坚果 0.7 对 0.2，乳品 0.5 对 0.6",
        "caption": "差得最多的是豆鱼蛋肉和油脂。蔬菜和乳品几乎一样。",
        "ja": {"w": 760, "h": H2,
               "alt": "台湾と日本の成人の食品群別サービング数。穀類・いも類11.6対10.8、豆・魚・卵・肉8.4対5.9、油脂4.6対2.7、野菜2.5対2.6、果物1.2対0.9、種実類0.7対0.2、乳製品0.5対0.6",
               "caption": "差が大きいのは「豆・魚・卵・肉」と油脂。野菜と乳製品はほぼ同じです。"}},
    "taiwan-japan-diet-age": {
        "w": 760, "h": H3, "page": PAGE,
        "alt": "各年龄段的热量和蛋白质。台湾从青壮年的 2,167 大卡、95 克降到 75 岁以上的 1,691 大卡、73 克；日本各年龄段都在 1,850 到 1,950 大卡、70 到 75 克左右",
        "caption": "台湾的线随年龄往下掉，日本的线几乎是平的。",
        "ja": {"w": 760, "h": H3,
               "alt": "年代別のエネルギーとたんぱく質。台湾は若年の2,167kcal・95gから75歳以上の1,691kcal・73gへ下がり、日本はどの年代も約1,850〜1,950kcal・70〜75gで横ばい",
               "caption": "台湾は年齢とともに下がり、日本はほぼ横ばいです。"}},
    "taiwan-japan-diet-out": {
        "w": 760, "h": H4, "page": PAGE,
        "alt": "外食占三餐的比例。早餐台湾 51%、日本 9%；午餐 56% 和 35%；晚餐 39% 和 10%",
        "caption": "差得最多的是早餐：台湾有一半是外食，日本不到一成。",
        "ja": {"w": 760, "h": H4,
               "alt": "外食・持ち帰りの割合。朝食は台湾51%・日本9%、昼食は56%・35%、夕食は39%・10%",
               "caption": "差が最も大きいのは朝食。台湾では半分が外食・持ち帰り、日本では1割未満です。"}},
}

if __name__ == "__main__":
    if "--table" in sys.argv:
        for key in TW:
            print(key, [round(v, 1) for v in tw(key)], JP[key], f"{diff(key):+.1f}%", "age", TW[key]["T"], [round(v, 1) for v in jp_age(key)] if key in JP_AGE else "")
        print("salt g", [round(v * 2.54 / 1000, 1) for v in tw("sodium")], "age", [round(v * 2.54 / 1000, 1) for v in TW["sodium"]["T"]],
              [round(v * 2.54 / 1000, 1) for v in jp_age("sodium")])
        for key in ("energy", "protein"):
            print(key, "per kg", [round(tw(key)[i + 1] / WEIGHT["TW"][i], 2) for i in (0, 1)], [round(JP[key][i + 1] / WEIGHT["JP"][i], 2) for i in (0, 1)])
        print("serv", {k: (round(mean(v), 2), round(JP_SERV[k], 2)) for k, v in TW_SERV.items()})
        print("out", OUT_TW, [round(v, 1) for v in OUT_JP])
        sys.exit()
    for key, fn in (("diff", fig_diff), ("servings", fig_serv), ("age", fig_age), ("out", fig_out)):
        for lang in LANGS:
            out = IMG_DIR / f"taiwan-japan-diet-{key}{'' if lang == 'hans' else '.' + lang}.svg"
            out.write_text(fn(lang == "ja", lang), encoding="utf-8", newline="\n")
    (ROOT / "data" / "taiwan_japan_diet_figures.json").write_text(
        json.dumps(META, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
