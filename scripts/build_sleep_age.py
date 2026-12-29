"""生成《同龄人每天睡多久》文章的三张图（简体、繁体、日语）和 data/sleep_age_figures.json。

用法（在仓库根目录）：python scripts/build_sleep_age.py（加 --table 打印文章里的表格数字）
数据：日本总务省统计局《令和 3 年（2021）社会生活基本调查》调查票 A，10 岁以上约 19 万人的生活时间日志。
  第 1-1 至 1-4 表：睡眠的总平均时间（分钟）；第 11 表：平日睡眠时长分组的人数（千人，15 岁以上）；
  平均时刻编第 3-1、24-2 表：起床和就寝的平均时刻；第 13-1 表：按手机、电脑使用时间分组的睡眠时间。
"""
from __future__ import annotations

import json
import sys

from make_figures import BRAND, IMG_DIR, INK, LANGS, LINE, ROOT, SOFT, svg_doc, text

PAGE = "/guide/average-sleep-by-age"
BLUE, PINK = "#3b82c4", "#e8833a"
AGES = ["10–14", "15–19", "20–24", "25–29", "30–34", "35–39", "40–44", "45–49",
        "50–54", "55–59", "60–64", "65–69", "70–74", "75–79", "80–84", "85+"]
POP = [5338, 5552, 6202, 6333, 6510, 7306, 8114, 9656, 9151, 7734, 7259, 7710, 9350, 6410, 4974, 4862]
WEEK = [525, 476, 502, 487, 483, 471, 459, 447, 440, 437, 443, 455, 474, 493, 516, 560]
MEN = [525, 476, 504, 480, 480, 472, 462, 457, 453, 447, 452, 466, 486, 505, 528, 565]
WOMEN = [525, 477, 500, 495, 487, 471, 455, 438, 428, 427, 434, 444, 463, 482, 508, 557]
WD = [507, 452, 487, 471, 468, 455, 443, 433, 426, 426, 435, 450, 470, 490, 516, 557]
SAT = [555, 523, 527, 516, 511, 496, 488, 469, 465, 452, 455, 462, 479, 495, 513, 565]
SUN = [583, 549, 552, 540, 533, 526, 507, 499, 486, 473, 472, 475, 486, 502, 521, 570]
# 平日就寝、平日起床、周六就寝、周日起床（24 点以后写成 24:xx）
CLOCK = ["22:19 6:40 22:25 7:49", "23:42 7:03 23:48 8:41", "24:10 8:02 24:09 9:06", "23:49 7:23 23:56 8:32",
         "23:37 7:09 23:29 8:05", "23:24 6:52 23:22 7:49", "23:21 6:36 23:14 7:28", "23:23 6:28 23:24 7:20",
         "23:17 6:18 23:22 7:08", "23:12 6:13 23:13 6:53", "22:59 6:11 22:57 6:41", "22:43 6:10 22:44 6:31",
         "22:32 6:15 22:29 6:26", "22:14 6:19 22:10 6:24", "21:58 6:22 22:04 6:29", "21:41 6:44 21:40 6:45"]
# 平日睡眠时长的人数（千人）：6 小时未满、6–7、7–8、8–9、9–10、10 小时以上；男、女
DAGES = ["15–19", "20–24", "25–29", "30–34", "35–39", "40–44", "45–49", "50–54", "55–59", "60–64", "65+"]
DM = [[278, 571, 892, 681, 224, 198],
      [245, 392, 833, 802, 407, 481],
      [268, 679, 890, 791, 302, 309],
      [296, 592, 1020, 711, 346, 351],
      [407, 744, 1021, 866, 355, 313],
      [412, 898, 1331, 866, 385, 207],
      [560, 1132, 1430, 1116, 404, 231],
      [599, 1097, 1443, 849, 379, 222],
      [499, 878, 1319, 691, 296, 167],
      [382, 801, 1147, 789, 300, 147],
      [669, 1645, 3474, 4296, 2668, 2041]]
DF = [[281, 633, 857, 503, 193, 242],
      [207, 414, 870, 713, 357, 469],
      [166, 438, 909, 762, 437, 377],
      [246, 597, 813, 748, 471, 313],
      [348, 746, 982, 884, 390, 244],
      [454, 880, 1342, 822, 360, 143],
      [801, 1311, 1493, 744, 257, 165],
      [849, 1317, 1436, 625, 218, 108],
      [615, 1221, 1188, 545, 189, 122],
      [463, 946, 1265, 723, 201, 84],
      [971, 2560, 5154, 4924, 2685, 2195]]
# 第 13-1 表：14 个年龄段（最后一段为 75 岁以上）的平均睡眠分钟数
PHONE = {"none": [539, 506, 536, 525, 517, 497, 487, 473, 469, 460, 457, 469, 484, 533],
         "<1h": [529, 477, 542, 497, 509, 484, 463, 453, 447, 441, 443, 457, 466, 489],
         "1-3h": [526, 471, 516, 491, 488, 477, 461, 446, 441, 437, 444, 450, 464, 481],
         "3-6h": [509, 471, 501, 482, 475, 470, 451, 441, 430, 430, 436, 445, 459, 483],
         "6-12h": [509, 473, 504, 487, 483, 463, 458, 441, 432, 426, 433, 439, 457, 481],
         "12h+": [530, 452, 466, 462, 451, 437, 430, 413, 414, 411, 411, 431, 446, 475]}
PHONE_POP = POP[:13] + [sum(POP[13:])]


def mins(s: str) -> int:
    h, m = s.split(":")
    return int(h) * 60 + int(m)


def hm(m: float) -> str:
    m = round(m)
    return f"{m // 60}:{m % 60:02d}"


def dist() -> list[list[float]]:
    """男女合计的百分比：<6、6–7、7–8、8–9、9 小时以上"""
    out = []
    for a, b in zip(DM, DF):
        v = [x + y for x, y in zip(a, b)]
        n = sum(v)
        out.append([100 * x / n for x in (*v[:4], v[4] + v[5])])
    return out


def clock() -> list[dict]:
    out = []
    for s in CLOCK:
        b, u, sb, su = map(mins, s.split())
        out.append({"bed": b, "up": u, "sbed": sb, "sup": su,
                    "shift": ((sb + su + 1440) - (b + u + 1440)) / 2})
    return out


def age(a: str, ja: bool) -> str:
    if a.endswith("+"):
        return a[:-1] + ("歳以上" if ja else " 岁以上")
    return a.replace("–", "〜") + "歳" if ja else a + " 岁"


def fig_mean(ja: bool, lang: str) -> str:
    title = "年齢別・1日の平均睡眠時間" if ja else "各年龄段平均每天睡多久"
    b = [text(24, 40, title, lang, 21, weight="bold"),
         text(24, 64, "日本の10歳以上、約19万人の生活時間記録（昼寝を含む・週平均）" if ja
              else "日本 10 岁以上约 19 万人的时间日志，含午睡，一周平均", lang, 12.5, SOFT)]
    for x, c, s in ((24, BLUE, "男性"), (100, PINK, "女性")):
        b.append(f'<circle cx="{x + 6}" cy="88" r="6" fill="{c}"/>')
        b.append(text(x + 18, 93, s, lang, 12.5, INK))
    x0, step, base, k = 92, 42, 372, 1.45
    y = lambda m: base - (m - 400) * k
    for m in (420, 450, 480, 510, 540, 570):
        b.append(f'<line x1="{x0 - 20}" y1="{y(m):.1f}" x2="740" y2="{y(m):.1f}" stroke="{LINE}"/>')
        lab = (f"{m // 60}時間" + ("30分" if m % 60 else "")) if ja else (f"{m // 60}.5 小时" if m % 60 else f"{m // 60} 小时")
        b.append(text(x0 - 26, round(y(m) + 4, 1), lab, lang, 11, SOFT, "end"))
    for d, c in ((MEN, BLUE), (WOMEN, PINK)):
        b.append(f'<polyline points="{" ".join(f"{x0 + i * step},{y(v):.1f}" for i, v in enumerate(d))}" fill="none" stroke="{c}" stroke-width="3" stroke-linejoin="round"/>')
        b += [f'<circle cx="{x0 + i * step}" cy="{y(v):.1f}" r="4" fill="{c}" stroke="#ffffff" stroke-width="1.5"/>' for i, v in enumerate(d)]
    b.append(text(x0 + 9 * step, round(y(MEN[9]) - 14, 1), hm(MEN[9]), lang, 12.5, BLUE, "middle", "bold"))
    b.append(text(x0 + 9 * step, round(y(WOMEN[9]) + 22, 1), hm(WOMEN[9]), lang, 12.5, "#b45a14", "middle", "bold"))
    for i, a in enumerate(AGES):
        b.append(text(x0 + i * step, base + 20, a, lang, 11, INK, "middle"))
    b.append(text(740, base + 40, "年齢（歳）" if ja else "年龄（岁）", lang, 11, SOFT, "end"))
    return svg_doc(760, H1, b, lang, title, title)


COL = ["#1e3a5f", "#3b6fa8", "#7fa9d4", "#bcd3ea", "#e3edf7"]


def fig_dist(ja: bool, lang: str) -> str:
    title = "平日の睡眠時間の分布" if ja else "平日睡几个小时：各年龄段的分布"
    labs = ["6時間未満", "6〜7時間", "7〜8時間", "8〜9時間", "9時間以上"] if ja else ["不到 6 小时", "6–7 小时", "7–8 小时", "8–9 小时", "9 小时以上"]
    b = [text(24, 40, title, lang, 21, weight="bold"),
         text(24, 64, "15歳以上・男女計。数字は割合（%）" if ja else "15 岁以上，男女合计；数字为百分比", lang, 12.5, SOFT)]
    for i, l in enumerate(labs):
        x = 24 + i * 118
        b.append(f'<rect x="{x}" y="80" width="14" height="14" rx="3" fill="{COL[i]}"/>')
        b.append(text(x + 20, 92, l, lang, 12.5, INK))
    x0, k, top = 104, 6.3, 114
    for i, (a, d) in enumerate(zip(DAGES, dist())):
        y, x = top + i * 32, x0
        b.append(text(x0 - 10, y + 17, age(a, ja), lang, 12, INK, "end"))
        for j, v in enumerate(d):
            w = v * k
            b.append(f'<rect x="{x:.1f}" y="{y}" width="{w - 1.5:.1f}" height="24" fill="{COL[j]}"/>')
            b.append(text(round(x + w / 2, 1), y + 17, f"{v:.0f}", lang, 12, "#ffffff" if j < 2 else INK, "middle"))
            x += w
    return svg_doc(760, H2, b, lang, title, title)


def fig_clock(ja: bool, lang: str) -> str:
    title = "平日は何時に寝て、何時に起きている？" if ja else "平日几点睡、几点起"
    b = [text(24, 40, title, lang, 21, weight="bold"),
         text(24, 64, "就寝時刻と起床時刻の平均（男女計）" if ja else "就寝和起床的平均时刻，男女合计", lang, 12.5, SOFT)]
    x0, k, top = 118, 0.86, 100
    X = lambda m: x0 + (m - 1260) * k
    bottom = top + 16 * 25
    for h in range(21, 34):
        x = X(h * 60)
        b.append(f'<line x1="{x:.1f}" y1="{top - 6}" x2="{x:.1f}" y2="{bottom}" stroke="{LINE}"/>')
        b.append(text(round(x, 1), bottom + 16, f"{h % 24}:00" , lang, 11, SOFT, "middle"))
    for i, (a, c) in enumerate(zip(AGES, clock())):
        y = top + i * 25
        xa, xb = X(c["bed"]), X(c["up"] + 1440)
        b.append(text(x0 - 26, y + 14, age(a, ja), lang, 12, INK, "end"))
        b.append(f'<rect x="{xa:.1f}" y="{y}" width="{xb - xa:.1f}" height="19" rx="9" fill="{BRAND}"/>')
        b.append(text(round(xa + 9, 1), y + 14, hm(c["bed"] % 1440), lang, 11.5, "#ffffff"))
        b.append(text(round(xb - 9, 1), y + 14, hm(c["up"]), lang, 11.5, "#ffffff", "end"))
    return svg_doc(760, H3, b, lang, title, title)


H1, H2, H3 = 440, 114 + 11 * 32 + 36, 100 + 16 * 25 + 48
META = {
    "sleep-age-mean": {
        "w": 760, "h": H1, "page": PAGE,
        "alt": "日本各年龄段平均睡眠时间的折线图。10–14 岁 8 小时 45 分，之后逐渐缩短，55–59 岁最短，男性 7 小时 27 分、女性 7 小时 7 分，然后再变长，85 岁以上超过 9 小时",
        "caption": "纵轴从 6 小时 40 分开始。45 岁到 84 岁，女性每个年龄段都比男性少睡约 20 分钟。",
        "ja": {"w": 760, "h": H1,
               "alt": "年齢別の平均睡眠時間の折れ線グラフ。10〜14歳は8時間45分、その後短くなり、55〜59歳が最短で男性7時間27分、女性7時間7分。その後は長くなり、85歳以上は9時間を超える",
               "caption": "縦軸は6時間40分から始まります。45〜84歳では、どの年齢層も女性の睡眠が約20分短くなっています。"}},
    "sleep-age-dist": {
        "w": 760, "h": H2, "page": PAGE,
        "alt": "15 岁以上各年龄段平日睡眠时长的分布，主要数值见下方表格",
        "caption": "颜色越深，睡得越少。50–54 岁睡不到 7 小时的人最多，占四成多。",
        "ja": {"w": 760, "h": H2,
               "alt": "15歳以上の平日の睡眠時間の分布。主な数値は下の表を参照",
               "caption": "色が濃いほど睡眠が短い人です。7時間未満の人は50〜54歳で最も多く、4割を超えます。"}},
    "sleep-age-clock": {
        "w": 760, "h": H3, "page": PAGE,
        "alt": "各年龄段平日的平均就寝和起床时刻，20–24 岁最晚，0:10 睡、8:02 起；数值见下方表格",
        "caption": "20–24 岁睡得最晚，此后随年龄增长越睡越早。起床时刻在 65–69 岁最早。",
        "ja": {"w": 760, "h": H3,
               "alt": "年齢別の平日の平均就寝・起床時刻。最も遅いのは20〜24歳で0:10就寝、8:02起床。値は下の表を参照",
               "caption": "就寝が最も遅いのは20〜24歳で、その後は年齢とともに早くなります。起床が最も早いのは65〜69歳です。"}},
}

if __name__ == "__main__":
    if "--table" in sys.argv:
        for i, (a, c) in enumerate(zip(AGES, clock())):
            print(a, hm(MEN[i]), hm(WOMEN[i]), hm(WD[i]), hm(SAT[i]), hm(SUN[i]), SUN[i] - WD[i],
                  "|", hm(c["bed"] % 1440), hm(c["up"]), hm(c["sbed"] % 1440), hm(c["sup"]), "shift", c["shift"], "wake", c["sup"] - c["up"])
        for a, d in zip(DAGES, dist()):
            print(a, *(f"{v:.1f}" for v in d), "| <7", f"{d[0] + d[1]:.1f}", "<8", f"{sum(d[:3]):.1f}", ">=8", f"{d[3] + d[4]:.1f}")
        for g, v in PHONE.items():
            m = sum(p * x for p, x in zip(PHONE_POP, v)) / sum(PHONE_POP)
            print(g, f"{m:.1f}", hm(m))
        sys.exit()
    for key, fn in (("sleep-age-mean", fig_mean), ("sleep-age-dist", fig_dist), ("sleep-age-clock", fig_clock)):
        for lang in LANGS:
            out = IMG_DIR / f"{key}{'' if lang == 'hans' else '.' + lang}.svg"
            out.write_text(fn(lang == "ja", lang), encoding="utf-8", newline="\n")
    (ROOT / "data" / "sleep_age_figures.json").write_text(
        json.dumps(META, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
