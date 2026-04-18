import json
from pathlib import Path

raw_dir = Path("data/raw/poems")

for file_path in raw_dir.glob("*_poems.json"):
    with open(file_path, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except:
            continue
            
    if isinstance(data, list):
        # Found a broken format, fix it!
        pid = file_path.name.replace("_poems.json", "")
        # The name was the pid basically because generate_id fallback is name.
        # But wait, pypinyin makes it pinyin. We need the real name.
        # Check tier3 config to find real name
        pass
        
with open("data/tier_config.json", "r", encoding="utf-8") as f:
    config = json.load(f)
    
pid_to_name = {}
for tier in ['tier1', 'tier2', 'tier3']:
    for p in config.get(tier, []):
        pid_to_name[p['id']] = p['name']
        
for file_path in raw_dir.glob("*_poems.json"):
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    if isinstance(data, list):
        pid = file_path.name.replace("_poems.json", "")
        name = pid_to_name.get(pid, pid)
        poem_data = {
            "poet_id": pid,
            "name": name,
            "poems": data
        }
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(poem_data, f, ensure_ascii=False, indent=2)
            print(f"Fixed {file_path.name}")
