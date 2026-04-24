# Karpathy Knowledge Base

基于 Karpathy LLM Wiki 思路构建的个人知识库系统，支持 AI 辅助的知识摄入、编译、查询和健康检查。

## 项目结构

```
karpathy-kb/
├── raw/                          # Stage 1: 原始资料（用户上传）
│   ├── papers/                   # 学术论文
│   ├── notes/                    # 临时笔记
│   └── webclips/                 # 网页剪报
│
├── wiki/                         # Stage 2: 编译后的知识库
│   ├── concepts/                 # 概念实体页面
│   ├── people/                   # 人物页面
│   ├── sources/                  # 来源页面
│   ├── entities/                 # 实体页面
│   ├── synthesis/                # 综合分析页面
│   └── templates/                # 页面模板
│
├── outputs/                      # Stage 3: 输出归档
│   └── sessions/                 # 对话历史
│
├── src/                          # 核心源码
│   ├── __init__.py
│   ├── config.py                 # 配置管理 (LLM API Key 等)
│   ├── ingest.py                 # 文档摄入器
│   ├── compiler.py               # 知识编译器
│   ├── query_engine.py           # 长上下文问答引擎
│   ├── linter.py                 # 健康检查
│   ├── obsidian_compat.py        # Obsidian 兼容性处理
│   └── app.py                    # CLI 入口
│
├── app.py                        # 主程序入口
├── requirements.txt
├── CLAUDE.md                     # AI 行为契约
├── USER_GUIDE.md                 # 用户指南
└── README.md                     # 项目说明
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API Key（可选）

```bash
# Claude API
export ANTHROPIC_API_KEY="sk-..."

# OpenAI API
export OPENAI_API_KEY="sk-..."

# 或使用本地模型（Ollama）
export LLM_PROVIDER="ollama"
```

### 3. 基本命令

```bash
# 查看知识库状态
python app.py status

# 摄入文档
python app.py ingest raw/papers/my-paper.md

# 查询知识库
python app.py query "什么是摩擦纳米发电机？"

# 综合分析
python app.py query --reflect "TENG 技术发展趋势"

# 健康检查
python app.py lint
```

## 核心功能

### Ingest（摄入）

将 `raw/` 目录中的原始文档摄入到 `wiki/sources/`：

- 计算 SHA-256 哈希（完整性校验）
- 生成 slug（英文小写连字符）
- 创建结构化 source 页面
- 提取概念和实体

```bash
python app.py ingest raw/papers/attention-is-all-you-need.md
```

### Query（查询）

支持三种查询模式：

| 模式 | 说明 | 适用场景 |
|------|------|----------|
| `hybrid` | qmd 检索 + 长上下文 | 日常查询（推荐） |
| `full` | 全量加载所有 wiki 文件 | 复杂综合问题 |
| `qmd` | 仅返回相关文件列表 | 快速检索 |

```bash
# 混合模式
python app.py query "TENG 的工作原理"

# 全量模式
python app.py query "总结我的知识库关于 AI 的所有内容" --mode full

# REFLECT 综合分析
python app.py query --reflect "液态金属传感器的发展脉络"
```

### Lint（健康检查）

9 项健康检查：

1. YAML Frontmatter 合法性
2. Broken Wikilinks
3. Index 一致性
4. Stub 页面（正文<100 字）
5. 近重复概念名称（Jaccard>0.7）
6. SHA-256 完整性
7. Stale 页面（超审查阈值）
8. 跨语言重复
9. Wikilink 格式规范

```bash
python app.py lint
```

### Status（状态）

```bash
python app.py status

# 输出示例
=== Knowledge Base Status ===

Raw (Input Layer):
  Papers:     1
  Notes:      0
  Webclips:   0

Wiki (Knowledge Layer):
  Sources:    1
  Concepts:   5
  Entities:   4
  Synthesis:  0

Config:
  LLM Provider: claude
  Query Mode:   hybrid
```

## Python API

```python
from src import KarpathyKnowledgeBase, Ingestor, KnowledgeLinter

# 初始化
kb = KarpathyKnowledgeBase()

# 查询
response = kb.query("什么是 TENG？", mode="hybrid")
print(response)

# REFLECT 综合分析
report = kb.reflect("AI 发展趋势", output_path="outputs/ai-trends.md")

# 摄入文档
ingestor = Ingestor()
result = ingestor.ingest_file("raw/papers/paper.md")

# 健康检查
linter = KnowledgeLinter()
report = linter.run()
```

## Obsidian 兼容

### 图谱中文节点显示

**方法一**：安装 Obsidian 插件 **Frontmatter Title**

**方法二**：原生配置
1. 设置 → 外观 → 关闭「显示文件名」
2. 图谱将使用 H1 标题作为节点名称

**过滤系统文件**：
- 打开图谱视图 → 设置
- 搜索框输入：`-graph-excluded:true`

## 配置选项

| 环境变量 | 说明 | 默认值 |
|----------|------|--------|
| `LLM_PROVIDER` | LLM 提供商（claude/openai/ollama） | claude |
| `ANTHROPIC_API_KEY` | Claude API Key | - |
| `OPENAI_API_KEY` | OpenAI API Key | - |
| `CLAUDE_MODEL` | Claude 模型 | claude-sonnet-4-6 |
| `OPENAI_MODEL` | OpenAI 模型 | gpt-4-turbo |
| `OLLAMA_MODEL` | Ollama 模型 | qwen2.5:32b |
| `QUERY_MODE` | 默认查询模式 | hybrid |
| `STUB_THRESHOLD` | Stub 页面字数阈值 | 100 |

## 架构设计

### 三层架构

```
┌─────────────────────────────────────────────────────────────┐
│ Raw Layer (输入层) - 人类拥有，AI 只读                            │
│ ┌─────────────┬─────────────┬─────────────┐                 │
│ │ papers/     │ notes/      │ webclips/   │                 │
│ └─────────────┴─────────────┴─────────────┘                 │
└─────────────────────────────────────────────────────────────┘
                           ↓ Ingest
┌─────────────────────────────────────────────────────────────┐
│ Wiki Layer (知识层) - AI 可读写                                 │
│ ┌─────────────┬─────────────┬─────────────┬─────────────┐   │
│ │ sources/    │ concepts/   │ entities/   │ synthesis/  │   │
│ └─────────────┴─────────────┴─────────────┴─────────────┘   │
└─────────────────────────────────────────────────────────────┘
                           ↓ Query
┌─────────────────────────────────────────────────────────────┐
│ Outputs Layer (输出层) - 问答结果归档                            │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ sessions/  lint-reports/  reflections/                  │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### 核心模块

| 模块 | 功能 |
|------|------|
| `config.py` | 配置管理（API Keys、目录路径、阈值） |
| `ingest.py` | 文档摄入（SHA-256、slug 生成、source 创建） |
| `compiler.py` | 知识编译（概念提取、实体对齐、Evolution Log） |
| `query_engine.py` | 长上下文查询（hybrid/full/qmd 模式） |
| `linter.py` | 健康检查（9 项检查） |
| `obsidian_compat.py` | Obsidian 兼容（wikilink 验证、图谱配置） |

## 许可证

MIT License

## 致谢

灵感来源于 Andrej Karpathy 的 [LLM Wiki](https://github.com/karpathy/llm-wiki) 项目。
