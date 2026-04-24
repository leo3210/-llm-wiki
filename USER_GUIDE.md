# 用户指南 - 个人知识库系统

本文档与 `CLAUDE.md` 配套使用，提供系统操作的用户视角指南。

---

## 快速开始

### 摄入文章

将文章放入 `raw/articles/` 目录，然后发送：

```
ingest 这篇文章
```

或提供 URL：

```
ingest https://example.com/article
```

### 查询知识库

直接提问：

```
根据我的知识库，TENG 的工作原理是什么？
```

### 记录问题

```
我想搞清楚：液态金属传感器的环境风险有哪些？
```

---

## 目录说明

### raw/ （原始来源层）

- `raw/articles/` - 外部文章
- `raw/clippings/` - 剪报/摘录
- `raw/images/` - 图片资源
- `raw/pdfs/` - PDF 文档
- `raw/notes/` - 临时笔记
- `raw/personal/` - 个人写作

**注意**：此目录由用户拥有，Claude 只能读取，绝不修改。

### wiki/ （知识库层）

- `wiki/sources/` - 来源页面（由 raw/ 摄入生成）
- `wiki/concepts/` - 概念页面（原子化知识单元）
- `wiki/entities/` - 实体页面（人/工具/机构/论文）
- `wiki/synthesis/` - 合成页面（跨来源分析）
- `wiki/templates/` - 页面模板

### outputs/ （输出层）

- 查询结果、lint 报告、Gap 分析报告等

---

## 操作命令

### INGEST（摄入）

**触发词**：`ingest`、` 摄入 `、` 处理这个`

**输入方式**：
1. 本地文件：放入 `raw/articles/` 后触发
2. URL 直接输入：自动调用 defuddle 提取

**处理流程**：
1. 计算 SHA-256 哈希（确保来源完整性）
2. 与用户确认核心要点（含优缺点）
3. 生成 slug 并创建 source 页面
4. 概念名称对齐检查（避免重复）
5. 创建/更新 concept 和 entity 页面
6. 更新 index.md 和 log.md
7. 执行 qmd add wiki/ 更新索引

### QUERY（查询）

**触发词**：直接提问，或「根据我的知识库」

**输出格式**：
- 普通问题 → Markdown 正文
- 比较类 → Markdown 表格
- 演示类 → Marp 幻灯片
- 趋势类 → Python matplotlib 代码块
- 清单类 → 结构化 bullet list

**溯源要求**：每个核心结论必须溯源到具体 source 页面

### LINT（健康检查）

**触发词**：`lint`、` 检查 `、` 健康检查`

**检查项**：
1. YAML Frontmatter 合法性
2. Broken Wikilinks
3. Index 一致性
4. Stub 页面
5. 近重复概念名称
6. SHA-256 完整性
7. Stale 页面
8. 跨语言重复
9. Wikilink 格式规范

### REFLECT（综合分析）

**触发词**：`reflect`、`综合分析`、` 发现规律`

**输出**：
- 跨来源模式识别
- 隐性关联发现
- Gap 分析报告

### MERGE（去重）

**触发词**：`merge`、` 去重`

**注意**：绝不自动合并，必须先与用户确认方案。

### ADD-QUESTION（记录问题）

**触发词**：`我想搞清楚 `、`add question`、` 记录一个问题`

**输出**：问题追加到 `wiki/QUESTIONS.md`

---

## 页面模板说明

### Source 页面（来源页）

用于记录外部来源，包含：
- Summary（客观摘要）
- Key Points（关键要点）
- Pros（优势）
- Cons（局限性）
- Concepts Extracted（提取的概念）
- Entities Extracted（提取的实体）

### Concept 页面（概念页）

用于记录原子化知识单元，包含：
- Definition（定义，首行使用「中文名（English Name）」格式）
- Key Points（关键特性）
- My Position（个人立场，标注为个人观点）
- Contradictions（与其他来源的分歧）
- Sources（来源列表，仅 wikilinks）
- Evolution Log（认知演化日志）

### Entity 页面（实体页）

用于记录人、工具、机构、论文，包含：
- Description（描述）
- Key Contributions（主要贡献）
- Related Concepts（相关概念）
- Sources（来源列表）

### Synthesis 页面（合成页）

用于记录跨来源分析，包含：
- Thesis（中心论点）
- Evidence（支持证据）
- Counter-evidence（反向检验结果）
- Synthesis（综合分析）
- Confidence Notes（置信度说明）
- Limitations（局限性）

---

## Obsidian 图谱配置

**让图谱节点显示中文的步骤**：

1. **方法一（推荐）**：安装 Obsidian 插件 **"Frontmatter Title"** 或 **"Various Complements"**
   - 插件会自动读取 frontmatter 中的 `title` 字段作为图谱节点名称

2. **方法二（原生配置）**：
   - 打开 Obsidian 设置 → 外观
   - 关闭「显示文件名」（Show file name）
   - 图谱将使用文件内第一个 H1 标题作为节点名称

3. **图谱过滤**：
   - 打开右侧图谱视图 → 点击设置（齿轮图标）
   - 在「搜索」框中输入：`-graph-excluded:true`
   - 这样系统文件（log.md, index.md 等）不会出现在图谱中

---

## 最佳实践

### 1. 定期运行 LINT

建议每摄入 5-10 篇文章后运行一次 LINT，及时发现断链、Stub 页面等问题。

### 2. 开放问题驱动学习

将好奇的问题记录到 `QUESTIONS.md`，在摄入新文章时系统会自动检查是否能回答这些问题。

### 3. 定期 REFLECT

当知识库积累到 20+ 篇文章后，运行 REFLECT 综合分析，发现隐性关联和知识空白。

### 4. 避免过度碎片化

概念提取时遵循「最小必要」原则，避免为每个术语都创建独立页面。相关概念可合并到同一页面。

---

## 常见问题

### Q: 如何修改已摄入的文章？

A: 修改 `raw/` 中的原始文件后，运行 `lint` 检查会提示 `SOURCE MODIFIED`，此时重新执行 `ingest` 即可。

### Q: 如何删除一个概念？

A: 手动删除 `wiki/concepts/` 中的对应文件，然后运行 `lint` 检查并修复 broken wikilinks。

### Q: 如何导出知识库？

A: 知识库为纯 Markdown 格式，可直接复制 `wiki/` 目录，或使用 Obsidian 的导出功能。

---

## 文档维护

- **CLAUDE.md**：AI 行为契约（AI 读取）
- **USER_GUIDE.md**：用户操作指南（人类读取）

两份文档应保持一致。当 CLAUDE.md 规则更新时，同步更新本文档对应章节。
