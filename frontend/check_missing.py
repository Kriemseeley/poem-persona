import json, sys
sys.stdout.reconfigure(encoding='utf-8')
with open('frontend_poets_db.json', encoding='utf-8') as f:
    db = json.load(f)
ids_in_db = {p['id'] for p in db}
# 本批次所有诗人
to_check = [
    ('wei-zheng',   '魏徵'),
    ('qi-jiguang',  '戚继光'),
    ('yan-zhenqing','颜真卿'),
    ('chen-ziang',  '陈子昂'),
]
for id_, name in to_check:
    status = 'IN_DB' if id_ in ids_in_db else 'MISSING'
    print(f"{id_:20s} {name}  {status}")
