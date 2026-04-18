"""
Poet Persona — MBTI 全 16 类型匹配测试
复现 JS 端 calculateDistance 逻辑：对每种 MBTI 使用极端得分向量（0 或 100），
验证能否匹配到对应或合理的诗人。
"""
import json, math, sys
sys.stdout.reconfigure(encoding='utf-8')

with open('frontend_poets_db.json', encoding='utf-8') as f:
    DB = json.load(f)

# 维度说明：0=左侧字母，100=右侧字母
# E_I: 0=I, 100=E  |  N_S: 0=N, 100=S  |  F_T: 0=T, 100=F  |  P_J: 0=J, 100=P
DIMS = ['E_I', 'N_S', 'F_T', 'P_J']

VECTORS = [
    ('INTJ', dict(E_I=0,   N_S=0,   F_T=0,   P_J=0)),
    ('INTP', dict(E_I=0,   N_S=0,   F_T=0,   P_J=100)),
    ('ENTJ', dict(E_I=100, N_S=0,   F_T=0,   P_J=0)),
    ('ENTP', dict(E_I=100, N_S=0,   F_T=0,   P_J=100)),
    ('INFJ', dict(E_I=0,   N_S=0,   F_T=100, P_J=0)),
    ('INFP', dict(E_I=0,   N_S=0,   F_T=100, P_J=100)),
    ('ENFJ', dict(E_I=100, N_S=0,   F_T=100, P_J=0)),
    ('ENFP', dict(E_I=100, N_S=0,   F_T=100, P_J=100)),
    ('ISTJ', dict(E_I=0,   N_S=100, F_T=0,   P_J=0)),
    ('ISFJ', dict(E_I=0,   N_S=100, F_T=100, P_J=0)),
    ('ESTJ', dict(E_I=100, N_S=100, F_T=0,   P_J=0)),
    ('ESFJ', dict(E_I=100, N_S=100, F_T=100, P_J=0)),
    ('ISTP', dict(E_I=0,   N_S=100, F_T=0,   P_J=100)),
    ('ISFP', dict(E_I=0,   N_S=100, F_T=100, P_J=100)),
    ('ESTP', dict(E_I=100, N_S=100, F_T=0,   P_J=100)),
    ('ESFP', dict(E_I=100, N_S=100, F_T=100, P_J=100)),
]

def distance(u, poet_scores):
    return math.sqrt(sum((u[d] - float(poet_scores.get(d, 50)))**2 for d in DIMS))

def scores_to_mbti(v):
    return (('E' if v['E_I'] >= 50 else 'I') +
            ('S' if v['N_S'] >= 50 else 'N') +
            ('F' if v['F_T'] >= 50 else 'T') +
            ('P' if v['P_J'] >= 50 else 'J'))

def best_match(vec):
    mbti = scores_to_mbti(vec)
    bucket = [p for p in DB if p.get('mbti_type') == mbti and p.get('scores')]
    pool   = bucket if bucket else [p for p in DB if p.get('scores')]  # 空桶降级全局
    best, min_d = None, float('inf')
    for p in pool:
        d = distance(vec, p['scores'])
        if d < min_d:
            min_d, best = d, p
    return best, min_d

print(f"{'类型':6} {'测试向量 (I/S/T/J方向=0)':32} {'匹配诗人':8} {'诗人类型':6} {'距离':6}  结果")
print('-' * 80)

ok, warn = 0, 0
for mbti, vec in VECTORS:
    poet, dist = best_match(vec)
    matched = poet['mbti_type'] == mbti
    if matched: ok += 1
    else: warn += 1
    flag = 'OK' if matched else f'!! got {poet["mbti_type"]}'
    vec_str = f"E_I={vec['E_I']:3} N_S={vec['N_S']:3} F_T={vec['F_T']:3} P_J={vec['P_J']:3}"
    print(f"{mbti:6} {vec_str}  {poet['name']:8} {poet['mbti_type']:6} {dist:5.1f}  {flag}")

print('-' * 80)
print(f"共 {len(VECTORS)} 类型 | OK={ok} | WARN={warn}")
