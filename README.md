# Poet Persona - 古代诗人 MBTI 图谱数据引擎

本项目是一个用于提取、分析并判定中国古代诗人 MBTI 人格类型的数据处理管线（Pipeline）。它通过非监督式的网络爬虫获取原生语料库，借助传统 NLP 特征提取（情感极性、意象分类、诗词风格统计），最终融合生平交游史，输入大语言模型（DeepSeek/Qwen）进行人类专家级别的 MBTI 判定，以此输出极具网感的人格特征档案，旨在为下游的“H5 诗词人格测试”产品提供即插即用的只读数据库。

## 🚀 快速使用

### 1. 环境配置
1. 安装依赖：`pip install -r requirements.txt`
2. 配置环境变量：将 `.env` 配置好你的大模型 API KEY，例如 `DEEPSEEK_API_KEY=xxx` 或使用 Cookie 越权。

### 2. 爬取与分析管线
所有操作均统一收束于 `scripts/run_analysis.py` 入口点。

```bash
# 针对全部 Tier1与Tier2 诗人，从爬取到MBTI分析一键执行
python scripts/run_analysis.py --stage all --tier 1 2

# 若仅需对某一位单独进行调试提取，可使用 names 参数
python scripts/run_analysis.py --stage all --names 王维 孟浩然
```

### 3. 数据层与导出
- **Raw Data**: 存放在 `data/raw/` 下，包含 `poets/`(生平) 与 `poems/`(诗词集)。
- **Features**: 存放在 `data/features/` 下，为基于 SnowNLP、Jieba 计算得出的浮点意象数组。
- **Results**: 存放在 `data/results/` 下，大模型融合后的独立 Json 分析档案。
- 一键汇聚为全局 CSV 报表（用于审查）：
```bash
python scripts/export_csv.py
```
这将在 `data/results/` 里产出 `all_poets_mbti.csv`。

---

## 📄 数据输出规范 (`_profile.json`)

单体诗人的最终交付物示例如下，各个系统可以直接反序列化此结构。

| 字段 | 类型 | 说明 |
| :--- | :--- | :--- |
| `poet_id` | String | 唯一英文/拼音标识符（如 `libai`） |
| `name` | String | 诗人中文字符串 |
| `mbti.type` | String | 16种 MBTI 类型缩写（如 `ENFP`） |
| `mbti.scores` | Object | `E_I`, `N_S`, `F_T`, `P_J` 特征量级绝对分（0-100制） |
| `mbti.explanation`| String | 大模型的判定逻辑辩白（可对用户展示） |
| `persona.title` | String | 比如：“大唐头号社交悍匪”，自带传播网感属性的头衔 |
| `persona.signature`| String | 与它特质最为贴合的一句经典诗词 |
