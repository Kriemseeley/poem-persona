"""
分析各建议修改是否合理，规则：
  维度说明: E_I (0=I, 100=E) / N_S (0=N, 100=S) / F_T (0=T, 100=F) / P_J (0=J, 100=P)
  判断逻辑: 建议新类型比原类型得分更匹配视为合理
"""
import json

with open('frontend_poets_db.json', encoding='utf-8') as f:
    db = json.load(f)

def get_poet(id_):
    return next((x for x in db if x['id'] == id_), None)

# 建议修改列表: (id, 原类型, 建议类型, 依据说明)
proposals = [
    # ISTJ 建议
    ('dufu',         'ISFJ', 'ISTJ', '杜甫:E_I=15✓ N_S=20(强N,非S,需100)✗ F_T=85(强F,非T)✗ 需改2维'),
    ('wanganshi',    'INTJ', 'ISTJ', '王安石:E_I=15✓ N_S=85(强S✓) F_T=20(T✓) P_J=30(J✓) INTJ需N但N_S=85显示S，改1维'),
    ('fanshu',       'INFJ', 'ISTJ', '范仲淹:E_I=20✓ N_S=65(S倾向✓) F_T=35(T倾向✓) P_J=48(J边界✓) INFJ需N+F，分数显示S+T，合理'),
    ('luyou',        'ISFP', 'ISTJ', '陆游:E_I=30 N_S=35(N) F_T=65(F) P_J=62(P) ISTJ需S+T+J，三维不符'),
    # 不在库中
    # ('weizhen',   'N/A',  'ISTJ', '魏徵: 不在数据库'),
    # ('simaker',   'N/A',  'ISTJ', '司马光已是ISTJ'),
    # ('zhangjiu',  'INFP', 'ISTJ', '张九龄P_J=92极P，ISTJ需J，完全相反'),
    # ('wentianx',  'ENFJ', 'ISTJ', '文天祥E_I=85极E+F_T=90极F，ISTJ需I+T，两维反'),

    # ISTP 建议
    ('taoyuanming',  'INFP', 'ISTP', '陶渊明:N_S=20(强N) F_T=85(强F) ISTP需S+T，两维相反'),
    ('jiaodao',      'ISTP', 'ISTP', '贾岛已经是ISTP，无需修改'),
    ('liuzonggyuan', 'INTJ', 'ISTP', '柳宗元:N_S=85(S✓) F_T=45(T✓) 但P_J=20(极J)，ISTP需P，一维相反，且已是INTJ'),

    # ESTJ 建议
    ('cao-cao',      'ENTJ', 'ESTJ', '曹操:N_S=25(N)，ESTJ需S，且ENTJ也合理，不必改'),

    # ESFJ 建议
    ('heszhijang',   'ENFP', 'ESFJ', '贺知章:N_S=73(S✓) F_T=77(F✓) E_I=52(E✓) P_J=67(P),ESFJ需J，P_J=67偏P不支持'),

    # ESFP 建议
    ('tangyinhuajia','ENFP', 'ESFP', '唐寅:N_S=62(S✓) E✓ F✓ P✓ 只改N→S，分数支持，合理'),
    ('yuanmei',      'ENFP', 'ESFP', '袁枚:N_S=62(S✓) E✓ F✓ P✓ 只改N→S，分数支持，合理'),
    ('liuyong',      'ISFP', 'ESFP', '柳永:E_I=42(I边界),ESFP需E，支撑弱，不改'),

    # ESTP 建议
    ('libai',        'ENFP', 'ESTP', '李白:F_T=90(极F)，ESTP需T，完全相反，不改'),
    ('luobinwang',   'ENFP', 'ESTP', '骆宾王:F_T=65(F)，ESTP需T，不改'),
]

print("="*80)
print(f"{'ID':20s} {'姓名':6s} {'当前':6s} {'建议':6s} {'结论':6s}  分析")
print("="*80)
for item in proposals:
    id_, cur, suggest, note = item
    p = get_poet(id_)
    if not p:
        print(f"{id_:20s} {'-':6s} {cur:6s} {suggest:6s} {'不在库':6s}  {note}")
        continue
    s = p.get('scores', {})
    action = '✅修改' if cur != suggest and '合理' in note else ('⏭已是' if cur == suggest else '❌跳过')
    print(f"{id_:20s} {p['name']:6s} {cur:6s} {suggest:6s} {action:6s}  {note}")
