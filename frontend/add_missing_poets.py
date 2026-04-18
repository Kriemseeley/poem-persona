import json, sys
sys.stdout.reconfigure(encoding='utf-8')
with open('frontend_poets_db.json', encoding='utf-8') as f:
    db = json.load(f)
with open('new_poets2.json', encoding='utf-8') as f:
    new_poets = json.load(f)
existing_ids = {p['id'] for p in db}
added = []
for poet in new_poets:
    if poet['id'] not in existing_ids:
        db.append(poet)
        added.append(poet['name'] + '(' + poet['mbti_type'] + ')')
        print('ADD ' + poet['name'] + ' ' + poet['mbti_type'])
    else:
        print('SKIP ' + poet['name'])
with open('frontend_poets_db.json', 'w', encoding='utf-8') as f:
    json.dump(db, f, ensure_ascii=False, separators=(',', ':'))
print('Done: ' + ', '.join(added))
