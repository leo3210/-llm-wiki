"""
Knowledge Base Export

Export knowledge base to various formats:
- Markdown (merged)
- HTML (with navigation)
- PDF (via HTML)
"""

import json
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any


class KnowledgeExporter:
    """
    知识库导出器

    支持格式：
    - Markdown: 合并所有页面为单个文件
    - HTML: 带导航的静态网站
    - PDF: 通过 HTML 转换
    - JSON: 结构化数据导出
    """

    def __init__(self, config=None):
        # Support running as script (python src/export.py) or module
        try:
            from .config import Config
        except ImportError:
            from config import Config
        self.config = config or Config()

    def parse_frontmatter(self, content: str) -> Optional[Dict]:
        """解析 YAML frontmatter"""
        match = re.match(r"^---\n(.*?)\n---\n", content, re.DOTALL)
        if not match:
            return None
        try:
            import yaml
            return yaml.safe_load(match.group(1))
        except yaml.YAMLError:
            return None

    def get_body(self, content: str) -> str:
        """获取正文（移除 frontmatter）"""
        match = re.match(r"^---\n.*?\n---\n(.*)", content, re.DOTALL)
        if match:
            return match.group(1)
        return content

    # ===== Markdown 导出 =====

    def export_markdown(
        self,
        output_path: str,
        include_toc: bool = True,
        filter_type: Optional[str] = None
    ) -> str:
        """
        导出为合并的 Markdown 文件

        Args:
            output_path: 输出文件路径
            include_toc: 是否包含目录
            filter_type: 按类型过滤（concept/entity/source/synthesis）
        """
        output_file = self.config.base_dir / output_path
        output_file.parent.mkdir(parents=True, exist_ok=True)

        sections = []

        # 标题
        title = f"# Knowledge Base Export\n\n**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        sections.append(title)

        # 目录
        if include_toc:
            toc = self._generate_toc()
            sections.append("## Table of Contents\n\n" + toc + "\n\n")

        # 按类型导出
        type_dirs = {
            "sources": self.config.sources_dir,
            "concepts": self.config.concepts_dir,
            "entities": self.config.entities_dir,
            "synthesis": self.config.synthesis_dir
        }

        for type_name, dir_path in type_dirs.items():
            if filter_type and type_name != filter_type:
                continue

            if not dir_path.exists():
                continue

            files = sorted(dir_path.glob("*.md"))

            if files:
                sections.append(f"\n---\n\n## {type_name.upper()}\n\n")

                for filepath in files:
                    content = filepath.read_text(encoding='utf-8')
                    fm = self.parse_frontmatter(content)
                    body = self.get_body(content)

                    # 文件标题
                    file_title = fm.get("title", filepath.stem) if fm else filepath.stem
                    sections.append(f"\n### {file_title}\n\n")

                    # 元数据
                    if fm:
                        meta = []
                        if fm.get("date"):
                            meta.append(f"Date: {fm['date']}")
                        if fm.get("tags"):
                            meta.append(f"Tags: {', '.join(fm['tags'])}")
                        if fm.get("confidence"):
                            meta.append(f"Confidence: {fm['confidence']}")
                        if meta:
                            sections.append("*" + " | ".join(meta) + "*\n\n")

                    sections.append(body + "\n\n")

        output_file.write_text("".join(sections), encoding='utf-8')
        return str(output_file)

    def _generate_toc(self) -> str:
        """生成目录"""
        toc = []

        type_dirs = {
            "Sources": self.config.sources_dir,
            "Concepts": self.config.concepts_dir,
            "Entities": self.config.entities_dir,
            "Synthesis": self.config.synthesis_dir
        }

        for type_name, dir_path in type_dirs.items():
            if dir_path.exists():
                files = sorted(dir_path.glob("*.md"))
                if files:
                    toc.append(f"- **{type_name}**")
                    for f in files:
                        fm = self.parse_frontmatter(f.read_text(encoding='utf-8'))
                        title = fm.get("title", f.stem) if fm else f.stem
                        toc.append(f"  - [{title}](#{self._slugify(f.stem)})")

        return "\n".join(toc)

    def _slugify(self, text: str) -> str:
        """转换为锚点格式"""
        text = text.lower()
        text = text.replace(" ", "-")
        return "".join(c for c in text if c.isalnum() or c == "-")

    # ===== HTML 导出 =====

    def export_html(self, output_path: str, template: Optional[str] = None) -> str:
        """
        导出为 HTML 网站

        Args:
            output_path: 输出目录
            template: 自定义 HTML 模板（可选）
        """
        output_dir = self.config.base_dir / output_path
        output_dir.mkdir(parents=True, exist_ok=True)

        # 收集所有页面
        pages = []

        for dir_path in [self.config.sources_dir, self.config.concepts_dir,
                         self.config.entities_dir, self.config.synthesis_dir]:
            if not dir_path.exists():
                continue

            for filepath in dir_path.glob("*.md"):
                content = filepath.read_text(encoding='utf-8')
                fm = self.parse_frontmatter(content)
                body = self.get_body(content)

                # Markdown 转 HTML（简单实现）
                html_body = self._markdown_to_html(body)

                pages.append({
                    "title": fm.get("title", filepath.stem) if fm else filepath.stem,
                    "type": self._get_page_type(filepath),
                    "content": html_body,
                    "file": filepath.stem,
                    "date": fm.get("date", "") if fm else ""
                })

        # 生成索引页
        index_html = self._generate_index_html(pages)
        (output_dir / "index.html").write_text(index_html, encoding='utf-8')

        # 生成各页面
        for page in pages:
            page_html = self._generate_page_html(page, pages)
            (output_dir / f"{page['file']}.html").write_text(page_html, encoding='utf-8')

        # 生成样式文件
        css_content = self._generate_css()
        (output_dir / "style.css").write_text(css_content, encoding='utf-8')

        return str(output_dir)

    def _markdown_to_html(self, markdown: str) -> str:
        """简单的 Markdown 转 HTML"""
        html = markdown

        # 标题
        html = re.sub(r'^###### (.+)$', r'<h6>\1</h6>', html, flags=re.MULTILINE)
        html = re.sub(r'^##### (.+)$', r'<h5>\1</h5>', html, flags=re.MULTILINE)
        html = re.sub(r'^#### (.+)$', r'<h4>\1</h4>', html, flags=re.MULTILINE)
        html = re.sub(r'^### (.+)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
        html = re.sub(r'^## (.+)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
        html = re.sub(r'^# (.+)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)

        # 列表
        html = re.sub(r'^- (.+)$', r'<li>\1</li>', html, flags=re.MULTILINE)

        # 粗体/斜体
        html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)
        html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)

        # 链接
        html = re.sub(r'\[([^\]]+)\]\(([^\)]+)\)', r'<a href="\2">\1</a>', html)

        # Wikilinks
        html = re.sub(r'\[\[([\w\-]+)\]\]', r'<a href="\1.html">\1</a>', html)

        return html

    def _get_page_type(self, filepath: Path) -> str:
        """获取页面类型"""
        path_str = str(filepath)
        if "/concepts/" in path_str:
            return "concept"
        elif "/entities/" in path_str:
            return "entity"
        elif "/sources/" in path_str:
            return "source"
        elif "/synthesis/" in path_str:
            return "synthesis"
        return "other"

    def _generate_index_html(self, pages: List[Dict]) -> str:
        """生成索引页 HTML"""
        today = datetime.now().strftime('%Y-%m-%d')

        # 按类型分组
        by_type = {}
        for page in pages:
            t = page["type"]
            if t not in by_type:
                by_type[t] = []
            by_type[t].append(page)

        nav_links = []
        for page in pages:
            nav_links.append(f'<li><a href="{page["file"]}.html">{page["title"]}</a></li>')

        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Knowledge Base</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header>
        <h1>📚 Knowledge Base</h1>
        <p>Generated on {today}</p>
    </header>

    <nav>
        <ul>
            {''.join(nav_links[:20])}
            {'<li>...</li>' if len(nav_links) > 20 else ''}
        </ul>
    </nav>

    <main>
        <section>
            <h2>Statistics</h2>
            <ul>
                <li>Total Pages: {len(pages)}</li>
                <li>Concepts: {len(by_type.get('concept', []))}</li>
                <li>Entities: {len(by_type.get('entity', []))}</li>
                <li>Sources: {len(by_type.get('source', []))}</li>
                <li>Synthesis: {len(by_type.get('synthesis', []))}</li>
            </ul>
        </section>

        <section>
            <h2>Browse by Type</h2>
            {''.join([f'<h3>{t.title()}s</h3><ul>' + ''.join([f'<li><a href="{p["file"]}.html">{p["title"]}</a></li>' for p in pages_list]) + '</ul>' for t, pages_list in by_type.items()])}
        </section>
    </main>

    <footer>
        <p>Generated by Karpathy Knowledge Base</p>
    </footer>
</body>
</html>
"""
        return html

    def _generate_page_html(self, page: Dict, all_pages: List[Dict]) -> str:
        """生成单个页面 HTML"""
        today = datetime.now().strftime('%Y-%m-%d')

        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{page["title"]}</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header>
        <a href="index.html">📚 Knowledge Base</a>
    </header>

    <nav class="breadcrumb">
        <a href="index.html">Home</a> &gt;
        <span>{page["type"].title()}</span> &gt;
        <span>{page["title"]}</span>
    </nav>

    <main>
        <article>
            <h1>{page["title"]}</h1>
            {page["content"]}
        </article>
    </main>

    <footer>
        <p>Generated on {today} by Karpathy Knowledge Base</p>
    </footer>
</body>
</html>
"""
        return html

    def _generate_css(self) -> str:
        """生成 CSS 样式"""
        return """
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; max-width: 1200px; margin: 0 auto; padding: 20px; background: #f5f5f5; }
header { background: #2c3e50; color: white; padding: 20px; margin-bottom: 20px; border-radius: 8px; }
header a { color: white; text-decoration: none; }
nav { background: white; padding: 15px; margin-bottom: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
nav ul { list-style: none; display: flex; flex-wrap: wrap; gap: 10px; }
nav a { color: #2c3e50; text-decoration: none; }
nav a:hover { text-decoration: underline; }
.breadcrumb { background: #ecf0f1; padding: 10px 15px; margin-bottom: 20px; border-radius: 4px; }
main { background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
article h1 { color: #2c3e50; margin-bottom: 20px; padding-bottom: 10px; border-bottom: 2px solid #3498db; }
article h2 { color: #34495e; margin: 30px 0 15px; }
article h3 { color: #7f8c8d; margin: 20px 0 10px; }
article li { margin-left: 20px; margin-bottom: 5px; }
article a { color: #3498db; }
section { margin-bottom: 30px; }
footer { text-align: center; padding: 20px; color: #7f8c8d; margin-top: 30px; }
"""

    # ===== PDF 导出 =====

    def export_pdf(self, output_path: str) -> str:
        """
        导出为 PDF（通过 HTML 转换）

        需要安装：pip install weasyprint 或 wkhtmltopdf
        """
        # 先导出 HTML
        html_dir = self.export_html("outputs/export_html")

        try:
            from weasyprint import HTML

            output_file = self.config.base_dir / output_path
            output_file.parent.mkdir(parents=True, exist_ok=True)

            HTML(filename=html_dir + "/index.html").write_pdf(str(output_file))
            return str(output_file)

        except ImportError:
            print("Warning: weasyprint not installed. Install with: pip install weasyprint")
            return f"HTML exported to {html_dir}, convert manually to PDF"

    # ===== JSON 导出 =====

    def export_json(self, output_path: str) -> str:
        """导出为结构化 JSON"""
        data = {
            "exported_at": datetime.now().isoformat(),
            "pages": []
        }

        for dir_path in [self.config.sources_dir, self.config.concepts_dir,
                         self.config.entities_dir, self.config.synthesis_dir]:
            if not dir_path.exists():
                continue

            for filepath in dir_path.glob("*.md"):
                content = filepath.read_text(encoding='utf-8')
                fm = self.parse_frontmatter(content)
                body = self.get_body(content)

                data["pages"].append({
                    "file": str(filepath.relative_to(self.config.base_dir)),
                    "type": self._get_page_type(filepath),
                    "frontmatter": fm or {},
                    "body": body
                })

        output_file = self.config.base_dir / output_path
        output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        return str(output_file)


def main():
    """命令行工具"""
    import argparse

    parser = argparse.ArgumentParser(description="Knowledge Base Exporter")
    parser.add_argument("--markdown", help="Export to Markdown file")
    parser.add_argument("--html", help="Export to HTML directory")
    parser.add_argument("--pdf", help="Export to PDF")
    parser.add_argument("--json", help="Export to JSON file")
    parser.add_argument("--type", choices=["source", "concept", "entity", "synthesis"],
                        help="Filter by type (Markdown only)")

    args = parser.parse_args()

    exporter = KnowledgeExporter()

    if args.markdown:
        output = exporter.export_markdown(args.markdown, filter_type=args.type)
        print(f"Markdown exported to: {output}")

    if args.html:
        output = exporter.export_html(args.html)
        print(f"HTML exported to: {output}")

    if args.pdf:
        output = exporter.export_pdf(args.pdf)
        print(f"PDF exported to: {output}")

    if args.json:
        output = exporter.export_json(args.json)
        print(f"JSON exported to: {output}")

    if not any([args.markdown, args.html, args.pdf, args.json]):
        parser.print_help()


if __name__ == "__main__":
    main()
