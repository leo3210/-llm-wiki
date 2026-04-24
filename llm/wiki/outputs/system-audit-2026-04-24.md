---
type: system-audit
graph-excluded: true
date: 2026-04-24
---

# 系统状态核查报告

**核查日期**: 2026-04-24  
**核查范围**: 完整系统验证

---

## 一、目录结构完整性

| 目录 | 状态 |
|------|------|
| `raw/` | ✅ 存在 |
| `raw/articles/` | ✅ 存在 |
| `raw/clippings/` | ✅ 存在 |
| `raw/images/` | ✅ 存在 |
| `raw/notes/` | ✅ 存在 |
| `raw/pdfs/` | ✅ 存在 |
| `raw/personal/` | ✅ 存在 |
| `wiki/` | ✅ 存在 |
| `wiki/sources/` | ✅ 存在 |
| `wiki/concepts/` | ✅ 存在 |
| `wiki/entities/` | ✅ 存在 |
| `wiki/synthesis/` | ✅ 存在 |
| `wiki/templates/` | ✅ 存在 |
| `outputs/` | ✅ 存在 |
| `scripts/` | ✅ 存在 |

**结论**: ✅ 所有必需目录存在

---

## 二、CLAUDE.md 关键规则覆盖

| 规则 | 状态 | 位置 |
|------|------|------|
| Raw 层不可变原则 | ✅ 是 | 第 34 行 |
| INGEST 来源类型判断（4 级优先级） | ✅ 是 | 第 44-49 行 |
| INGEST SHA-256 哈希记录规则 | ✅ 是 | 第 61, 66 行 |
| INGEST 去重检测（canonical_source） | ✅ 是 | 第 65 行 |
| INGEST 概念名称对齐检查（aliases 匹配） | ✅ 是 | 第 72-77 行 |
| INGEST QUESTIONS.md 匹配检查 | ✅ 是 | 第 88-90 行 |
| INGEST 缺少 frontmatter 的处理规则 | ✅ 是 | 第 51-56 行 |
| INGEST URL 直接输入的 defuddle 调用规则 | ❌ 否 | 缺失 |
| INGEST 最后一步执行 qmd update | ❌ 否 | 缺失（仅 log.md 追加） |
| QUERY 使用 qmd query 优先（含 fallback） | ✅ 是 | 第 110 行 |
| QUERY 来源溯源要求（追溯到 sources 页） | ✅ 是 | 第 112 行 |
| QUERY Confidence Notes 输出要求 | ✅ 是 | 第 113 行 |
| QUERY 高价值答案持久化规则 | ✅ 是 | 第 113 行 |
| confidence: high 必须用户确认 | ✅ 是 | 第 268-269 行 |
| LINT 运行 scripts/lint.py（9 项检查） | ✅ 是 | 第 133 行 |
| LINT 执行 qmd 索引同步验证 | ✅ 是 | 第 135 行 |
| REFLECT Stage 0 反向检验 | ✅ 是 | 第 146 行 |
| REFLECT Stage 1 使用 qmd multi-get 批量扫描 | ✅ 是 | 第 148-153 行 |
| REFLECT Stage 3 Gap Analysis | ✅ 是 | 第 158-162 行 |
| MERGE 跨语言合并专项流程（redirect 文件保留） | ✅ 是 | 第 179-186 行 |
| Wikilink 格式铁律（英文小写连字符） | ✅ 是 | 第 204-212 行 |
| Wikilink 禁止清单（系统文件不得被 wikilink） | ✅ 是 | 第 226-231 行 |
| Wiki 语言规范（中文写作，英文 slug，aliases 跨语言） | ✅ 是 | 第 235-241 行 |
| 系统文件隔离规则（graph-excluded: true） | ✅ 是 | 第 283-291 行 |
| 文档维护规则（CLAUDE.md 更新时同步 USER_GUIDE.md） | ✅ 是 | 第 295-297 行 |

**缺失规则**:
- ❌ INGEST URL 直接输入的 defuddle 调用规则
- ❌ INGEST 最后一步执行 qmd update

**修复优先级**: 中

---

## 三、模板文件完整性

### source-template.md
| 字段 | 状态 |
|------|------|
| `language` | ✅ 存在 |
| `canonical_source` | ✅ 存在 |

### personal-writing-template.md
| 字段 | 状态 |
|------|------|
| `type: personal-writing` | ✅ 存在 |
| `confidence_at_writing` | ✅ 存在 |

### concept-template.md
| 字段 | 状态 |
|------|------|
| `aliases` | ✅ 存在 |
| `domain_volatility` | ✅ 存在 |
| `last_reviewed` | ✅ 存在 |
| `Evolution Log` 章节 | ✅ 存在 |

### entity-template.md
| 字段 | 状态 |
|------|------|
| `aliases` | ✅ 存在 |

### synthesis-template.md
| 字段 | 状态 |
|------|------|
| `Counter-evidence` | ✅ 存在 |
| `Confidence Notes` | ✅ 存在 |
| `Limitations` | ✅ 存在 |

**结论**: ✅ 所有模板字段完整

---

## 四、系统文件隔离状态

| 文件 | graph-excluded | 状态 |
|------|----------------|------|
| `wiki/log.md` | ✅ `true` | 通过 |
| `wiki/index.md` | ✅ `true` | 通过 |
| `wiki/overview.md` | ✅ `true` | 通过 |
| `wiki/QUESTIONS.md` | ✅ `true` | 通过 |

**结论**: ✅ 所有系统文件正确标记

---

## 五、scripts/lint.py 检查项

| 序号 | 检查项 | 状态 |
|------|--------|------|
| 1 | YAML Frontmatter 合法性 | ✅ 包含 |
| 2 | Broken Wikilinks | ✅ 包含 |
| 3 | Index 一致性 | ✅ 包含 |
| 4 | Stub 页面 | ✅ 包含 |
| 5 | 近重复概念名称（Jaccard>0.7） | ✅ 包含 |
| 6 | SHA-256 完整性 | ✅ 包含 |
| 7 | Stale 页面 | ✅ 包含 |
| 8 | 跨语言重复 | ✅ 包含 |
| 9 | Wikilink 格式规范 | ✅ 包含 |

**结论**: ✅ 9 项检查完整

---

## 六、qmd 状态

### qmd status 输出
```
Index created: 2026-04-24T17:30:01.942715
Last updated: 2026-04-24T17:30:01.942735
Total files: 14

Files:
  - wiki\index.md
  - wiki\log.md
  - wiki\overview.md
  - wiki\QUESTIONS.md
  - wiki\concepts\coded-electrode.md
  - wiki\concepts\liquid-metal.md
  - wiki\concepts\ptfe-etching.md
  - wiki\concepts\self-powered-sensor.md
  - wiki\concepts\triboelectric-nanogenerator.md
  - wiki\entities\beijing-institute-of-nanoenergy-and-nanosystems.md
  - wiki\entities\georgia-institute-of-technology.md
  - wiki\entities\southwest-jiaotong-university.md
  - wiki\entities\zhong-lin-wang.md
  - wiki\sources\3d-acceleration-sensor-teng.md
```

### 测试查询（query "sensor"）
```json
{"results": ["wiki\\index.md", "wiki\\log.md", "wiki\\overview.md", "wiki\\concepts\\coded-electrode.md", "wiki\\concepts\\liquid-metal.md"]}
```

**结论**: ✅ qmd 索引正常，查询功能可用

---

## 七、当前知识库内容统计

| 类型 | 数量 |
|------|------|
| Sources | 1 |
| Concepts | 5 |
| Entities | 4 |
| Synthesis | 0 |
| Open Questions | 0 |

---

## 八、待修复问题汇总

### 高优先级（无）

### 中优先级
1. **INGEST 缺少 defuddle URL 处理规则** — 当用户直接提供 URL 而非本地文件时，需要调用 defuddle 或类似工具提取内容
2. **INGEST 缺少 qmd update 步骤** — 摄入完成后应执行 `qmd add wiki/` 更新索引

### 低优先级（无）

---

## 九、建议

1. **添加 defuddle 集成**：在 CLAUDE.md 的 INGEST 流程中增加「当用户提供 URL 时，先调用 defuddle 提取内容并保存至 raw/articles/」
2. **添加 qmd update 步骤**：在 INGEST 第 11 步后增加「执行 `qmd add wiki/` 更新索引」
3. **创建 USER_GUIDE.md**：CLAUDE.md 第 297 行提到同步更新 USER_GUIDE.md，但该文件尚不存在

---

## 十、核查结论

**整体状态**: ✅ 系统健康，核心功能完整

**通过率**: 23/25 (92%) 关键规则覆盖

**下次核查建议**: 摄入 3-5 篇文章后再次运行 LINT 检查
