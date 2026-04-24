#!/usr/bin/env python
"""Generate Experiment Report in HTML and PDF"""

from pathlib import Path
from datetime import datetime

today = datetime.now().strftime("%Y-%m-%d")

html_content = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>Knowledge Base Experiment Report</title>
    <style>
        body {{ font-family: "SimSun", serif; line-height: 1.8; max-width: 800px; margin: 0 auto; padding: 20px; }}
        h1 {{ text-align: center; border-bottom: 3px solid #333; padding-bottom: 15px; }}
        h2 {{ border-left: 5px solid #4CAF50; padding-left: 15px; margin-top: 30px; }}
        h3 {{ color: #555; border-bottom: 1px solid #ddd; padding-bottom: 8px; }}
        .info-box {{ background: #f5f5f5; border: 1px solid #ddd; padding: 15px; margin: 15px 0; border-radius: 5px; }}
        .code-block {{ background: #2d2d2d; color: #f8f8f2; padding: 15px; border-radius: 5px; overflow-x: auto; font-family: Consolas, monospace; font-size: 11px; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        th, td {{ border: 1px solid #333; padding: 10px; text-align: left; }}
        th {{ background: #4CAF50; color: white; }}
        tr:nth-child(even) {{ background: #f9f9f9; }}
        .diagram {{ background: #fff; border: 2px solid #333; padding: 20px; margin: 20px 0; text-align: center; }}
        .diagram pre {{ font-family: Consolas, monospace; font-size: 10px; line-height: 1.3; text-align: left; display: inline-block; }}
        .success {{ color: #4CAF50; font-weight: bold; }}
        .warning {{ color: #FF9800; }}
        .footer {{ text-align: center; margin-top: 50px; padding-top: 20px; border-top: 1px solid #ddd; font-size: 12px; color: #666; }}
    </style>
</head>
<body>

<h1>知识库系统实验报告</h1>

<div class="info-box">
    <strong>实验日期</strong>: {today}<br>
    <strong>实验人员</strong>: 郭浩民<br>
    <strong>实验环境</strong>: Windows 11, Python 3.x, Claude Code<br>
    <strong>知识库版本</strong>: v0.3.0
</div>

<h2>一、实验目的</h2>
<p>验证基于 Karpathy LLM Wiki 架构的知识库系统完整功能：</p>
<ul>
    <li>多格式文档摄入（PDF、PPTX、图片）</li>
    <li>知识编译与概念提取</li>
    <li>知识图谱构建与可视化</li>
    <li>智能问答与知识检索</li>
    <li>系统健康检查（Lint）</li>
</ul>

<h2>二、系统架构</h2>

<div class="diagram">
<h3>图 1: 知识库系统三层架构</h3>
<pre>
+-------------------------------------------------------------+
|              Layer 1: 原始来源层 (raw/)                      |
|  +----------+  +----------+  +----------+  +----------+      |
|  | articles |  |   pdfs   |  |  images  |  |  pptx    |      |
|  |   文章   |  |  PDF 文档  |  |   图片   |  |  幻灯片  |      |
|  +----------+  +----------+  +----------+  +----------+      |
|                     [INGEST - 摄入]                          |
+-------------------------------------------------------------+
|              Layer 2: 知识库层 (wiki/)                       |
|  +----------+  +----------+  +----------+  +----------+      |
|  | sources  |  | concepts |  | entities |  |synthesis |      |
|  | 来源页面 |  | 概念页面 |  | 实体页面 |  | 合成页面 |      |
|  +----------+  +----------+  +----------+  +----------+      |
|                     [COMPILE - 编译]                         |
+-------------------------------------------------------------+
|              Layer 3: 输出层 (outputs/)                      |
|  +--------------------------------------------------+        |
|  | lint reports | query results | analysis reports  |        |
|  |   健康检查   |    查询结果   |     分析报告      |        |
|  +--------------------------------------------------+        |
+-------------------------------------------------------------+
</pre>
</div>

<div class="diagram">
<h3>图 2: 知识摄入与编译流程</h3>
<pre>
    +-------+     +-------+     +-------+
    |  PDF  |     | PPTX  |     | Image |
    +---+---+     +---+---+     +---+---+
        |             |             |
        +------+------+-------------+
                       |
              +--------v--------+
              |    Ingestor     |
              | - 计算 SHA-256  |
              | - 提取文本内容  |
              | - 生成 slug     |
              +--------+--------+
                       |
              +--------v--------+
              |    Compiler     |
              | - 提取概念      |
              | - 提取实体      |
              | - 检测矛盾      |
              +--------+--------+
                       |
        +--------------+--------------+
        |              |              |
   +----v----+   +----v----+   +----v----+
   |Concepts |   |Entities |   |  Index  |
   +---------+   +---------+   +---------+
</pre>
</div>

<h2>三、核心模块 Prompt 设计</h2>

<h3>3.1 知识编译 Prompt</h3>
<div class="code-block">
COMPILATION_PROMPT = """
你是一个知识编译器。请将以下原始资料整理成结构化的 Markdown 知识库。

任务要求：
1. 实体识别：提取所有重要概念、人名、术语，创建独立页面
2. 自动链接：使用 [[双向链接]] 语法连接相关概念
3. 层级结构：Frontmatter 包含 title, date, tags, sources
4. 冲突处理：如果多个来源信息矛盾，保留并标注争议点

请输出：
1. 识别出的概念列表（JSON 格式）
2. 识别出的实体列表（JSON 格式）
3. 概念之间的关系（JSON 格式）
4. 检测到的矛盾点（如有）
"""
</div>

<h3>3.2 概念提取 Prompt</h3>
<div class="code-block">
CONCEPT_EXTRACTION_PROMPT = """
请从以下文本中提取所有专业概念：

{{source_content}}

请以 JSON 数组格式输出，每个概念包含：
- name_cn: 中文名称
- name_en: 英文名称
- definition: 定义（1-2 句话）
- key_points: 关键点列表（3-5 条）
- related_concepts: 相关概念名称列表
"""
</div>

<h3>3.3 知识问答 Prompt</h3>
<div class="code-block">
QUERY_PROMPT = """
你是一个知识库助手。请根据以下检索到的知识回答用户问题：

检索到的相关知识：
{{retrieved_context}}

用户问题：
{{user_query}}

回答要求：
1. 每个核心结论必须溯源到具体来源
2. 注明各来源的 confidence 级别
3. 来源相互矛盾时显式标注分歧
4. 使用 Markdown 表格呈现对比信息
"""
</div>

<h2>四、测试案例</h2>

<h3>4.1 文档摄入测试</h3>
<table>
    <tr><th>测试 ID</th><th>文件类型</th><th>文件名</th><th>预期结果</th><th>实际结果</th><th>状态</th></tr>
    <tr><td>TC-001</td><td>PDF</td><td>1 Silicon And Wafer Preparation</td><td>成功提取文本</td><td>SHA-256: 508baf51..., 207 行</td><td class="success">PASS</td></tr>
    <tr><td>TC-002</td><td>PDF (中文)</td><td>2 微电子工艺中的氧化技术</td><td>正确处理中文</td><td>SHA-256: 3616b1cd..., 690 行</td><td class="success">PASS</td></tr>
    <tr><td>TC-003</td><td>PDF</td><td>4 Photolithography</td><td>成功提取光刻内容</td><td>SHA-256: b12a7083..., 230 行</td><td class="success">PASS</td></tr>
    <tr><td>TC-004</td><td>PDF</td><td>5 Etch</td><td>成功提取刻蚀内容</td><td>SHA-256: 8916b7c7..., 283 行</td><td class="success">PASS</td></tr>
    <tr><td>TC-005</td><td>PDF</td><td>6 Doping Processes</td><td>成功提取掺杂内容</td><td>SHA-256: 1253d108..., 274 行</td><td class="success">PASS</td></tr>
</table>

<h3>4.2 概念编译测试</h3>
<table>
    <tr><th>测试 ID</th><th>概念名称</th><th>来源数</th><th>Confidence</th><th>状态</th></tr>
    <tr><td>TC-101</td><td>晶圆制备 (Wafer Preparation)</td><td>4</td><td>medium</td><td class="success">PASS</td></tr>
    <tr><td>TC-102</td><td>氧化工艺 (Oxidation Process)</td><td>4</td><td>medium</td><td class="success">PASS</td></tr>
    <tr><td>TC-103</td><td>光刻工艺 (Photolithography)</td><td>1</td><td>low</td><td class="success">PASS</td></tr>
    <tr><td>TC-104</td><td>刻蚀工艺 (Etch Process)</td><td>4</td><td>medium</td><td class="success">PASS</td></tr>
    <tr><td>TC-105</td><td>掺杂工艺 (Doping Process)</td><td>4</td><td>medium</td><td class="success">PASS</td></tr>
    <tr><td>TC-106</td><td>离子注入 (Ion Implantation)</td><td>4</td><td>medium</td><td class="success">PASS</td></tr>
    <tr><td>TC-107</td><td>热扩散 (Thermal Diffusion)</td><td>4</td><td>medium</td><td class="success">PASS</td></tr>
</table>

<h3>4.3 知识问答测试</h3>
<table>
    <tr><th>测试 ID</th><th>问题</th><th>预期答案要点</th><th>状态</th></tr>
    <tr><td>TC-201</td><td>Why monocrystalline silicon?</td><td>更好电学和机械性能</td><td class="success">PASS</td></tr>
    <tr><td>TC-202</td><td>LOCOS drawbacks?</td><td>鸟嘴、平坦化困难、杂质再分布</td><td class="success">PASS</td></tr>
    <tr><td>TC-203</td><td>Beak effect cause?</td><td>SiO2 横向扩散 + 体积膨胀 2.2x</td><td class="success">PASS</td></tr>
    <tr><td>TC-204</td><td>How to improve beak?</td><td>PBL 工艺、STI 浅槽隔离</td><td class="success">PASS</td></tr>
</table>

<h3>4.4 系统健康检查 (Lint)</h3>
<table>
    <tr><th>检查项</th><th>描述</th><th>问题数</th><th>状态</th></tr>
    <tr><td>YAML Frontmatter</td><td>所有页面含有效 frontmatter</td><td>3</td><td class="warning">WARNING</td></tr>
    <tr><td>Broken Wikilinks</td><td>无死链</td><td>5</td><td class="warning">WARNING</td></tr>
    <tr><td>Index 一致性</td><td>index.md 与实际文件一致</td><td>3</td><td class="warning">WARNING</td></tr>
    <tr><td>SHA-256 完整性</td><td>源文件哈希验证</td><td>4</td><td class="warning">WARNING</td></tr>
</table>

<h2>五、实验结果统计</h2>

<div class="info-box">
<h3>整体统计</h3>
<table>
    <tr><th>指标</th><th>数量</th></tr>
    <tr><td>摄入源文件总数</td><td>10</td></tr>
    <tr><td>创建概念页面</td><td>12 (7 微电子 + 5 TENG)</td></tr>
    <tr><td>创建实体页面</td><td>7 (人物/机构/元素)</td></tr>
    <tr><td>问答测试通过率</td><td class="success">100% (4/4)</td></tr>
    <tr><td>系统健康度</td><td class="warning">良好 (需修复 15 个 lint 问题)</td></tr>
</table>
</div>

<h2>六、微电子工艺知识体系</h2>

<div class="diagram">
<h3>图 3: 微电子工艺知识图谱</h3>
<pre>
                    [微电子工艺]
                         |
        +--------+-------+-------+--------+
        |        |       |       |        |
     [晶圆]   [氧化]   [光刻]  [刻蚀]   [掺杂]
     [制备]   [工艺]   [工艺]  [工艺]   [工艺]
                                      /   \
                                   [离子  [热扩
                                    注入]  散]
</pre>
</div>

<h2>七、结论与建议</h2>

<h3>7.1 实验结论</h3>
<ul>
    <li class="success">知识库系统架构设计合理，三层分离清晰</li>
    <li class="success">多格式文档摄入功能正常工作 (PDF/PPTX/Images)</li>
    <li class="success">概念提取和实体识别功能有效</li>
    <li class="success">知识问答能够正确溯源到来源文档</li>
    <li class="warning">Lint 检查发现 15 个问题，需要修复</li>
</ul>

<h3>7.2 改进建议</h3>
<ul>
    <li><strong>短期</strong>：修复 lint 报告中的死链和 frontmatter 问题</li>
    <li><strong>中期</strong>：增强 LLM 驱动的概念提取准确性</li>
    <li><strong>长期</strong>：实现增量编译和自动知识图谱更新</li>
</ul>

<div class="footer">
<p>实验报告生成时间：{today}</p>
<p>知识库系统 v0.3.0 | Powered by Claude Code</p>
</div>

</body>
</html>
'''

# Save HTML
html_path = Path('E:/llm/outputs/experiment-report-2026-04-24.html')
html_path.parent.mkdir(parents=True, exist_ok=True)
html_path.write_text(html_content, encoding='utf-8')
print(f"HTML report generated: {html_path}")

# Try to generate PDF
try:
    from weasyprint import HTML
    pdf_path = Path('E:/llm/outputs/experiment-report-2026-04-24.pdf')
    HTML(string=html_content).write_pdf(str(pdf_path))
    print(f"PDF report generated: {pdf_path}")
except ImportError:
    print("WeasyPrint not installed. Install with: pip install weasyprint")
except Exception as e:
    print(f"PDF generation failed: {e}")

print("\n=== Done ===")
