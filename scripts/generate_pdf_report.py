#!/usr/bin/env python
"""Generate Experiment Report PDF using reportlab"""

from pathlib import Path
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, inch
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                 Image, PageBreak, KeepTogether)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Try to register Chinese fonts
try:
    # Windows common Chinese fonts
    pdfmetrics.registerFont(TTFont('SimSun', 'C:/Windows/Fonts/simsun.ttc'))
    CHINESE_FONT = 'SimSun'
except:
    CHINESE_FONT = 'Helvetica'  # Fallback

today = datetime.now().strftime("%Y-%m-%d")

def create_report():
    doc = SimpleDocTemplate(
        str(Path('E:/llm/outputs/experiment-report-2026-04-24.pdf')),
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'ChineseTitle',
        parent=styles['Heading1'],
        fontName=CHINESE_FONT,
        fontSize=18,
        alignment=TA_CENTER,
        spaceAfter=30
    )

    heading_style = ParagraphStyle(
        'ChineseHeading',
        parent=styles['Heading2'],
        fontName=CHINESE_FONT,
        fontSize=14,
        spaceBefore=20,
        spaceAfter=10
    )

    subheading_style = ParagraphStyle(
        'ChineseSubHeading',
        parent=styles['Heading3'],
        fontName=CHINESE_FONT,
        fontSize=12,
        spaceBefore=15,
        spaceAfter=8
    )

    normal_style = ParagraphStyle(
        'ChineseNormal',
        parent=styles['Normal'],
        fontName=CHINESE_FONT,
        fontSize=10,
        alignment=TA_JUSTIFY,
        spaceAfter=10
    )

    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=8,
        alignment=TA_LEFT,
        backColor=colors.Color(0.9, 0.9, 0.9),
        leftIndent=10,
        rightIndent=10,
        spaceAfter=15
    )

    story = []

    # Title
    story.append(Paragraph("知识库系统实验报告", title_style))
    story.append(Paragraph(f"Experiment Report - Knowledge Base System v0.3.0",
                          ParagraphStyle('SubTitle', parent=normal_style, alignment=TA_CENTER, fontSize=10)))
    story.append(Spacer(1, 20))

    # Info box
    info_data = [
        [f"实验日期 / Date:", today],
        [f"实验人员 / Author:", "郭浩民"],
        [f"实验环境 / Environment:", "Windows 11, Python 3.x, Claude Code"],
    ]
    info_table = Table(info_data, colWidths=[6*cm, 10*cm])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.Color(0.95, 0.95, 0.95)),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 30))

    # Section 1
    story.append(Paragraph("一、实验目的 / Objectives", heading_style))
    story.append(Paragraph("""
        本实验旨在验证基于 Karpathy LLM Wiki 架构的知识库系统的完整功能：
        1. 多格式文档摄入（PDF、PPTX、图片）
        2. 知识编译与概念提取
        3. 知识图谱构建与可视化
        4. 智能问答与知识检索
        5. 系统健康检查（Lint）
    """, normal_style))
    story.append(Spacer(1, 20))

    # Section 2 - Architecture
    story.append(Paragraph("二、系统架构 / System Architecture", heading_style))

    # Architecture diagram (ASCII art in code block)
    arch_text = """
    Layer 1: 原始来源层 (raw/)
    +----------+  +----------+  +----------+  +----------+
    | articles |  |   pdfs   |  |  images  |  |  pptx    |
    +----------+  +----------+  +----------+  +----------+
                       [INGEST - 摄入]
    Layer 2: 知识库层 (wiki/)
    +----------+  +----------+  +----------+  +----------+
    | sources  |  | concepts |  | entities |  |synthesis |
    +----------+  +----------+  +----------+  +----------+
                       [COMPILE - 编译]
    Layer 3: 输出层 (outputs/)
    +------------------------------------------+
    | lint reports | query results | analysis  |
    +------------------------------------------+
    """
    story.append(Paragraph("图 1: 知识库三层架构图", subheading_style))
    story.append(Paragraph(arch_text, code_style))
    story.append(Spacer(1, 30))

    # Flow diagram
    flow_text = """
    [PDF] [PPTX] [Image] --> [Ingestor] --> [Compiler]
                                    |
                    +---------------+---------------+
                    |               |               |
               [Concepts]      [Entities]       [Index]
    """
    story.append(Paragraph("图 2: 知识摄入与编译流程", subheading_style))
    story.append(Paragraph(flow_text, code_style))
    story.append(PageBreak())

    # Section 3 - Prompts
    story.append(Paragraph("三、核心模块 Prompt 设计 / Core Prompts", heading_style))

    story.append(Paragraph("3.1 知识编译 Prompt", subheading_style))
    story.append(Paragraph("""
        COMPILATION_PROMPT = "你是一个知识编译器。请将以下原始资料整理成结构化的 Markdown 知识库。
        任务要求：1.实体识别 2.自动链接 3.层级结构 4.冲突处理"
    """, code_style))

    story.append(Paragraph("3.2 概念提取 Prompt", subheading_style))
    story.append(Paragraph("""
        CONCEPT_EXTRACTION_PROMPT = "请从以下文本中提取所有专业概念：
        输出 JSON 格式：name_cn, name_en, definition, key_points, related_concepts"
    """, code_style))

    story.append(Paragraph("3.3 知识问答 Prompt", subheading_style))
    story.append(Paragraph("""
        QUERY_PROMPT = "你是知识库助手。根据检索到的知识回答用户问题。
        要求：1.溯源到具体来源 2.注明 confidence 级别 3.标注矛盾点"
    """, code_style))
    story.append(PageBreak())

    # Section 4 - Test Cases
    story.append(Paragraph("四、测试案例 / Test Cases", heading_style))

    # Test 4.1
    story.append(Paragraph("4.1 文档摄入测试", subheading_style))
    test1_data = [
        ['ID', 'Type', 'File', 'Result', 'Status'],
        ['TC-001', 'PDF', '1 Silicon Wafer', '207 lines', 'PASS'],
        ['TC-002', 'PDF(CN)', '2 氧化技术', '690 lines', 'PASS'],
        ['TC-003', 'PDF', '4 Photolithography', '230 lines', 'PASS'],
        ['TC-004', 'PDF', '5 Etch', '283 lines', 'PASS'],
        ['TC-005', 'PDF', '6 Doping', '274 lines', 'PASS'],
    ]
    test1_table = Table(test1_data, colWidths=[1.5*cm, 2*cm, 4*cm, 3*cm, 2*cm])
    test1_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.green),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(test1_table)
    story.append(Spacer(1, 20))

    # Test 4.2
    story.append(Paragraph("4.2 概念编译测试", subheading_style))
    test2_data = [
        ['ID', 'Concept', 'Sources', 'Confidence', 'Status'],
        ['TC-101', 'Wafer Preparation', '4', 'medium', 'PASS'],
        ['TC-102', 'Oxidation Process', '4', 'medium', 'PASS'],
        ['TC-103', 'Photolithography', '1', 'low', 'PASS'],
        ['TC-104', 'Etch Process', '4', 'medium', 'PASS'],
        ['TC-105', 'Doping Process', '4', 'medium', 'PASS'],
        ['TC-106', 'Ion Implantation', '4', 'medium', 'PASS'],
        ['TC-107', 'Thermal Diffusion', '4', 'medium', 'PASS'],
    ]
    test2_table = Table(test2_data, colWidths=[1.2*cm, 4*cm, 1.5*cm, 2*cm, 2*cm])
    test2_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.green),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    story.append(test2_table)
    story.append(Spacer(1, 20))

    # Test 4.3
    story.append(Paragraph("4.3 知识问答测试", subheading_style))
    test3_data = [
        ['ID', 'Question', 'Key Points', 'Status'],
        ['TC-201', 'Why monocrystalline Si?', 'Better electrical/mechanical properties', 'PASS'],
        ['TC-202', 'LOCOS drawbacks?', 'Beak effect, planarization, impurity redistribution', 'PASS'],
        ['TC-203', 'Beak effect cause?', 'SiO2 lateral diffusion + 2.2x volume expansion', 'PASS'],
        ['TC-204', 'How to improve beak?', 'PBL process, STI isolation', 'PASS'],
    ]
    test3_table = Table(test3_data, colWidths=[1.2*cm, 5*cm, 6*cm, 2*cm])
    test3_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.green),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
    ]))
    story.append(test3_table)
    story.append(PageBreak())

    # Section 5 - Statistics
    story.append(Paragraph("五、实验结果统计 / Statistics", heading_style))

    stats_data = [
        ['Metric / 指标', 'Count / 数量'],
        ['Source Files / 源文件总数', '10'],
        ['Concept Pages / 概念页面', '12 (7 Microelectronics + 5 TENG)'],
        ['Entity Pages / 实体页面', '7'],
        ['QA Test Pass Rate', '100% (4/4)'],
        ['System Health', 'Good (15 lint issues)'],
    ]
    stats_table = Table(stats_data, colWidths=[8*cm, 7*cm])
    stats_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.green),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(stats_table)
    story.append(Spacer(1, 30))

    # Section 6 - Knowledge Graph
    story.append(Paragraph("六、微电子工艺知识体系 / Knowledge Graph", heading_style))

    kg_text = """
                    [微电子工艺 Microelectronics]
                              |
            +--------+--------+-------+--------+
            |        |        |       |        |
         [晶圆]    [氧化]    [光刻]   [刻蚀]   [掺杂]
                                      /   \\
                                   [离子  [热扩
                                    注入]  散]
    """
    story.append(Paragraph(kg_text, code_style))
    story.append(PageBreak())

    # Section 7 - Conclusion
    story.append(Paragraph("七、结论与建议 / Conclusion", heading_style))

    story.append(Paragraph("7.1 实验结论", subheading_style))
    story.append(Paragraph("""
        [PASS] 知识库系统架构设计合理，三层分离清晰<br/>
        [PASS] 多格式文档摄入功能正常工作<br/>
        [PASS] 概念提取和实体识别功能有效<br/>
        [PASS] 知识问答能够正确溯源到来源文档<br/>
        [WARN] Lint 检查发现 15 个问题，需要修复
    """, normal_style))

    story.append(Paragraph("7.2 改进建议", subheading_style))
    story.append(Paragraph("""
        短期：修复 lint 报告中的死链和 frontmatter 问题<br/>
        中期：增强 LLM 驱动的概念提取准确性<br/>
        长期：实现增量编译和自动知识图谱更新
    """, normal_style))

    # Footer
    story.append(Spacer(1, 50))
    story.append(Paragraph(f"""
        <para alignment="center">
        ---<br/>
        报告生成时间：{today}<br/>
        知识库系统 v0.3.0 | Powered by Claude Code
        </para>
    """, normal_style))

    # Build PDF
    doc.build(story)
    print("PDF report generated successfully!")

if __name__ == '__main__':
    create_report()
