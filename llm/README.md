# Personal Knowledge Base

基于 Karpathy LLM Wiki 思路构建的个人知识库系统，支持 AI 辅助的知识摄入、查询、综合分析和健康检查。

## 架构设计

```
├── raw/                    # 原始来源层（人类拥有，AI 只读）
│   ├── articles/           # 外部文章
│   ├── clippings/          # 剪报/摘录
│   ├── images/             # 图片资源
│   ├── pdfs/               # PDF 文档
│   ├── notes/              # 临时笔记
│   └── personal/           # 个人写作
│
├── wiki/                   # 知识库层（AI 可读写）
│   ├── sources/            # 来源页面
│   ├── concepts/           # 概念页面
│   ├── entities/           # 实体页面
│   ├── synthesis/          # 合成页面
│   ├── templates/          # 页面模板
│   ├── index.md            # 系统索引
│   ├── log.md              # 操作日志
│   ├── overview.md         # 健康仪表盘
│   └── QUESTIONS.md        # 开放问题
│
├── outputs/                # 输出层（查询结果/lint 报告）
├── scripts/                # 工具脚本
├── CLAUDE.md               # AI 行为契约
├── USER_GUIDE.md           # 用户操作指南
└── README.md               # 项目说明
```

## 核心特性

- **三层架构**：Raw（原始）→ Wiki（知识）→ Outputs（输出）
- **SHA-256 完整性校验**：追踪原始文件变更
- **中英文双语支持**：英文 slug + 中文显示名称
- **Obsidian 图谱兼容**：支持中文节点显示
- **健康检查系统**：9 项 lint 检查保证知识质量

## 快速开始

### 环境要求

- Python 3.8+
- Obsidian（可选，用于可视化浏览）

### 安装

```bash
git clone <repository-url>
cd <repository-directory>
```

### 基本操作

#### 1. 摄入文章

将文章放入 `raw/articles/` 目录，然后让 AI 执行：

```
ingest 这篇文章
```

或提供 URL：

```
ingest https://example.com/article
```

#### 2. 查询知识库

```
根据我的知识库，TENG 的工作原理是什么？
```

#### 3. 健康检查

```
lint
```

#### 4. 综合分析

```
reflect
```

## 操作命令

| 命令 | 触发词 | 说明 |
|------|--------|------|
| **INGEST** | `ingest`、`摄入` | 将原始文章转化为结构化知识 |
| **QUERY** | 直接提问 | 基于知识库合成答案 |
| **LINT** | `lint`、`检查` | 运行 9 项健康检查 |
| **REFLECT** | `reflect`、`综合分析` | 发现跨来源模式和知识空白 |
| **MERGE** | `merge`、`去重` | 合并重复概念 |
| **ADD-QUESTION** | `我想搞清楚` | 记录开放问题 |

## Lint 检查项

1. **YAML Frontmatter 合法性** - 检查 type 和 date 字段
2. **Broken Wikilinks** - 检查断裂的页面引用
3. **Index 一致性** - 验证 index.md 引用存在
4. **Stub 页面** - 检测正文少于 100 字的空壳页面
5. **近重复概念名称** - Jaccard 相似度 > 0.7 的检测
6. **SHA-256 完整性** - 原始文件哈希校验
7. **Stale 页面** - 超过审查阈值的页面
8. **跨语言重复** - URL 相似度和 aliases 重叠检测
9. **Wikilink 格式规范** - 英文小写连字符格式验证

## 页面模板

### Source Template

```markdown
---
type: source
title: "文章标题"
date: 2026-01-01
source_url: https://...
author: 作者
tags: []
raw_file: raw/articles/xxx.md
raw_sha256: abc123...
last_verified: 2026-01-01
language: en
---

## Summary
## Key Points
## Pros
## Cons
## Concepts Extracted
## Entities Extracted
```

### Concept Template

```markdown
---
type: concept
title: "中文名"
date: 2026-01-01
tags: []
source_count: 1
confidence: low
domain_volatility: medium
last_reviewed: 2026-01-01
aliases: ["English Name", "别名"]
---

# 中文名（English Name）

## Definition
## Key Points
## My Position
## Contradictions
## Sources
## Evolution Log
```

## Obsidian 配置

### 让图谱节点显示中文

**方法一**：安装插件 `Frontmatter Title` 或 `Various Complements`

**方法二**：原生配置
1. 打开 Obsidian 设置 → 外观
2. 关闭「显示文件名」（Show file name）
3. 图谱将使用 H1 标题作为节点名称

**过滤系统文件**：
- 打开图谱视图 → 设置
- 搜索框输入：`-graph-excluded:true`

## 文件说明

| 文件 | 用途 |
|------|------|
| `CLAUDE.md` | AI 行为契约（AI 读取） |
| `USER_GUIDE.md` | 用户操作指南（人类读取） |
| `README.md` | 项目说明 |
| `scripts/lint.py` | 健康检查脚本 |
| `scripts/qmd.py` | 索引管理工具 |

## 最佳实践

1. **定期运行 LINT** - 每摄入 5-10 篇文章后检查一次
2. **开放问题驱动学习** - 将好奇的问题记录到 `QUESTIONS.md`
3. **定期 REFLECT** - 积累 20+ 篇文章后运行综合分析
4. **避免过度碎片化** - 相关概念可合并到同一页面

## 许可证

MIT License
