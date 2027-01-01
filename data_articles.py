"""“数据解读”文章：用公开调查、菜单、价格等数据自己计算整理的文章。

首页、/guide、顶部导航和侧栏都从这里取列表。新增一篇时：
1. 在 DATA_ARTICLES 里加一条（short = 侧栏短标题，finding = 一句话结论，basis = 数据来源和规模）；
2. 在 ORDER 里决定它在各语言版的位置，前 4 篇在首页带图显示。
结论里的数字必须和文章正文一致。"hant" 覆盖台湾版内容（仍写简体，输出时自动转换）。
"""

DATA_ARTICLES = {
    "average-steps-by-age": {
        "fig": "steps-age-mean",
        "short": "各年龄段平均步数",
        "finding": "日本 20–59 岁男性平均每天约 8,400–8,700 步，女性约 6,500–7,500 步，70 岁以后明显减少。",
        "basis": "日本国民健康与营养调查，约 1.7 万人的计步器记录",
        "ja": {
            "short": "年代別の平均歩数",
            "finding": "20〜50代の平均は男性約8,400〜8,700歩、女性約6,500〜7,500歩。70歳以上で大きく減ります。",
            "basis": "国民健康・栄養調査、約1万7千人の歩数計の記録",
        },
    },
    "average-sleep-by-age": {
        "fig": "sleep-age-mean",
        "short": "各年龄段睡眠时间",
        "finding": "日本人在 55–59 岁时睡得最少，平均 7 小时 17 分；50–54 岁有四成多的人平日睡不到 7 小时。",
        "basis": "日本社会生活基本调查，约 19 万人的时间日志",
        "ja": {
            "short": "年齢別の平均睡眠時間",
            "finding": "最も短いのは55〜59歳の7時間17分。50〜54歳の4割以上は、平日の睡眠が7時間未満です。",
            "basis": "社会生活基本調査、約19万人の生活時間の記録",
        },
    },
    "child-height-weight-by-age": {
        "fig": "child-growth-band",
        "short": "孩子的身高体重",
        "finding": "查 5–17 岁孩子的身高体重排在同龄人的哪个位置，以及每年长高多少、以后大约还会长多少。",
        "basis": "日本 2025 年学校保健统计调查，约 65 万名学生",
        "ja": {
            "short": "子どもの身長・体重",
            "finding": "5〜17歳の身長・体重が同い年の中でどのあたりか、17歳までにあと何cm伸びるかを調べられます。",
            "basis": "2025年度 学校保健統計調査、約65万人",
        },
    },
    "taiwan-japan-diet-comparison": {
        "fig": "taiwan-japan-diet-diff",
        "short": "台湾和日本的饮食对比",
        "finding": "台湾人吃的脂肪多 30%，日本人吃的盐更多，蔬菜两边几乎一样。",
        "basis": "台湾 2021–2025 年和日本 2025 年的营养调查",
        "ja": {
            "short": "台湾と日本の食事の比較",
            "finding": "脂質は台湾が30%多く、食塩は日本が多め。野菜の量はほぼ同じでした。",
            "basis": "台湾の2021〜2025年と日本の2025年の栄養調査",
        },
    },
    "taiwan-school-lunch": {
        "fig": "taiwan-lunch-calcium",
        "short": "台湾学校午餐",
        "finding": "小学午餐的标准是每顿钙 270–330 毫克，台北一所小学的实际平均只有 185 毫克。",
        "basis": "台北一所小学 60 顿午餐的逐日菜单，并对照台北和台中的其他学校",
        "hant": {
            "short": "国小营养午餐",
            "finding": "基准规定国小每餐钙质 270–330 毫克，台北一所国小的实际平均只有 185 毫克。",
            "basis": "台北一所国小 60 顿午餐的逐日菜单，并对照台北和台中的其他学校",
        },
        "ja": {
            "short": "台湾の学校給食",
            "finding": "小学校の基準は1食あたりカルシウム270〜330 mg。台北の小学校1校の平均は185 mgでした。",
            "basis": "台北の小学校1校の給食60食。台北と台中のほかの学校とも比較",
        },
    },
    "japan-convenience-store-meals": {
        "fig": "konbini-salt",
        "short": "日本便利店怎么选",
        "finding": "饭团约 200 kcal、盐 1.5 克；汤面一份就有 5.4–9.9 克盐。",
        "basis": "LAWSON 官网上的 309 件单人份商品",
        "ja": {
            "short": "コンビニ309商品の比較",
            "finding": "おにぎりは約200 kcal・食塩1.5 g。汁つきのめんは1食で食塩5.4〜9.9 gありました。",
            "basis": "ローソン公式サイトの1食分の商品309点",
        },
    },
    "japan-school-hospital-meals": {
        "fig": "japan-school-lunch-salt",
        "short": "日本学校午餐和医院餐",
        "finding": "学校午餐平均约 600 kcal、蛋白质 25–27 克；医院普通餐一天约 1,700–1,800 kcal。",
        "basis": "两个城市的 30 顿小学午餐，两家医院 12 天的菜单",
        "ja": {
            "short": "学校給食と病院食",
            "finding": "給食は1食約600 kcal・たんぱく質25〜27 g、病院の常食は1日約1,700〜1,800 kcalでした。",
            "basis": "小学校の給食30食と、病院の献立12日分",
        },
    },
    "vegetable-cooking-nutrient-loss": {
        "fig": "cooking-loss-median",
        "short": "蔬菜煮过剩多少营养",
        "finding": "水煮以后，维生素 C 约剩 47%，叶酸约剩 72%，钙和胡萝卜素还有九成以上。",
        "basis": "日本食品成分表里 83 组生、熟蔬菜的数据",
        "ja": {
            "short": "野菜をゆでたときの栄養",
            "finding": "ゆでるとビタミンCは約47%、葉酸は約72%が残り、カルシウムやカロテンは9割以上残ります。",
            "basis": "食品成分表の「生」と「ゆで」83組",
        },
    },
    "cheapest-balanced-diet": {
        "fig": "cheapest-diet-cost",
        "short": "最便宜的均衡菜单",
        "finding": "按膳食指南搭配奶、蛋、肉、鱼和蔬果，一天最少约 15 元，一个月约 460 元。",
        "basis": "2026 年中国大陆零售价，用线性规划计算",
        "hant": {
            "finding": "按国健署《每日饮食指南》搭配，一天最少约 247 元，一个月约 7,400 元。",
            "basis": "2026 年台湾零售价，用线性规划计算",
        },
        "ja": {
            "short": "最安のバランス献立",
            "finding": "食事バランスガイドに沿って魚・肉・果物までそろえると、1日約930円、1か月約2万8千円です。",
            "basis": "2026年の日本の小売価格を線形計画法で計算",
        },
    },
    "food-nutrition-cost": {
        "fig": "food-protein-cost",
        "short": "食材营养性价比",
        "finding": "同样买 10 克蛋白质，黄豆约 0.23 元，鸡蛋 1.1 元，猪肉 1.2 元，牛肉 3.6 元。",
        "basis": "26 种食材，2026 年 10–11 月中国大陆零售价",
        "hant": {
            "finding": "同样买 10 克蛋白质，白米约 6.7 元，鸡蛋 7.1 元，猪后腿肉 12.3 元，牛腱 19 元。",
            "basis": "22 种食材，2026 年 9–12 月台湾零售价",
        },
        "ja": {
            "short": "食材の栄養コスパ",
            "finding": "たんぱく質10 gあたり、豆腐は約33円、卵47円、鶏もも肉92円、国産牛肉は約525円です。",
            "basis": "27食品、2026年の日本の小売価格",
        },
    },
    "food-nutrient-map": {
        "fig": "food-nutrient-map",
        "short": "食物营养图谱",
        "finding": "109 种食物按营养分成 11 群：白米饭、面条和馒头几乎可以互换，蔬菜、水果和奶豆各有所长。",
        "basis": "109 种常见食物的营养成分，用聚类分析分组",
        "hant": {
            "finding": "109 种食物按营养分成 11 群：白饭、面条和米粉几乎可以互换，蔬菜、水果和乳品各有所长。",
        },
        "ja": {
            "short": "食品の栄養マップ",
            "finding": "109食品を栄養で11グループに分類。白ごはん・パスタ・ビーフンはほぼ置き換えられます。",
            "basis": "身近な109食品の成分値をクラスター分析",
        },
    },
}

_REST = [
    "average-steps-by-age", "average-sleep-by-age", "child-height-weight-by-age",
    "taiwan-japan-diet-comparison", "vegetable-cooking-nutrient-loss",
    "cheapest-balanced-diet", "food-nutrition-cost", "food-nutrient-map",
    "japan-convenience-store-meals", "japan-school-hospital-meals", "taiwan-school-lunch",
]
# 每个语言版把当地读者最关心的排在前面，其余按 _REST 的顺序接在后面
_FIRST = {
    "hans": [],
    "hant": ["taiwan-school-lunch", "taiwan-japan-diet-comparison"],
    "ja": ["japan-convenience-store-meals", "average-steps-by-age"],
}
ORDER = {k: v + [s for s in _REST if s not in v] for k, v in _FIRST.items()}


def data_articles(lang: str, article_of) -> list[dict]:
    """article_of(slug) 返回该语言版的文章；这里补上 fig / short / finding / basis。"""
    out = []
    for slug in ORDER[lang]:
        d = DATA_ARTICLES[slug]
        extra = {k: d[k] for k in ("fig", "short", "finding", "basis")}
        extra.update(d.get(lang, {}))
        out.append({**article_of(slug), **extra})
    return out
