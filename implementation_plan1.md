# 诗人 MBTI 性格图谱引擎 — 实施计划

> **项目代号**: poem_select_mbti
> **目标**: 构建中国古代诗人/词人 MBTI 性格图谱数据集，为下游"诗词人格测试"产品提供数据基础
> **工期**: 4 周冲刺

---

## 一、关键决策回顾

| 决策项 | 选择 | 说明 |
|---|---|---|
| 分析方案 | **混合方案（NLP 特征提取 + LLM 最终判定）** | NLP 提取情感/意象/风格等结构化特征 → 喂给 LLM 做 MBTI 判定 |
| 存储格式 | **纯文件（JSON + CSV）** | Git 可管理，无运维成本 |
| 分层策略 | **T1(~50) + T2(~150) + T3(300+)** | 金字塔结构，深浅结合 |
| 降级策略 | **生平不足时自动降级为纯作品分析** | 保证长尾诗人也有 MBTI 输出 |

---

## 二、四周行动路线图

### 📅 第 1 周：基础设施与验证（破冰）

> **目标**: 项目骨架搭建完毕，爬虫跑通 1 个数据源，手工验证 5 位诗人的分析流程

- [ ] **Day 1 — 项目初始化**
  - [ ] 创建项目目录结构（参照架构文档）
  - [ ] 初始化 `requirements.txt`（scrapy, beautifulsoup4, requests, jieba, snownlp, openai/anthropic SDK）
  - [ ] 配置 `config/settings.py`（API Key 占位、爬取间隔、User-Agent 等）
  - [ ] 编写 `tier_config.json` — 整理 Tier 1 核心诗人名单（~50 位）

- [ ] **Day 2-3 — 爬虫开发（古诗文网）**
  - [ ] 调研古诗文网（gushiwen.cn）页面结构，确认可爬取字段
  - [ ] 开发 `scrapers/base.py` — 爬虫基类（请求封装、反爬策略、延迟控制）
  - [ ] 开发 `scrapers/gushiwen.py` — 实现以下采集：
    - 诗人列表页 → 诗人 ID + 姓名 + 朝代
    - 诗人详情页 → 生平简介 / 详细传记
    - 诗人作品页 → 全部作品（标题 + 正文 + 注释）
  - [ ] 输出格式定义：`raw/poets/{poet_id}.json` + `raw/poems/{poet_id}_poems.json`

- [ ] **Day 4 — 数据清洗 & 验证**
  - [ ] 试跑爬虫，采集 5 位 Tier 1 诗人（李白/杜甫/苏轼/李清照/陶渊明）
  - [ ] 检查数据完整性：作品数量、生平长度、字段缺失情况
  - [ ] 编写简单的数据校验脚本 `scripts/validate_data.py`

- [ ] **Day 5 — NLP 管线原型**
  - [ ] 开发 `nlp/sentiment.py` — 基于 SnowNLP 的诗词情感分析（正面/负面/中性分布）
  - [ ] 开发 `nlp/imagery.py` — 初版意象词典（月/酒/剑/花/山水/离别等 50+ 核心意象）
  - [ ] 对 5 位诗人的作品跑一遍特征提取，检查输出是否合理

#### ✅ 第 1 周验收标准
- 爬虫能稳定采集古诗文网数据，5 位诗人数据完整
- NLP 管线能输出情感分布 + 意象频率
- 项目目录结构完整，代码可运行

---

### 📅 第 2 周：核心骨架搭建

> **目标**: 全量爬取完成，NLP 特征管线完善，LLM Prompt 初版调通

- [ ] **Day 6-7 — 全量爬取**
  - [ ] 扩展爬虫：采集全部 Tier 1 诗人（~50 位）完整数据
  - [ ] 采集 Tier 2 诗人（~150 位）代表作 + 生平简介
  - [ ] 采集 Tier 3 诗人（300+ 位）代表作 + 一句话简介
  - [ ] （可选）补充第二数据源 `scrapers/zhonghuashici.py` 用于交叉验证

- [ ] **Day 8 — NLP 特征管线完善**
  - [ ] 开发 `nlp/style.py` — 风格分析维度：
    - 豪放 vs 婉约指数
    - 用典密度
    - 叙事 vs 抒情比例
    - 意象多样性
  - [ ] 开发 `nlp/feature_pipeline.py` — 统一管线，批量处理所有诗人
  - [ ] 定义特征输出 Schema：`features/{poet_id}_features.json`

- [ ] **Day 9 — MBTI 维度映射设计**
  - [ ] 设计 NLP 特征 → MBTI 四维度的映射规则文档：
    - **E/I（外向/内向）**: 社交意象频率、群体/独处场景比、生平交游记录
    - **S/N（感觉/直觉）**: 具象意象 vs 抽象意象比、写实 vs 浪漫风格
    - **T/F（思维/情感）**: 理性论述占比 vs 情感抒发占比、情感极性强度
    - **J/P（判断/感知）**: 结构化程度、用典规范度、生平中的规划性 vs 随性行为
  - [ ] 将映射规则编码为 `nlp/mbti_mapping.py`

- [ ] **Day 10 — LLM Prompt 初版**
  - [ ] 开发 `analyzer/llm_client.py` — LLM API 封装（支持 Claude / GPT-4 切换）
  - [ ] 编写 `analyzer/prompts/mbti_judge.txt` — MBTI 判定 Prompt 初版：
    - 输入：NLP 特征摘要 + 代表作（5-10首）+ 生平简介
    - 输出：MBTI 类型 + 四维度得分（0-100）+ 每个维度的判定理由
  - [ ] 用 5 位标杆诗人测试 Prompt，对比输出与常识预期

#### ✅ 第 2 周验收标准
- 全部 Tier 1/2/3 诗人数据采集完毕
- NLP 特征管线可批量处理，输出格式统一
- LLM Prompt 在 5 位标杆诗人上输出合理的 MBTI 结果

---

### 📅 第 3 周：血肉填充与联调

> **目标**: 完整管线联调跑通，Prompt 迭代优化，生成全部诗人的 MBTI 初版结果

- [ ] **Day 11-12 — Prompt 迭代优化**
  - [ ] 扩大测试集到 20 位诗人（覆盖各朝代、各风格）
  - [ ] 记录 Prompt 输出的偏差模式（例如：是否所有诗人都偏 INFP？）
  - [ ] 迭代 Prompt：
    - 增加"对比锚点"（明确告诉 LLM：李白和杜甫应该有显著差异）
    - 加入 few-shot 示例
    - 调整输入格式（特征权重 vs 原文引用的比例）
  - [ ] 编写 `analyzer/prompts/label_gen.txt` — 人格标签生成 Prompt：
    - 输入：MBTI 类型 + 诗人信息
    - 输出：人格标题（如"摆烂自由人·李白型"）+ 人格描述 + 代表诗句 + 现代翻译

- [ ] **Day 13 — 降级逻辑实现**
  - [ ] 在 `analyzer/mbti_engine.py` 中实现分层分析逻辑：
    - Tier 1：NLP 特征 + 生平行为 + 完整作品 → LLM 深度分析
    - Tier 2：NLP 特征 + 生平简介 + 代表作 → LLM 标准分析
    - Tier 3：NLP 特征 + 代表作 → LLM 轻量分析（无生平或生平极少时自动降级）
  - [ ] 实现批量分析脚本 `scripts/run_analysis.py`

- [ ] **Day 14 — 全量管线联调**
  - [ ] 端到端跑通：`爬取数据 → NLP 特征提取 → LLM MBTI 判定 → 结构化输出`
  - [ ] 先跑 Tier 1（~50 位），检查结果质量
  - [ ] 再跑 Tier 2（~150 位），抽检 10% 结果
  - [ ] 最后跑 Tier 3（300+ 位），抽检 5% 结果

- [ ] **Day 15 — 结果格式定义 & 输出**
  - [ ] 定义最终输出 Schema `results/{poet_id}_profile.json`：
    ```json
    {
      "poet_id": "libai",
      "name": "李白",
      "dynasty": "唐",
      "tier": 1,
      "mbti": {
        "type": "ENFP",
        "scores": { "E": 82, "N": 91, "F": 68, "P": 88 },
        "confidence": "high",
        "analysis_tracks": ["nlp", "biography"]
      },
      "persona": {
        "title": "摆烂自由人",
        "description": "人生信条：能不卷就不卷...",
        "signature_poem": "人生得意须尽欢，莫使金樽空对月",
        "modern_translation": "能开心就开心，别内耗"
      },
      "evidence": {
        "key_poems": [...],
        "key_events": [...],
        "nlp_features_summary": {...}
      }
    }
    ```
  - [ ] 开发 `scripts/export_csv.py` — 导出汇总 CSV（诗人 + MBTI + 标签，一行一人）

#### ✅ 第 3 周验收标准
- 全部 500+ 诗人跑完 MBTI 分析
- 输出 JSON + CSV 格式完整
- Tier 1 诗人的 MBTI 结果经过人工抽检，合理率 > 80%

---

### 📅 第 4 周：校验、修正与冷启动

> **目标**: 数据质量收尾，输出可直接供下游产品使用的最终数据集

- [ ] **Day 16-17 — 人工校验 Tier 1**
  - [ ] 逐一审核 50 位核心诗人的 MBTI 判定：
    - MBTI 类型是否符合历史共识/直觉？
    - 四维度得分是否合理？
    - 人格标签是否有趣且准确？
    - 代表诗句选取是否恰当？
  - [ ] 对不合理的结果，手动调整输入后重新跑 LLM
  - [ ] 记录校验日志 `data/review_log.json`

- [ ] **Day 18 — MBTI 分布分析 & 平衡性检查**
  - [ ] 统计全部诗人的 MBTI 分布：
    - 是否某个类型过于集中？（如：80% 都是 INFP → Prompt 有偏差）
    - 各朝代分布是否合理？
  - [ ] 如发现系统性偏差，回溯调整 Prompt 或 NLP 映射规则
  - [ ] 输出分布分析报告 `data/distribution_report.json`

- [ ] **Day 19 — 数据集打包 & 文档**
  - [ ] 最终数据集整理：
    - `data/results/` — 全部诗人 JSON 档案
    - `data/results/all_poets_mbti.csv` — 汇总 CSV
    - `data/results/mbti_distribution.json` — 分布统计
  - [ ] 编写 `README.md` — 项目说明、数据字段文档、使用方法
  - [ ] 编写数据质量报告：覆盖率、完整率、人工校验通过率

- [ ] **Day 20 — 下游对接准备**
  - [ ] 验证数据格式能否直接供"诗词人格测试"产品使用：
    - 人格标签是否够有趣、够"有梗"？
    - 代表诗句 + 现代翻译是否到位？
    - 搞笑补刀文案（结果页需要）是否可以从数据中衍生？
  - [ ] 整理"诗人 → 测试题选项"的初步映射思路文档
  - [ ] 项目归档，打 tag v1.0

#### ✅ 第 4 周验收标准
- Tier 1 人工校验通过率 ≥ 85%
- MBTI 16 种类型中至少覆盖 12 种（分布不过度集中）
- 数据集文档完整，下游产品可直接使用
- `README.md` 写完，项目可交付

---

## 三、风险识别与缓解

| 风险 | 影响 | 缓解措施 |
|---|---|---|
| 🔴 古诗文网反爬严格 | 数据采集受阻 | 设置合理延迟（2-5s）、轮换 UA、准备备用数据源。最坏情况：使用已有开源诗词数据集（如 chinese-poetry GitHub 库） |
| 🔴 LLM 输出 MBTI 分布严重偏斜 | 所有人都是 INFP | 在 Prompt 中加入对比锚点和分布约束；分批处理时注入多样性指令 |
| 🟡 意象词典覆盖不全 | NLP 特征质量下降 | 迭代扩充，可让 LLM 辅助生成意象词典 |
| 🟡 诗词古文情感分析不准 | SnowNLP 主要针对现代文 | 用作参考特征而非决定性因素，LLM 做最终判定时可自行理解古文 |
| 🟢 API 费用超预算 | 成本增加 | 使用更便宜的模型（Claude Haiku / GPT-4o-mini）做 Tier 3 分析 |

---

## 四、最终交付物清单

| 交付物 | 格式 | 说明 |
|---|---|---|
| 诗人性格档案 | `results/{poet_id}_profile.json` | 每位诗人一个文件，包含完整 MBTI 分析 |
| 汇总数据集 | `results/all_poets_mbti.csv` | 所有诗人的 MBTI 类型 + 标签，一行一人 |
| 分布统计 | `results/mbti_distribution.json` | 16 种 MBTI 类型的分布统计 |
| NLP 特征数据 | `features/{poet_id}_features.json` | 中间产物，可供研究使用 |
| 原始数据 | `raw/poets/*.json` + `raw/poems/*.json` | 爬取的原始数据 |
| 项目文档 | `README.md` | 使用说明、数据字段文档 |
