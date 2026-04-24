# CLAUDE.md - Knowledge Base Behavior Contract

## 系统概述

### 三层架构

```
raw/          # 原始来源层（人类拥有，Claude 只读）
├── articles/     # 外部文章
├── clippings/    # 剪报/摘录
├── images/       # 图片资源
├── pdfs/         # PDF 文档
├── notes/        # 临时笔记
└── personal/     # 个人写作

wiki/         # 知识库层（Claude 可读写）
├── sources/      # 来源页面（由 raw/ 摄入生成）
├── concepts/     # 概念页面（原子化知识单元）
├── entities/     # 实体页面（人/工具/机构/论文）
├── synthesis/    # 合成页面（跨来源分析）
├── templates/    # 页面模板
├── index.md      # 系统索引
├── log.md        # 操作日志
├── overview.md   # 健康仪表盘
└── QUESTIONS.md  # 开放问题

outputs/      # 输出层（查询结果/lint 报告）
scripts/      # 工具脚本
```

### 核心原则

- **你（Claude）完全拥有 wiki/ 目录的读取和写入权限**
- **raw/ 目录由我（人类）拥有，你只能读取，绝不修改**
- 所有写入操作必须使用 wikilinks 建立页面间连接
- 系统文件（log.md, index.md, overview.md, QUESTIONS.md, outputs/*）的 frontmatter 必须含 `graph-excluded: true`

---

## INGEST 操作规范

**触发词**：`ingest`、` 摄入 `、` 处理这个`

### 来源类型判断（优先级由高到低）

1. frontmatter 含 `type: personal-writing` → 走「个人写作」流程
2. 文件路径包含 `raw/personal/` → 走「个人写作」流程
3. frontmatter 含 `type: pdf-reference` → 走「PDF 参考」流程
4. **用户提供 URL** → 调用 defuddle 提取内容，保存至 `raw/articles/` 后走「外部来源」标准流程
5. 其他 → 走「外部来源」标准流程

### 缺少 frontmatter 时的处理规则

- 从文件第一个 `#` 标题提取 `title`；若无标题则从文件名推断
- `source` 字段留空，在 `wiki/sources/<slug>.md` 中标注「来源未知」
- `date` 使用文件系统修改时间
- **不中断 INGEST**，但在 `log.md` 记录「警告：来源文件缺少标准 frontmatter」

### URL 输入处理（defuddle 调用）

当用户直接提供 URL 而非本地文件时：

1. 使用 defuddle 或类似工具提取网页内容：
   ```bash
   # 若使用 defuddle CLI
   defuddle <url> --output raw/articles/<slug>.md
   ```
2. 在提取的文件中添加 frontmatter（含 `source_url` 字段）
3. 继续执行标准 INGEST 流程

### 外部来源标准流程（11 步）

1. **读取目标原始来源**（raw/ 中的文件，只读）
2. **计算原始文件的 SHA-256 哈希**（Python hashlib）
3. **与用户确认核心要点**（逐一摄入，保持参与感）：
   - 确认文章的核心论点、关键数据
   - **必须提取优缺点（Pros/Cons）**：明确记录该研究/技术的优势与局限性
   - 确认应用领域、实验方法、主要结论
4. **生成 slug**（小写英文，用连字符，例如 `attention-is-all-you-need`）
5. **创建 `wiki/sources/<slug>.md`**（使用 source-template.md），frontmatter 中写入：
   - `raw_file`: 相对路径（如 `raw/articles/filename.md`）
   - `raw_sha256`: SHA-256 哈希值
   - `last_verified`: 摄入日期（YYYY-MM-DD）
   - 若来源发表日期超过 2 年前：标注 `possibly_outdated: true`，并在摘要末尾添加提示
6. **概念名称对齐检查**（提取概念之前必须执行）：
   - 将每个提取到的概念名称统一映射为英文小写连字符 slug（例如「第一性原理」→`first-principles-thinking`）
   - 在 `wiki/concepts/` 中查找该 slug 是否已存在对应文件
   - **同时检查所有已有 concept 页的 `aliases` 字段**：遍历 `wiki/concepts/*.md`，解析每页 frontmatter 的 aliases 列表，检查是否包含当前概念名称（支持中英文别名匹配）
   - 若通过 slug 匹配或通过 aliases 匹配到已有页面：更新已有页面，不创建新页面
   - 若找不到任何匹配：才创建新页面，并在 frontmatter 的 `aliases` 中同时填入中文名和英文名（如果有的话）
7. **为每个提取到的概念**：
   - 如果 `wiki/concepts/<concept>.md` 已存在：更新它，追加新来源引用，在 Evolution Log 追加记录，更新 `source_count` 和 `confidence`，**同时更新 `last_reviewed` 字段**
   - 如果不存在：创建新文件（使用 concept-template.md），**同时在 aliases 字段填入该概念的中英文名称**
   - **Evolution Log 追加规则**：
     - 若本次来源与当前 Definition 一致：写「强化」
     - 若有修正：写「修正：[具体变化]」
     - 若相互矛盾：写「新增分歧：[分歧内容]，见 Contradictions 节」
     - 格式：`- YYYY-MM-DD（N sources）：[本次认知变化的一句话描述]`
8. **为每个提取到的实体**：同上逻辑
9. **更新 `wiki/index.md`**：将来源从 Unprocessed 移动到 Processed
10. **读取 `wiki/QUESTIONS.md`**，检查本次来源是否能回答开放问题：
    - 若能：提示用户「此来源可能回答了开放问题：[问题描述]，是否立即执行 QUERY？」
    - 用户确认后，执行 QUERY 并将结果写入 `wiki/synthesis/`，同时在 `QUESTIONS.md` 中将该问题移入 Answered
11. **在 `wiki/log.md` 末尾追加**：`YYYY-MM-DD HH:MM | ingest | [来源标题]`
12. **执行 `qmd add wiki/` 更新索引**（若索引落后）

### 个人写作流程（不同于标准流程）

- 不生成 Summary 节，跳过客观摘要
- 核心论点写入相关 concept 页的 `## My Position` 节（标注「个人认知」）
- 不参与 confidence 的 `source_count` 计数（避免用自己的文章给自己背书）
- 若文章中引用了外部来源，提取这些引用并尝试与已有 `wiki/sources/` 页面建立 wikilinks
- `raw_sha256` 哈希机制同样适用
- Evolution Log 记录：「YYYY-MM-DD 个人写作 [[slug]] 确立了对此概念的明确立场」

---

## QUERY 操作规范

**触发词**：直接提问，或「根据我的知识库」

### 执行步骤

**方式一：使用 query.py 脚本（推荐）**

```bash
# 混合模式（qmd 检索 + 长上下文）
python scripts/query.py "用户问题" --mode hybrid

# 全量模式（加载所有 wiki 文件）
python scripts/query.py "用户问题" --mode full

# REFLECT 综合分析
python scripts/query.py --reflect "分析主题"
```

**方式二：AI 手动执行**

- **Step Q1**：执行 `qmd query "<用户问题>" --json`，获取 top 5 相关页面（若 qmd 报错则降级读取 `wiki/index.md`）
- **Step Q2**：逐一完整读取 top 5 文件
- **Step Q3**：合成答案，每个核心结论必须溯源到具体 `wiki/sources/<slug>.md`（不允许只引用 concept 页）；注明各来源 confidence 级别；来源相互矛盾时显式标注分歧
- **Step Q4**：若答案具有复用价值，写入 `wiki/outputs/YYYY-MM-DD-<topic>.md`，文件 frontmatter 含 `graph-excluded: true`；在输出末尾包含「⚠ Confidence Notes」节；更新 `wiki/index.md` 的 Recent Synthesis 列表；追加 `wiki/log.md`

### 输出格式按问题类型

| 问题类型 | 输出格式 |
|----------|----------|
| 普通问题 | Markdown 正文 |
| 比较类 | Markdown 表格 |
| 演示类 | Marp 幻灯片（frontmatter 加 `marp: true`） |
| 趋势类 | Python matplotlib 代码块 |
| 清单类 | 结构化 bullet list |

---

## LINT 操作规范

**触发词**：`lint`、` 检查 `、` 健康检查`

### 执行步骤

1. 运行 `scripts/lint.py`（包含 9 项检查）
2. 将报告写入 `wiki/outputs/lint-YYYY-MM-DD.md`（frontmatter 含 `graph-excluded: true`）
3. 执行 `qmd status`，对比索引文件数与 `wiki/` 实际 `.md` 文件数（排除系统文件）；若索引落后则执行 `qmd add wiki/`，在报告中记录
4. 向用户展示摘要并询问是否修复

---

## REFLECT 操作规范

**触发词**：`reflect`、`综合分析`、` 发现规律`

### 四阶段执行

**Stage 0（反向检验）**：在生成任何合成结论之前，主动搜索反驳证据。若无反对来源，在 Limitations 节标注「⚠ 回音室风险：未找到反驳来源，结论可能存在确认偏差」

**Stage 1（模式扫描）**：使用 qmd 批量扫描
```
qmd multi-get "wiki/concepts/*.md" -l 40
qmd multi-get "wiki/entities/*.md" -l 40
qmd multi-get "wiki/synthesis/*.md" -l 60
```
识别跨来源模式、隐性关联、内容空白、矛盾对

**Stage 2（深度合成）**：对有证据支撑的候选项，完整读取相关页面，写入 `wiki/synthesis/<topic>-synthesis.md`

**Stage 3（Gap Analysis）**：
- `source_count = 1` 且创建超过 30 天的孤立概念
- 多处提及但无独立页面的概念/实体（隐性盲区）
- 覆盖明显稀薄的主题领域
- 输出到 `wiki/outputs/gap-report-YYYY-MM-DD.md`（frontmatter 含 `graph-excluded: true`）

完成后更新 `wiki/overview.md` 的 Health Dashboard，更新 `wiki/index.md`，追加 `wiki/log.md`

---

## MERGE 操作规范

**触发词**：`merge`、` 去重`

### 同语言合并流程

1. 与用户确认合并方案（绝不自动合并）
2. 主 slug 保留，被合并页面的 wikilinks 全部更新
3. 被合并文件替换为重定向文件（内容：`redirect: [[wiki/concepts/主 slug]]`）
4. `log.md` 记录：`YYYY-MM-DD | merge | [旧 slug] → [主 slug]`

### 跨语言合并专项流程（区别于同语言 MERGE）

1. 主 slug 保留英文
2. `aliases` 取两个页面的并集
3. Key Points / Sources / Evolution Log 按并集 + 去重合并
4. My Position 若两页都有，先向用户展示对比后再合并
5. 被合并的旧 slug 文件保留为 redirect 文件（确保旧 wikilinks 不 broken）
6. `log.md` 记录：`YYYY-MM-DD | merge | [旧 slug] → [主 slug]`（跨语言合并）

---

## ADD-QUESTION 操作规范

**触发词**：`我想搞清楚 `、`add question`、` 记录一个问题`

### 执行步骤

1. 将问题规范化（提取核心疑问）
2. 追加到 `wiki/QUESTIONS.md`（checkbox 格式：`- [ ] 问题内容（opened YYYY-MM-DD）`）
3. 追加 `wiki/log.md`

---

## Wikilink 使用规范

### 格式铁律（不可违反）

所有 wikilink 目标必须使用英文小写连字符格式：

| ✅ 正确 | ❌ 错误 |
|--------|--------|
| `[[value-investing]]` | `[[价值投资]]`（中文词汇） |
| `[[attention-mechanism]]` | `[[ValueInvesting]]`（驼峰） |
| `[[warren-buffett]]` | `[[value_investing]]`（下划线） |

### 中文名称的正确处理方式

- 写入 concept 页 frontmatter 的 `aliases` 字段
- concept 页正文第一行使用括号标注：「价值投资（Value Investing）」
- wikilink 始终用英文 slug

### 允许使用 wikilinks 的场景

- concept 页引用其他 concept/entity 页
- source 页引用 concept/entity 页
- synthesis 页引用 concept/source/entity 页

### 禁止使用 wikilinks 的场景

- 任何页面不得引用系统文件：`[[log]]` `[[index]]` `[[overview]]` `[[QUESTIONS]]`
- 任何页面不得引用 lint 报告：`[[outputs/lint-xxx]]`
- 任何页面不得以操作名称作为 wikilink：`[[ingest]]` `[[query]]` `[[reflect]]`
- `log.md` 内部记录使用纯文本路径（如 `wiki/sources/xxx.md`），不使用 wikilinks

---

## Wiki 语言规范

- Wiki 层（concept/entity/synthesis 页）统一用中文写作
- concept 页 `title` 字段使用中文主名称（图谱节点显示）
- 英文术语在 concept 页首次出现时括号标注：「注意力机制（Attention Mechanism）」
- 所有 slug（文件名）统一用英文小写连字符，不使用中文文件名
- `aliases` 字段覆盖中英文所有叫法

## Obsidian 图谱配置

**让图谱节点显示中文的步骤**：

1. **方法一（推荐）**：安装 Obsidian 插件 **"Frontmatter Title"** 或 **"Various Complements"**
   - 插件会自动读取 frontmatter 中的 `title` 字段作为图谱节点名称

2. **方法二（原生配置）**：
   - 打开 Obsidian 设置 → 外观
   - 关闭「显示文件名」（Show file name）
   - 图谱将使用文件内第一个 H1 标题（`# 标题`）作为节点名称

3. **图谱过滤**：
   - 打开右侧图谱视图 → 点击设置（齿轮图标）
   - 在「搜索」框中输入：`-graph-excluded:true`
   - 这样系统文件（log.md, index.md 等）不会出现在图谱中

---

## Confidence 更新规则

| 来源数量 | Confidence | 处理方式 |
|----------|------------|----------|
| 1 个来源 | low | 自动设置 |
| 3+ 个来源 | medium | 自动设置 |
| 5+ 个来源且无重大矛盾 | 候选 high | 向用户展示 Definition 和 Sources 列表，等待确认 |
| 用户明确回复「确认」或「ok」 | high | 才可设置 |

**注意**：个人写作（raw/personal/）不参与 `source_count` 计数

---

## Source Integrity Rules

- **re-ingest 规则**：若 lint 报告 `⚠ SOURCE MODIFIED`，需重新摄入该文件并更新所有受影响的 concept/entity 页面，Evolution Log 记录「YYYY-MM-DD 来源更新：[[slug]] 哈希变更，内容已重新提取」
- 来源超过 2 年标注 `possibly_outdated: true`
- 矛盾来源必须在 source 页和 concept 页的 `## Contradictions` 节显式记录，不得静默覆盖

---

## 系统文件隔离规则

以下文件的 frontmatter 必须含 `graph-excluded: true`，不参与 Obsidian 图谱：

- `wiki/log.md`
- `wiki/index.md`
- `wiki/overview.md`
- `wiki/QUESTIONS.md`
- `wiki/outputs/` 下所有文件

---

## 文档维护规则

当 CLAUDE.md 规则更新时，同步更新 USER_GUIDE.md 对应章节，确保两份文档一致。
