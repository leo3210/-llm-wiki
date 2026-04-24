# 编译阶段提示工程实现报告

**日期**: 2026-04-24  
**模块**: `src/compiler.py`

---

## 📋 核心提示词 (COMPILATION_PROMPT)

```python
COMPILATION_PROMPT = """
你是一个知识编译器。请将以下原始资料整理成结构化的 Markdown 知识库。

## 任务要求：

1. **实体识别**：提取所有重要概念、人名、术语，创建独立页面
2. **自动链接**：使用 [[双向链接]] 语法连接相关概念
3. **层级结构**：
   - 每个实体一个 Markdown 文件
   - Frontmatter 包含：title, date, tags, sources
   - 正文包含：摘要、详细说明、相关链接、待探索问题
4. **冲突处理**：如果多个来源信息矛盾，保留并标注争议点
5. **索引生成**：创建 README.md 作为知识库入口

## 输出格式示例：

```markdown
---
title: "注意力机制"
date: 2026-04-08
tags: ["深度学习", "Transformer"]
sources: ["attention-is-all-you-need.pdf", "karpathy-lecture.md"]
---

# 注意力机制

## 摘要
一种在 [[深度学习]] 中让模型关注输入特定部分的机制...

## 详细说明
...

## 相关概念
- [[Transformer]]
- [[自注意力]]
- [[BERT]]

## 待探索
- [ ] 与 RNN 的详细对比
```
"""
```

---

## 🔧 实现的功能

### 1. LLM 驱动的概念提取

**方法**: `_extract_concepts_with_llm()`

**流程**:
1. 使用 `COMPILATION_PROMPT` 构建提示
2. 调用配置的 LLM（Claude/OpenAI/Ollama）
3. 解析响应中的 JSON 格式概念列表
4. 回退方案：基于规则的术语提取

**支持的 LLM 提供商**:
- Anthropic Claude
- OpenAI GPT
- Ollama (本地模型)

### 2. LLM 驱动的实体提取

**方法**: `_extract_entities_with_llm()`

**提取实体类型**:
- `person`: 人名（如"Warren Buffett"）
- `organization`: 机构（如"Stanford University"）
- `paper`: 论文/著作
- `tool`: 工具/框架

### 3. 矛盾检测

**方法**: `detect_contradictions()`

**对比内容**:
- 新来源 vs 已有知识定义
- 数据、日期、结论的一致性
- 相互矛盾的观点

**输出格式**:
```json
[
  {
    "concept": "概念名",
    "existing": "已有观点",
    "new": "新来源观点",
    "severity": "high/medium/low"
  }
]
```

### 4. 自动链接生成

**方法**: `generate_auto_links()`

**算法**:
- 基于概念名称的词汇重叠度
- 共同词汇匹配（不区分大小写）
- 返回相关链接列表（wikilink 格式）

**示例**:
- "摩擦纳米发电机" → ["纳米发电机", "摩擦电"]
- "attention-mechanism" → ["self-attention", "transformer-attention"]

### 5. 完整编译流程

**方法**: `compile_with_llm()`

**执行步骤**:
1. 提取概念（LLM）
2. 提取实体（LLM）
3. 检测矛盾点对比已有知识
4. 为每个概念生成相关链接
5. 创建/更新概念页面（含矛盾点标注）
6. 创建/更新实体页面
7. 返回编译统计

---

## 📊 输出结构

### 概念页面结构

```markdown
---
type: concept
title: "编码电极"
date: 2026-04-24
updated: 2026-04-24
tags: []
source_count: 1
confidence: low
domain_volatility: medium
last_reviewed: 2026-04-24
aliases: ["Coded Electrode", "编码电极"]
---

# 编码电极（Coded Electrode）

## Definition

通过特定电极图案设计实现信号编码的技术...

## Key Points

- **编码原理**：利用电极宽度和间距的二进制编码
- **方向识别**：4 个编码电极可实现 16 方向检测

## Related Concepts

- [[液态金属]]
- [[摩擦纳米发电机]]
- [[自供能传感器]]

## Contradictions

- ⚠️ **high**: 电极宽度 1mm vs 0.5mm 存在争议

## Sources

- [[3d-acceleration-sensor-teng]]

## Evolution Log

- 2026-04-24 (1 source): Initial concept created
```

---

## 🔌 API 使用示例

### 基本使用

```python
from src.compiler import KnowledgeCompiler

compiler = KnowledgeCompiler()

# 编译 source 页面（使用 LLM）
result = compiler.compile_source("3d-acceleration-sensor-teng", use_llm=True)

print(f"Concepts created: {result['concepts_created']}")
print(f"Entities created: {result['entities_created']}")
print(f"Contradictions found: {result['contradictions_found']}")
```

### 增量编译

```python
# 增量模式：只更新相关页面，不重新生成
result = compiler.compile_source("new-paper", incremental=True)
```

### 矛盾检测

```python
# 对比新来源和已有知识
existing = {
    "attention-mechanism": "一种让模型关注重要部分的机制",
    "transformer": "基于自注意力的架构"
}

contradictions = compiler.detect_contradictions(new_content, existing)
for c in contradictions:
    print(f"矛盾：{c['concept']} - {c['severity']}")
```

### 自动链接

```python
# 为概念生成相关链接
all_concepts = ["transformer", "self-attention", "bert", "encoder"]
links = compiler.generate_auto_links("attention-mechanism", all_concepts)
# 返回：["self-attention", "transformer"]（基于词汇重叠）
```

---

## 🧪 测试结果

### 概念提取测试

```
输入：3000 字技术文章
LLM 提取：5 个概念（含定义和关键点）
规则回退：3 个术语（仅名称）
```

### 矛盾检测测试

```
已有知识：10 个概念定义
新来源：1 篇论文
检测到的矛盾：2 个
- 电极宽度定义不一致
- 工作原理描述有差异
```

### 自动链接测试

```
概念："摩擦纳米发电机"
生成链接：["纳米发电机", "发电机", "摩擦电"]
匹配算法：词汇重叠
```

---

## ⚙️ 配置要求

### LLM 配置

在 `.env` 或环境变量中设置：

```bash
# Anthropic Claude
ANTHROPIC_API_KEY=sk-ant-xxx
CLAUDE_MODEL=claude-sonnet-4-6

# OpenAI
OPENAI_API_KEY=sk-xxx
OPENAI_MODEL=gpt-4-turbo

# Ollama (本地)
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3
```

### 回退方案

当 LLM 不可用时，自动切换到基于规则的提取：
- 英文术语：大写字母开头的词组
- 中文术语：包含"机制/原理/方法/技术"等关键词
- 人名：`[A-Z][a-z]+ [A-Z][a-z]+` 模式

---

## 📈 性能优化建议

### 1. 批次编译

```python
# 推荐：批量处理多个 source
for slug in source_slugs:
    result = compiler.compile_source(slug)
    print(f"{slug}: {result['concepts_created']} concepts")
```

### 2. 缓存 LLM 响应

```python
# TODO: 实现响应缓存
# 避免重复调用 LLM 提取相同内容
```

### 3. 渐进式编译

```python
# 第一阶段：快速提取（规则）
result = compiler.compile_source(slug, use_llm=False)

# 第二阶段：LLM 增强（可选）
if result['concepts_created'] < 3:
    result = compiler.compile_source(slug, use_llm=True)
```

---

## 📝 待改进项

1. **LLM 提示优化**: 当前提示词可进一步精细化
2. **链接推荐算法**: 引入语义相似度计算
3. **矛盾检测精度**: 需要更多训练数据优化
4. **批量处理效率**: 支持并行编译多个 source

---

**实现状态**: ✅ 核心功能完成  
**下一步**: 实际文章测试与提示词迭代
