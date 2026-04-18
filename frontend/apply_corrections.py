import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open('frontend_poets_db.json', encoding='utf-8') as f:
    db = json.load(f)

targets = {
    'fanshu':         'ISTJ',
    'tangyinhuajia':  'ESFP',
}

for poet in db:
    if poet['id'] in targets:
        old = poet['mbti_type']
        new = targets[poet['id']]
        poet['mbti_type'] = new
        print(f"OK {poet['name']}: {old} -> {new}")

with open('frontend_poets_db.json', 'w', encoding='utf-8') as f:
    json.dump(db, f, ensure_ascii=False, separators=(',',':'))
print("Done.")
