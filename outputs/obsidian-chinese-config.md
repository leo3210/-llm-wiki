# Obsidian 图谱中文显示配置完成报告

**日期**: 2026-04-24

---

## ✅ 配置状态

### Concept 页面（5 个）

| 文件名 | 图谱显示 (title) | 英文别名 (aliases) | 状态 |
|--------|-----------------|-------------------|------|
| `triboelectric-nanogenerator.md` | 摩擦纳米发电机 | Triboelectric Nanogenerator, TENG | ✅ |
| `liquid-metal.md` | 液态金属 | Liquid Metal, LM | ✅ |
| `coded-electrode.md` | 编码电极 | Coded Electrode | ✅ |
| `self-powered-sensor.md` | 自供能传感器 | Self-powered Sensor | ✅ |
| `ptfe-etching.md` | PTFE 刻蚀 | PTFE Etching | ✅ |

### Source 页面（5 个）

| 文件名 | 图谱显示 (title) | 状态 |
|--------|-----------------|------|
| `3d-acceleration-sensor-teng.md` | 3D 加速度传感器 TENG 研究 | ✅ |
| `diode-circuit-analysis-01.md` | 二极管电路分析 - 导通与截止判断 | ✅ |
| `half-wave-rectifier-analysis.md` | 半波整流电路 - 功能与参数计算 | ✅ |
| `dual-diode-clipper-analysis.md` | 双二极管限幅电路分析 | ✅ |
| `multi-diode-circuit-analysis.md` | 多二极管电路状态分析 | ✅ |

### Entity 页面（6 个）

| 文件名 | 图谱显示 (title) | 状态 |
|--------|-----------------|------|
| `zhong-lin-wang.md` | Zhong Lin Wang | ✅ |
| `beijing-institute-of-nanoenergy-and-nanosystems.md` | Beijing Institute of Nanoenergy and Nanosystems | ✅ |
| `georgia-institute-of-technology.md` | Georgia Institute of Technology | ✅ |
| `southwest-jiaotong-university.md` | Southwest Jiaotong University | ✅ |

---

## 📋 Obsidian 配置步骤

### 方法一：使用插件（推荐）

1. **安装插件**
   - 打开 Obsidian → 设置 → 第三方插件
   - 关闭安全模式
   - 浏览插件 → 搜索 "Frontmatter Title"
   - 安装并启用

2. **效果**
   - 图谱节点自动显示 `title` 字段的中文
   - 搜索时可用中英文别名
   - 文件名保持英文 slug

### 方法二：原生配置

1. **设置** → **外观**
2. **关闭** "显示文件名" (Show file name)
3. 图谱将使用 H1 标题显示

---

## 🎯 命名规范说明

本知识库采用 **中英混合** 命名策略：

```yaml
---
title: "摩擦纳米发电机"        # 图谱显示中文
aliases:                      # 搜索别名包含英文
  - "Triboelectric Nanogenerator"
  - "TENG"
---

# 摩擦纳米发电机（Triboelectric Nanogenerator）
# ↑ 页面标题：中文 + 英文括号标注
```

### 优势

- **图谱易读**：节点显示中文，一目了然
- **保留专业**：英文术语在括号中保留
- **搜索友好**：中英文都能搜到
- **文件规范**：英文 slug 便于版本控制

---

## 🔍 搜索示例

在 Obsidian 中搜索：

| 搜索词 | 匹配页面 |
|--------|---------|
| `摩擦纳米` | 摩擦纳米发电机 |
| `TENG` | 摩擦纳米发电机 |
| `液态金属` | 液态金属 |
| `Liquid Metal` | 液态金属 |
| `编码` | 编码电极 |
| `Coded` | 编码电极 |

---

## 📊 图谱过滤建议

在图谱视图的过滤器中输入：

```
# 排除系统文件
-path:"outputs/"
-path:"templates/"
-graph-excluded:true

# 只看概念页面
path:"wiki/concepts/"

# 只看来源页面
path:"wiki/sources/"
```

---

## 🎨 图谱着色建议

在图谱设置中添加颜色规则：

| 类型 | 路径 | 建议颜色 |
|------|------|---------|
| Concepts | `wiki/concepts/*` | 绿色 (#4CAF50) |
| Sources | `wiki/sources/*` | 橙色 (#FF9800) |
| Entities | `wiki/entities/*` | 蓝色 (#2196F3) |

---

## ⚙️ 未来页面模板

### 新概念页面

```markdown
---
type: concept
title: "中文概念名"           # ← 图谱显示
aliases: ["English Name", "缩写"]  # ← 搜索别名
---

# 中文概念名（English Name）

## Definition

定义内容...
```

### 新 Source 页面

```markdown
---
type: source
title: "中文描述性标题"
tags: ["tag1", "tag2"]
---

# 中文描述性标题

## 内容
...
```

---

## 📄 参考文档

- `wiki/OBSIDIAN_CONFIG.md` - 详细配置指南
- `wiki/templates/concept-template.md` - 概念页面模板
- `wiki/templates/source-template.md` - 来源页面模板

---

## ✅ 检查清单

使用前确认：

- [ ] Concept 页面 `title` 字段为中文
- [ ] Concept 页面 `aliases` 包含英文术语
- [ ] 安装 Frontmatter Title 插件（或关闭显示文件名）
- [ ] 图谱过滤器排除 `outputs/` 和 `templates/`
- [ ] 测试中英文搜索是否都能找到页面

---

**配置状态**: ✅ 完成  
**效果**：图谱节点显示中文，搜索支持中英文，保留专有名词英文
