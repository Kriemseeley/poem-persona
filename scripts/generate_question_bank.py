import json
import logging
import os
import requests
import time
from pathlib import Path
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# Load env
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

def generate_batch(batch_index: int, amount: int = 10):
    prompt = f"""
你是一个专业的心理测量学专家，也是中国古典文学爱好者。
请你帮我设计 {amount} 道“诗词人格测试”的选择题。目前我们需要区分 MBTI 的 4 个维度（E/I, N/S, T/F, J/P）。
每道题必须贴近现代生活，并且四个选项要能映射到相应的心理维度上。

你必须严格只输出合法的 JSON 数组，不能有任何 Markdown 格式、代码块标记（不要```json），不能有废话。
数组中的对象的格式必须精确如下例：
[
  {{
    "title": "难得的休息日，你更倾向于怎么度过？",
    "options": [
      {{"text": "呼朋引伴到处浪", "impact": {{"E_I": 15, "P_J": 5}}}},
      {{"text": "在家清净独处", "impact": {{"E_I": -15, "P_J": -5}}}},
      {{"text": "去打开艺术展", "impact": {{"E_I": 5, "N_S": 15}}}},
      {{"text": "推进硬核任务表", "impact": {{"E_I": -10, "P_J": -20}}}}
    ]
  }}
]

注意：
1. impact 中的 key 只能是 "E_I", "N_S", "F_T", "P_J"。
2. 大于 0 代表偏 E, N, F, P；小于 0 代表偏 I, S, T, J。
3. 选项文字必须生动活泼，不限字数。
4. 这次生成的 {amount} 题尽量涉及（情感、职场、社交、花钱、网购、旅行等题材的不同组合）。
请直接输出纯 JSON Array：
"""
    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": "You are a professional JSON generator."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.8,
        "max_tokens": 4000
    }
    
    response = requests.post("https://api.deepseek.com/chat/completions", headers=headers, json=data)
    response.raise_for_status()
    result = response.json()
    content = result["choices"][0]["message"]["content"]
    
    # Simple clean up if it includes markdown blocks
    content = content.strip()
    if content.startswith("```json"):
        content = content[7:]
    if content.startswith("```"):
        content = content[3:]
    if content.endswith("```"):
        content = content[:-3]
        
    return json.loads(content.strip())

def main():
    if not DEEPSEEK_API_KEY:
        logger.error("DEEPSEEK_API_KEY is not defined in .env")
        return
        
    frontend_dir = Path(__file__).parent.parent / "frontend"
    q_file = frontend_dir / "questions.json"
    
    questions = []
    # 如果已经有题库，先加载
    if q_file.exists():
        with open(q_file, "r", encoding="utf-8") as f:
            questions = json.load(f)
            
    target_amount = 120
    needed = target_amount - len(questions)
    
    if needed <= 0:
        logger.info(f"已经有 {len(questions)} 道题目，满足需求。")
        return
        
    logger.info(f"当前题数 {len(questions)}，需要生成 {needed} 道题。")
    
    batches = (needed // 10) + (1 if needed % 10 != 0 else 0)
    for i in range(batches):
        logger.info(f"请求 Batch {i+1}/{batches}...")
        try:
            batch_qs = generate_batch(i, 10)
            # Assign sequential IDs
            start_id = len(questions) + 1
            for q in batch_qs:
                q["id"] = start_id
                start_id += 1
                
            questions.extend(batch_qs)
            # save per batch to prevent loss
            with open(q_file, "w", encoding="utf-8") as f:
                json.dump(questions, f, ensure_ascii=False, indent=2)
            logger.info(f"Batch {i+1} 成功！目前总题数: {len(questions)}")
        except Exception as e:
            logger.error(f"Batch {i+1} 报错: {e}")
            
        time.sleep(1) # rate limit prevention

if __name__ == "__main__":
    main()
