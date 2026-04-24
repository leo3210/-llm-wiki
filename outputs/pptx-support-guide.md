# PPTX 处理功能说明

**日期**: 2026-04-24  
**状态**: ✅ 已支持

---

## 📊 支持的功能

### PPTX 文件摄入

系统现在支持直接处理 PowerPoint (.pptx) 文件，自动提取幻灯片文本内容。

**提取内容**：
- 幻灯片标题
- 正文文本
- 列表项
- 演讲者备注（可选）

---

## 🔧 使用方法

### 命令行

```bash
# 摄入单个 PPTX 文件
python -c "from src.ingest import Ingestor; i = Ingestor(); i.ingest_file('raw/presentation.pptx')"

# 摄入整个目录（包含 PPTX）
python -c "from src.ingest import Ingestor; i = Ingestor(); i.ingest_directory('raw/ppts/')"
```

### Python API

```python
from src.ingest import Ingestor
from src.config import Config

config = Config()
ingestor = Ingestor(config)

# 摄入 PPTX
result = ingestor.ingest_file('raw/lecture.pptx')
print(result['status'])  # success
print(result['slug'])    # lecture
```

---

## 📁 文件放置位置

将 PPTX 文件放入以下任一目录：

```
raw/
├── papers/        # 学术报告 PPT
├── notes/         # 课程笔记 PPT
├── webclips/      # 下载的演示文稿
└── articles/      # 文章附带 PPT
```

---

## 📄 生成的格式

摄入 PPTX 后生成 `wiki/sources/<name>.md`：

```markdown
---
type: source
title: "演示文稿标题"
source_format: .pptx
raw_file: raw/presentation.pptx
raw_sha256: <哈希值>
---

# 演示文稿标题

## Summary

<!-- TODO: Add summary -->

## Raw Content

## Slide 1

### 标题页

内容...

---

## Slide 2

### 第二页

- 要点 1
- 要点 2
```

---

## ⚙️ 依赖安装

已自动包含在 `requirements.txt`：

```bash
pip install python-pptx>=0.6.21
```

---

## 🔍 支持情况对比

| 功能 | PPTX | PDF | Markdown |
|------|------|-----|----------|
| 文本提取 | ✅ | ✅ | ✅ |
| 保留结构 | ✅ 幻灯片 | ✅ 页面 | ✅ 原样 |
| 图片处理 | ❌ | ❌ | ✅ |
| 表格提取 | ⚠️ 简单 | ⚠️ 简单 | ✅ |
| 动画/过渡 | ❌ | ❌ | N/A |

---

## ⚠️ 注意事项

### 1. 内容限制

- **支持**：文本框、标题、列表
- **不支持**：嵌入的图片、音频、视频
- **部分支持**：表格（仅文本内容）

### 2. 编码问题

- PPTX 中的中文正常支持
- 特殊字体可能影响提取

### 3. 最佳实践

```
✅ 推荐：文本为主的演示文稿
⚠️ 一般：大量图片的幻灯片
❌ 不推荐：纯图片/扫描版 PPT
```

---

## 📋 完整摄入流程

```
1. 将 PPTX 放入 raw/ 目录
   ↓
2. 运行摄入命令
   ↓
3. 系统自动：
   - 提取幻灯片文本
   - 计算 SHA-256 哈希
   - 生成 source 页面
   - 更新索引
   ↓
4. 可后续：
   - 手动补充摘要
   - 提取概念和实体
   - 建立知识链接
```

---

## 🧪 测试示例

```python
# 测试 PPTX 读取
from pptx import Presentation

prs = Presentation('test.pptx')
for i, slide in enumerate(prs.slides, 1):
    print(f"Slide {i}: {slide.shapes.title.text}")
```

---

## 📚 相关文档

- `USER_GUIDE.md` - 用户指南
- `requirements.txt` - 依赖列表
- `src/ingest.py` - 摄入模块源码

---

**更新日期**: 2026-04-24  
**版本**: v0.3.0 (新增 PPTX 支持)
