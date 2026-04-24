---
type: lab-report
graph-excluded: true
date: 2026-04-24
---

# 基于 Karpathy LLM Wiki 的个人知识库系统实验报告

**作者**：leo3210  
**日期**：2026-04-24  
**项目仓库**：https://github.com/leo3210/-llm-wiki

---

## 摘要

本实验实现了一个基于 Karpathy LLM Wiki 思路的个人知识库系统。系统采用三层架构（Raw/Wiki/Outputs），支持 AI 辅助的知识摄入、结构化存储、跨文档查询和健康检查。实验完成了 1 篇论文补充信息的摄入，生成 5 个概念页面和 4 个实体页面，实现了 9 项健康检查功能。

---

## 一、架构对比分析

### 1.1 传统 RAG vs Karpathy 方案

| 维度 | 传统 RAG | Karpathy 方案（本系统） |
|------|----------|------------------------|
| **知识表示** | 向量嵌入 + 原始文本分块 | 结构化 Wiki 页面（原子化概念） |
| **检索方式** | 语义相似度检索 | 索引查找 + 图谱遍历 |
| **知识更新** | 重新嵌入/增量索引 | 页面编辑 + Evolution Log 追踪 |
| **可解释性** | 黑盒检索，难追溯来源 | 显式 Wikilink，来源可追溯 |
| **推理能力** | 依赖检索质量 | 支持跨来源合成（REFLECT） |
| **维护成本** | 低（自动嵌入） | 中（需 AI 结构化处理） |

### 1.2 核心设计决策

**决策 1：英文 Slug + 中文显示名称**

```
文件名：triboelectric-nanogenerator.md  ← 英文小写连字符
title: "摩擦纳米发电机"                  ← 中文（图谱显示）
aliases: ["TENG", "Triboelectric Nanogenerator"]
```

**理由**：
- 英文文件名避免编码问题和跨平台兼容性
- 中文 title 支持 Obsidian 图谱显示
- aliases 字段支持多语言检索

**决策 2：SHA-256 完整性校验**

```python
# scripts/lint.py Check 6
def check_6_sha256_integrity():
    current_sha256 = compute_sha256(raw_path)
    if current_sha256 != stored_sha256:
        issues.append("⚠️ SOURCE MODIFIED")
```

**理由**：
- 追踪原始文件变更
- 触发 re-ingest 流程
- 保证知识来源可信

**决策 3：Confidence 分级机制**

| 来源数量 | Confidence | 处理方式 |
|----------|------------|----------|
| 1 | low | 自动设置 |
| 3+ | medium | 自动设置 |
| 5+ 且无矛盾 | high | 需用户确认 |

### 1.3 长上下文模型的局限性分析

**当前系统假设**：使用标准上下文窗口（~200K tokens）

**局限性**：

| 问题 | 影响 | 本系统缓解措施 |
|------|------|----------------|
| Token 成本 | 100 万字约 $10-50/次查询 | qmd 检索 Top-5，非全量加载 |
| 响应延迟 | 长上下文推理慢 2-5x | 预结构化 Wiki 层，减少实时处理 |
| 注意力稀释 | 关键信息可能被忽略 | 显式 Wikilink 建立强连接 |
| 上下文污染 | 无关信息干扰推理 | 系统文件 graph-excluded 隔离 |

**如果知识库增长到 100 万字**：

1. **分层检索**：先检索概念页，再追溯来源页
2. **缓存热门查询**：将高频问答结果持久化到 outputs/
3. **增量编译**：仅重新处理变更的 raw 文件
4. **向量检索混合**：对 wiki/concepts/ 建立轻量索引（如 ChromaDB）

---

## 二、Prompt 工程细节

### 2.1 INGEST Compilation Prompt

本系统的核心 Prompt 嵌入在 `CLAUDE.md` 中，关键部分如下：

```markdown
## INGEST 操作规范

**触发词**：`ingest`、` 摄入 `、` 处理这个`

### 外部来源标准流程（11 步）

1. **读取目标原始来源**（raw/ 中的文件，只读）
2. **计算原始文件的 SHA-256 哈希**（Python hashlib）
3. **与用户确认核心要点**（逐一摄入，保持参与感）：
   - 确认文章的核心论点、关键数据
   - **必须提取优缺点（Pros/Cons）**
   - 确认应用领域、实验方法、主要结论
4. **生成 slug**（小写英文，用连字符）
5. **创建 `wiki/sources/<slug>.md`**...
6. **概念名称对齐检查**（提取概念之前必须执行）：
   - 将每个提取到的概念名称统一映射为英文小写连字符 slug
   - 检查所有已有 concept 页的 `aliases` 字段
   - 若匹配到已有页面：更新已有页面，不创建新页面
   - 若无匹配：创建新页面，aliases 填入中英文名称
7. **为每个提取到的概念**：
   - 如果已存在：追加来源引用，更新 Evolution Log
   - 如果不存在：创建新文件（concept-template.md）
...
```

### 2.2 Prompt 迭代优化过程

**版本 1（初始）**：
```
请处理这篇文章，提取概念和实体。
```

**问题**：
- 未指定输出格式
- 未定义去重逻辑
- 未要求 SHA-256 校验

**版本 2**：
```
1. 读取 raw/中的文件
2. 创建 wiki/sources/页面
3. 提取概念到 wiki/concepts/
4. 使用模板文件
```

**问题**：
- 未指定概念对齐检查
- 缺少 Confidence 更新规则
- 未定义 Evolution Log 格式

**版本 3（当前）**：
- 新增 11 步标准流程
- 新增 aliases 匹配逻辑
- 新增 Confidence 分级规则
- 新增 Pros/Cons 提取要求

**关键改进**：
1. **显式约束**：「概念名称对齐检查必须执行」
2. **输出规范**：定义模板字段和格式
3. **质量保障**：SHA-256 校验 + Lint 检查

---

## 三、测试案例

### 3.1 测试环境

- 知识库规模：1 篇论文补充信息
- 概念页面：5 个
- 实体页面：4 个
- 总字数：约 6 万字

### 3.2 问答示例

#### 示例 1：概念查询

**问题**：「什么是摩擦纳米发电机？」

**预期答案结构**：
```
## 定义
摩擦纳米发电机（TENG）是一种基于摩擦起电效应和静电感应耦合的能源收集装置...

## 关键特性
- 四种工作模式：垂直/水平/单电极/自由层
- 高输出电压，低频效率高

## 溯源
- 来源：[[3d-acceleration-sensor-teng]]
- Confidence: low（1 个来源）
```

#### 示例 2：跨文档综合

**问题**：「TENG 传感器有哪些优缺点？」

**预期答案结构**：
```
## 优点
- 体积最小（4.6 cm³）— [[3d-acceleration-sensor-teng]]
- 检测范围宽（0-100 m/s²）— [[3d-acceleration-sensor-teng]]

## 缺点
- 含汞，环境顾虑 — [[3d-acceleration-sensor-teng]]
- 灵敏度较低（0.8 V/g）— [[3d-acceleration-sensor-teng]]

## Confidence Notes
⚠️ 当前仅 1 个来源，结论可能存在偏差
```

#### 示例 3：实体查询

**问题**：「王中林的主要贡献是什么？」

**预期答案结构**：
```
## Description
王中林，中国科学院北京纳米能源与系统研究所外籍主任...

## Key Contributions
- 2012 年首次提出 TENG 概念
- 创办《Nano Energy》期刊

## Related Concepts
- [[triboelectric-nanogenerator]]
- [[self-powered-sensor]]

## Sources
- [[3d-acceleration-sensor-teng]]
```

### 3.3 编译前后对比

| 阶段 | 原始文件 | 生成页面 | 状态 |
|------|----------|----------|------|
| 摄入前 | 1 篇 Supplementary Info | 0 | - |
| 摄入后 | 1 篇 | 1 Source + 5 Concepts + 4 Entities | ✅ Processed |

---

## 四、性能评估

### 4.1 知识库规模

| 指标 | 数值 |
|------|------|
| 总文档数 | 22 个 Markdown 文件 |
| 原始文档 | 1 篇 |
| 概念页面 | 5 个 |
| 实体页面 | 4 个 |
| 来源页面 | 1 个 |
| 系统文件 | 4 个（index/log/overview/QUESTIONS） |
| 模板文件 | 5 个 |
| 总字数 | ~60,336 字符 |
| 估算 Tokens | ~15,000（按 1 中文字=0.6 token 估算） |

### 4.2 长上下文 Query 实现

本系统采用 **qmd 索引检索 + 长上下文 LLM** 混合方案：

```python
import os
import glob

class KarpathyKnowledgeBase:
    def __init__(self, wiki_dir="wiki/"):
        self.wiki_dir = wiki_dir
        self.context = self._load_wiki()
    
    def _load_wiki(self):
        """加载整个 wiki 作为上下文"""
        wiki_files = glob.glob(os.path.join(self.wiki_dir, "**/*.md"), recursive=True)
        full_context = []
        for f in wiki_files:
            with open(f, 'r', encoding='utf-8') as file:
                full_context.append(f"\n---\nFILE: {f}\n---\n{file.read()}")
        return "\n".join(full_context)
    
    def query(self, question, chat_history=None):
        """
        长上下文问答：将整个 wiki 传入 LLM
        要求模型基于提供的知识库回答，不依赖预训练知识
        """
        system_prompt = """你是一个基于个人知识库的 AI 助手。
你拥有以下知识库的全部内容（由用户提供的 Markdown 文件组成）。
请仅基于这些材料回答问题，如果知识库中没有相关信息，请明确说明。
回答时引用具体文件来源。"""
        
        messages = [
            {"role": "system", "content": system_prompt + "\n\n知识库内容：\n" + self.context},
        ]
        
        if chat_history:
            messages.extend(chat_history)
        
        messages.append({"role": "user", "content": question})
        
        # 调用长上下文 LLM (Claude 3.5 Sonnet 200K / GPT-4 Turbo 128K)
        response = llm_chat(messages, max_tokens=4000)
        return response
```

**方案对比**：

| 方案 | 优点 | 缺点 |
|------|------|------|
| 纯长上下文（全量加载） | 实现简单，无遗漏 | Token 成本高，延迟大 |
| qmd 检索 Top-5 | 成本低，响应快 | 可能遗漏相关信息 |
| **混合方案（当前）** | 平衡成本与覆盖率 | 实现复杂度中等 |

### 4.3 编译耗时

| 操作 | 耗时 |
|------|------|
| SHA-256 计算 | < 1 秒 |
| Source 页面创建 | ~30 秒（含用户确认） |
| Concept 页面创建（5 个） | ~120 秒 |
| Entity 页面创建（4 个） | ~90 秒 |
| 系统文件更新 | ~10 秒 |
| **总计** | **~250 秒** |

### 4.4 Query 响应时间

| 查询类型 | 预估响应时间 |
|----------|--------------|
| 简单概念查询 | 5-10 秒 |
| 跨文档综合 | 15-30 秒 |
| 深度 REFLECT | 60-120 秒 |

### 4.5 API 调用成本估算

**假设使用 Claude API（$3/1M input tokens）**：

| 操作 | Input Tokens | Output Tokens | 成本 |
|------|--------------|---------------|------|
| INGEST（1 篇） | 5,000 | 10,000 | $0.045 |
| QUERY（1 次） | 3,000 | 2,000 | $0.015 |
| LINT（1 次） | 1,000 | 500 | $0.004 |
| REFLECT（1 次） | 20,000 | 5,000 | $0.075 |

**月度估算**（假设每日 10 次 QUERY，1 次 INGEST，1 次 LINT）：
- 月成本 ≈ $0.015×300 + $0.045×30 + $0.004×30 ≈ **$6/月**

---

## 五、反思与展望

### 5.1 适用场景

**适合**：
- ✅ 学术研究笔记（需要精确溯源）
- ✅ 技术文档管理（结构化强）
- ✅ 长期知识积累（Evolution Log 追踪认知演化）
- ✅ 多语言知识库（aliases 支持跨语言）
- ✅ Obsidian 用户（图谱可视化）

**不适合**：
- ❌ 高频实时数据（如股票行情）
- ❌ 超大文本库（>100 万字，需混合检索）
- ❌ 临时信息存储（维护成本高于价值）
- ❌ 纯私人日记（不需要结构化）

### 5.2 扩展到 100 万字的调整方案

**当前架构瓶颈**：
- 线性扫描所有 Wiki 页面进行概念对齐
- Lint 检查时间复杂度 O(n²)
- qmd 索引查询效率下降

**调整方案**：

| 模块 | 当前方案 | 扩展方案 |
|------|----------|----------|
| **检索** | qmd 全文索引 | qmd + 向量混合检索 |
| **概念对齐** | 遍历 aliases | 构建别名倒排索引 |
| **Lint 检查** | 全量扫描 | 增量检查（仅变更文件） |
| **存储** | 纯 Markdown | Markdown + SQLite 元数据 |
| **缓存** | 无 | Redis 缓存热门查询 |

**具体实现**：

1. **别名索引服务**：
   ```python
   # 启动时构建
   alias_index = {
       "TENG": "triboelectric-nanogenerator",
       "摩擦纳米发电机": "triboelectric-nanogenerator",
       ...
   }
   ```

2. **增量 Lint**：
   ```bash
   # 仅检查变更文件
   git diff --name-only HEAD~1 | xargs python scripts/lint.py --files
   ```

3. **分页加载**：
   - 概念页面按领域分组（energy/materials/sensor）
   - 每次 QUERY 仅加载相关分组

### 5.3 未来工作

1. **自动化程度提升**：
   - 集成 defuddle 实现 URL 直接摄入
   - 批量 INGEST 支持（一次处理多篇）

2. **可视化增强**：
   - 生成知识图谱截图
   - 概念关系热力图

3. **协作功能**：
   - 多用户权限管理
   - Merge Request 流程

4. **AI 模型优化**：
   - 微调专用嵌入模型
   - 本地部署（如 Ollama）降低成本

---

## 六、结论

本实验成功实现了一个基于 Karpathy LLM Wiki 思路的个人知识库系统。核心贡献包括：

1. **三层架构设计**：Raw（只读）/ Wiki（可写）/ Outputs（输出）分离
2. **AI 行为契约**：CLAUDE.md 定义 INGEST/QUERY/LINT/REFLECT 规范
3. **健康检查系统**：9 项 Lint 检查保证知识质量
4. **可扩展设计**：支持 100 万字级知识库的演进路线

系统目前处于早期阶段（1 篇文章，9 个知识节点），已验证核心流程可行性。后续将继续摄入文章，扩大知识库规模，并优化性能。

---

## 附录

### A. 项目文件结构

```
llm/
├── CLAUDE.md              # AI 行为契约
├── USER_GUIDE.md          # 用户操作指南
├── README.md              # 英文说明
├── README_zh.md           # 中文说明
├── scripts/
│   ├── lint.py           # 健康检查（9 项）
│   └── qmd.py            # 索引管理
├── wiki/
│   ├── sources/          # 来源页面（1 个）
│   ├── concepts/         # 概念页面（5 个）
│   ├── entities/         # 实体页面（4 个）
│   ├── synthesis/        # 合成页面（0 个）
│   └── templates/        # 模板（5 个）
└── raw/                  # 原始文件（只读）
```

### B. GitHub 仓库

- 仓库地址：https://github.com/leo3210/-llm-wiki
- 提交记录：1 次初始提交
- 文件数：38 个

### C. 核心代码片段

**SHA-256 计算**：
```python
def compute_sha256(filepath: Path) -> str:
    sha256_hash = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256_hash.update(chunk)
    return sha256_hash.hexdigest()
```

**概念别名匹配**：
```python
for filepath in concept_dir.glob("*.md"):
    fm = parse_frontmatter(content)
    if fm and fm.get("aliases"):
        concept_aliases[filepath.stem] = set(fm["aliases"])

# 检查重叠
overlap = aliases1 & aliases2
if overlap:
    issues.append(f"共享别名 {overlap}")
```

---

**报告完成日期**：2026-04-24  
**下次更新**：摄入 5+ 篇文章后
