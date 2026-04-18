import json
import random

scenarios = [
    '若逢命途流转，辞乡远游，', '休沐之日，难得浮生半日闲，', '朝堂论政，新法遇阻，', '构思诗文，起笔之核多源于，',
    '初入官场/书场，置身陌生宴席，', '奉命统率偏师征伐边患，军帐中，', '听闻挚友科举落榜/贬谪，前去探望时，',
    '独自打理一间藏书阁，', '身处乱世/太平盛世，最值得一生追求的是，', '深山偶遇高僧/老叟清谈天下，',
    '被贬岭南，瘴气横行之地，', '偶然获赐千两黄金/奇珍异宝，', '乡野隐居之时，忽接朝廷重用诏书，',
    '春日游园，值牡丹盛开，', '中秋夜宴，月色清明，', '寒冬腊月，大雪封山之时，',
    '遭遇知己背叛、割袍断义后，', '偶获一本绝世失传的兵书/曲谱，', '游历江南，见繁华烟柳之地，',
    '年老致仕，退居林泉之际，'
]

actions_EI = [
    [
        {'text': '广发拜帖，邀名流雅集，曲水流觞，不醉不归', 'impact': {'E_I': 20, 'F_T': 5}},
        {'text': '闭门谢客，独坐庭院，与清月对影成三人', 'impact': {'E_I': -20, 'F_T': 5}},
        {'text': '主动结交数位豪杰，论剑煮酒，畅谈天下', 'impact': {'E_I': 20, 'N_S': -5}},
        {'text': '隐藏行迹，不愿引人注目，静观世间百态', 'impact': {'E_I': -20, 'N_S': -5}}
    ],
    [
        {'text': '口若悬河，与宾客相谈甚欢，轻易成为全场焦点', 'impact': {'E_I': 20, 'N_S': 5}},
        {'text': '退居一隅，独饮杯中酒，冷眼旁观他人的逢场作戏', 'impact': {'E_I': -20, 'N_S': 5}},
        {'text': '拉黑脸的同僚一起狂欢，试图活跃气氛', 'impact': {'E_I': 20, 'P_J': 5}},
        {'text': '默默聆听别人高论，内心波澜不惊，少有插话', 'impact': {'E_I': -20, 'P_J': -5}}
    ],
    [
        {'text': '觉得独自一人太过清苦，定要寻人结伴而行', 'impact': {'E_I': 20}},
        {'text': '反而觉得摆脱了尘世交游，独自一人正好清静', 'impact': {'E_I': -20}},
        {'text': '立刻张罗人手，将冷清之地变作热闹非凡之所', 'impact': {'E_I': 20, 'P_J': 10}},
        {'text': '随遇而安，无论周遭人多人少，只守住内心的宁静', 'impact': {'E_I': -20, 'P_J': 10}}
    ]
]

actions_NS = [
    [
        {'text': '神游八极，思接千载，借景抒发宇宙大荒之悟', 'impact': {'N_S': 20, 'E_I': 5}},
        {'text': '取眼前真景，细绘一帘微雨、一枝折柳，工笔如真', 'impact': {'N_S': -20, 'E_I': -5}},
        {'text': '推演气运消长，洞察百年后山川移位的宏大格局', 'impact': {'N_S': 20, 'P_J': -5}},
        {'text': '细数当朝赋税几何，江南米价涨落，探讨治水实务', 'impact': {'N_S': -20, 'P_J': -5}}
    ],
    [
        {'text': '偏爱缥缈玄幻之辞，重意境而轻辞藻格律', 'impact': {'N_S': 20, 'P_J': 5}},
        {'text': '引经据典，字字考究出处，不离前人法度', 'impact': {'N_S': -20, 'P_J': -5}},
        {'text': '脑洞大开，时常构想海外仙山的奇幻异景', 'impact': {'N_S': 20, 'F_T': 5}},
        {'text': '脚踏实地，记录乡野农事与柴米油盐的点滴', 'impact': {'N_S': -20, 'F_T': 5}}
    ],
    [
        {'text': '推断这背后必有不为人知的上古秘闻，欲探寻缘由', 'impact': {'N_S': 20}},
        {'text': '按照已知的经史法则或兵书去应对，不信怪力乱神', 'impact': {'N_S': -20}},
        {'text': '浮想联翩，以此为蓝本构想出一部跌宕起伏的传奇', 'impact': {'N_S': 20, 'P_J': 10}},
        {'text': '查阅卷宗，搜集实证，力求还原事实之本质', 'impact': {'N_S': -20, 'P_J': -10}}
    ]
]

actions_FT = [
    [
        {'text': '感同身受，陪其长吁短叹，大哭一场', 'impact': {'F_T': 20, 'E_I': 5}},
        {'text': '分析此战失利之本质，指出其策论中的谬误', 'impact': {'F_T': -20, 'E_I': -5}},
        {'text': '念及苍生疾苦，悲天悯人，以仁爱宽恕之道安抚', 'impact': {'F_T': 20, 'N_S': 5}},
        {'text': '律法面前不讲人情，富国强兵乃第一要务，利弊当算尽', 'impact': {'F_T': -20, 'N_S': -5}}
    ],
    [
        {'text': '重信义而轻利害，宁可舍身以全知己之恩', 'impact': {'F_T': 20, 'P_J': 5}},
        {'text': '抛却私情，唯求真理与天下大治的大义', 'impact': {'F_T': -20, 'P_J': -5}},
        {'text': '凭内心情感冲动决断，虽千万人吾往矣', 'impact': {'F_T': 20, 'E_I': 5}},
        {'text': '冷面无私，公私分明，纵是亲信亦不可网开一面', 'impact': {'F_T': -20, 'E_I': -5}}
    ],
    [
        {'text': '以退为进，不忍伤害昔日同僚的情面，委曲求全', 'impact': {'F_T': 20}},
        {'text': '据理力争，拿出铁证当面对质，一切靠实力说话', 'impact': {'F_T': -20}},
        {'text': '尝试化解恩怨，认为万物皆有情，相逢何必曾相识', 'impact': {'F_T': 20, 'N_S': 10}},
        {'text': '斩草除根，为了长远的利益绝不留有任何隐患', 'impact': {'F_T': -20, 'E_I': -10}}
    ]
]

actions_PJ = [
    [
        {'text': '随心所欲，不设归期，行到水穷处，坐看云起时', 'impact': {'P_J': 20, 'N_S': 5}},
        {'text': '布沙盘推演，权衡天时地利，考量利弊得失以谋定后动', 'impact': {'P_J': -20, 'N_S': -5}},
        {'text': '仅带几卷书与一把剑，临阵决断，出奇兵险招', 'impact': {'P_J': 20, 'E_I': 5}},
        {'text': '厚厚的军令规章与粮草账目，每日查验，严丝合缝', 'impact': {'P_J': -20, 'E_I': -5}}
    ],
    [
        {'text': '随看随放，看似杂乱无章，但要找孤本时一摸便能拿对', 'impact': {'P_J': 20, 'N_S': 5}},
        {'text': '分门别类，经史子集标记得清清楚楚，容不得错乱', 'impact': {'P_J': -20, 'N_S': -5}},
        {'text': '享受突如其来的变故，认为这是命运的最佳馈赠', 'impact': {'P_J': 20, 'F_T': 5}},
        {'text': '遵循既定且严密的计划，一环扣一环，极度厌恶脱轨', 'impact': {'P_J': -20, 'F_T': -5}}
    ],
    [
        {'text': '不看地图，随缘赶路，遇见路边野花也能停留半日', 'impact': {'P_J': 20}},
        {'text': '掐准时辰，按驿站分布严格赶路，务必按期抵达', 'impact': {'P_J': -20}},
        {'text': '遇到分歧时临时投票决议，灵活改变路线也无妨', 'impact': {'P_J': 20, 'E_I': 10}},
        {'text': '一旦定下策略便绝不更改，哪怕前方有万难也得强攻', 'impact': {'P_J': -20, 'T_F': -10}}
    ]
]

pools = [actions_EI, actions_NS, actions_FT, actions_PJ]

random.seed(42)
questions = []
id_c = 1

# Generate 80 unique questions. We run a loop to generate exactly 80.
while len(questions) < 80:
    s = random.choice(scenarios)
    target_pool = random.choice(pools)
    target_options = random.choice(target_pool)
    
    # Shuffle options internally for realism
    options_copy = list(target_options)
    random.shuffle(options_copy)

    # 4 distinct variants of the question prompt
    variants = ['设想一下：', '假若此刻：', '譬如：', '若有朝一日：', '借问：']
    prefix = random.choice(variants)
    
    # ensure no duplicate exact wording for question title by doing simple trick
    title = f"{prefix}{s}阁下会作何反应？"
    
    # Avoid exact duplicates
    if not any(q['title'] == title for q in questions):
        questions.append({
            'id': id_c,
            'title': title,
            'options': options_copy
        })
        id_c += 1

with open('questions.json', 'w', encoding='utf-8') as f:
    json.dump(questions, f, ensure_ascii=False, indent=2)

print(f'Successfully generated {len(questions)} distinct MBTI items in questions.json')
