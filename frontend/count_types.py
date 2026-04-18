import json, sys
sys.stdout.reconfigure(encoding='utf-8')
with open('frontend_poets_db.json', encoding='utf-8') as f:
    db = json.load(f)
from collections import Counter
cnt = Counter(p['mbti_type'] for p in db)
targets = ['ISTJ','ISTP','ESTJ','ESFJ','ESFP','ESTP']
print('=== 6 target types ===')
for t in targets:
    n = cnt.get(t, 0)
    flag = 'OK' if n >= 5 else f'NEED {5-n} more'
    print(f'{t}: {n:3d}  {flag}')
print('\n=== all types ===')
for t, n in sorted(cnt.items()):
    print(f'{t}: {n}')
