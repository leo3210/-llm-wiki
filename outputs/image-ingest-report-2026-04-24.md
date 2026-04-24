# 图片摄入处理报告

**日期**: 2026-04-24  
**来源**: `raw/images/` 目录下的 4 张手写电路笔记图片

---

## 📷 处理图片列表

| 文件名 | 内容主题 | 目标收 |
|--------|----------|--------|
| `1.jpg` | 二极管导通/截止判断 | 电路分析基础 |
| `2.jpg` | 半波整流电路参数计算 | 电源设计 |
| `3.jpg` | 双二极管限幅电路分析 | 波形整形 |
| `4.jpg` | 多二极管电路状态分析 | 复杂电路求解 |

---

## 🔧 处理方法

由于系统未安装 Tesseract OCR 引擎（需要独立安装），采用以下方案：

1. **不启用 OCR**：将图片作为原始资料摄入
2. **手动整理内容**：根据图片视觉内容，手写整理 OCR 文本
3. **创建 source 页面**：包含整理后的公式和分析要点

---

## 📄 生成的 Source 页面

### 1. 二极管电路分析
- **文件**: `wiki/sources/diode-circuit-analysis-01.md`
- **内容**: 二极管导通条件判断，假设验证法
- **公式**:
  - $I = \frac{10V}{10k\Omega} = 1mA$
  - $V_+ = -5V, V_- = 5V$（截止条件）

### 2. 半波整流电路分析
- **文件**: `wiki/sources/half-wave-rectifier-analysis.md`
- **内容**: 半波整流原理，参数计算
- **公式**:
  - $V_{max} = 120\sqrt{2} \, V$
  - $I_{max} = \frac{120\sqrt{2}}{R} = 50 \times 10^{-3} \, A$

### 3. 双二极管限幅电路
- **文件**: `wiki/sources/dual-diode-clipper-analysis.md`
- **内容**: 双向限幅，波形整形
- **关键电压**:
  - $V_i < -3V$ → D1 导通
  - $V_i > 6V$ → D2 导通
  - 输出范围：-3V 到 6V

### 4. 多二极管电路分析
- **文件**: `wiki/sources/multi-diode-circuit-analysis.md`
- **内容**: 多二极管电路状态判断，KCL 应用
- **计算示例**:
  - $I = \frac{2-(-9V)}{2k\Omega} = 5.5 \, mA$
  - $I = \frac{8V}{2k\Omega} = 4 \, mA$

---

## 📊 当前系统状态

```
Sources:  5 个（新增 4 个电路笔记）
Concepts: 5 个（TENG 相关）
Entities: 6 个（机构/人物）
```

---

## ⚠️ 注意事项

### OCR 功能依赖

要启用自动 OCR，需要：

1. **安装 Tesseract OCR 引擎**
   - 下载地址：https://github.com/UB-Mannheim/tesseract/wiki
   - 安装后添加到系统 PATH

2. **安装 Python 依赖**
   ```bash
   pip install pytesseract pillow
   ```

3. **使用方式**
   ```bash
   python -c "from src.ingest import Ingestor; i = Ingestor(); i.ingest_file('raw/images/xxx.jpg', use_ocr=True)"
   ```

### 中文 OCR 精度

- Tesseract 的 `chi_sim` 模型对手写体识别率有限
- 建议：重要笔记建议手动整理或打印体拍摄

---

## 🔗 相关链接

- [Tesseract 文档](https://tesseract-ocr.github.io/)
- [pytesseract PyPI](https://pypi.org/project/pytesseract/)
- [Pillow 文档](https://pillow.readthedocs.io/)

---

**处理状态**: ✅ 完成（4 张图片全部摄入）  
**下一步建议**: 创建电路相关 concept 页面（diode-characteristics, rectifier-circuit 等）
