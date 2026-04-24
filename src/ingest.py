"""
Enhanced Document Ingestion

Support for multiple formats:
- Markdown (.md)
- PDF (.pdf) - with text extraction
- Web clips (HTML → Markdown)
- Images (.png, .jpg) - optional OCR
- PowerPoint (.pptx) - slide text extraction
"""

import hashlib
import json
import re
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, List


class Ingestor:
    """
    增强文档摄入器

    支持格式：
    - Markdown: 直接解析
    - PDF: 文本提取
    - HTML: 网页剪藏转 Markdown
    - Images: OCR 文本提取（可选）
    - PPTX: 幻灯片文本提取
    """

    def __init__(self, config=None):
        from .config import Config
        self.config = config or Config()

    def compute_sha256(self, filepath: Path) -> str:
        """计算文件的 SHA-256 哈希"""
        sha256_hash = hashlib.sha256()
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256_hash.update(chunk)
        return sha256_hash.hexdigest()

    def generate_slug(self, title: str) -> str:
        """从标题生成 slug（小写英文、连字符分隔）"""
        slug = title.lower()
        slug = slug.replace(" ", "-")
        while "--" in slug:
            slug = slug.replace("--", "-")
        slug = "".join(c for c in slug if c.isalnum() or c == "-")
        return slug.strip("-")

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

    def extract_title(self, content: str, filepath: Path) -> str:
        """从内容或文件名提取标题"""
        # 尝试从第一个 H1 标题提取
        match = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
        if match:
            return match.group(1).strip()

        # 从文件名推断
        name = filepath.stem
        return name.replace("-", " ").replace("_", " ").title()

    # ===== 多格式支持 =====

    def _read_markdown(self, filepath: Path) -> str:
        """读取 Markdown 文件"""
        return filepath.read_text(encoding="utf-8")

    def _read_pdf(self, filepath: Path) -> str:
        """
        读取 PDF 文件并提取文本

        需要安装：pip install pymupdf
        """
        try:
            import fitz  # PyMuPDF

            doc = fitz.open(filepath)
            text_parts = []

            for page in doc:
                text_parts.append(page.get_text())

            doc.close()
            return "\n\n".join(text_parts)

        except ImportError:
            print("Warning: PyMuPDF not installed. Install with: pip install pymupdf")
            return ""
        except Exception as e:
            print(f"Error reading PDF: {e}")
            return ""

    def _read_html(self, filepath: Path) -> str:
        """
        读取 HTML 文件并转换为 Markdown

        需要安装：pip install markdownify
        """
        try:
            from markdownify import markdownify as md

            html_content = filepath.read_text(encoding="utf-8")
            markdown_content = md(html_content)
            return markdown_content

        except ImportError:
            print("Warning: markdownify not installed. Install with: pip install markdownify")
            return ""
        except Exception as e:
            print(f"Error converting HTML: {e}")
            return ""

    def _read_pptx(self, filepath: Path) -> str:
        """
        读取 PPTX 文件并提取文本

        需要安装：pip install python-pptx
        """
        try:
            from pptx import Presentation

            prs = Presentation(filepath)
            slides_content = []

            for i, slide in enumerate(prs.slides, 1):
                slide_text = [f"## Slide {i}\n"]

                # 提取标题
                if slide.shapes.title:
                    slide_text.append(f"### {slide.shapes.title.text}\n")

                # 提取正文文本
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text:
                        slide_text.append(shape.text)

                slides_content.append("\n".join(slide_text))

            return "\n\n---\n\n".join(slides_content)

        except ImportError:
            print("Warning: python-pptx not installed. Install with: pip install python-pptx")
            return ""
        except Exception as e:
            print(f"Error reading PPTX: {e}")
            return ""

    def _read_image(self, filepath: Path, use_ocr: bool = False) -> str:
        """
        读取图片文件并提取文本（OCR）

        需要安装：
        - pip install pytesseract pillow
        - 系统安装 Tesseract OCR
        """
        if not use_ocr:
            # 仅返回文件元数据
            return f"![{filepath.name}]({filepath.relative_to(self.config.base_dir)})\n\n<!-- 图片文件，未启用 OCR -->"

        try:
            import pytesseract
            from PIL import Image

            img = Image.open(filepath)
            text = pytesseract.image_to_string(img, lang='chi_sim+eng')
            return f"![{filepath.name}]({filepath.relative_to(self.config.base_dir)})\n\n## OCR Text\n\n{text}"

        except ImportError:
            print("Warning: OCR dependencies not installed. Install with: pip install pytesseract pillow")
            return f"![{filepath.name}]({filepath.relative_to(self.config.base_dir)})\n\n<!-- OCR 不可用 -->"
        except Exception as e:
            print(f"Error reading image: {e}")
            return f"![{filepath.name}]({filepath.relative_to(self.config.base_dir)})\n\n<!-- 图片读取失败 -->"

    def read_file(self, filepath: Path, use_ocr: bool = False) -> str:
        """
        根据文件扩展名自动选择读取方式

        Args:
            filepath: 文件路径
            use_ocr: 是否对图片使用 OCR

        Returns:
            文件内容（文本或 Markdown）
        """
        ext = filepath.suffix.lower()

        if ext == ".md":
            return self._read_markdown(filepath)
        elif ext == ".pdf":
            return self._read_pdf(filepath)
        elif ext in [".html", ".htm"]:
            return self._read_html(filepath)
        elif ext == ".pptx":
            return self._read_pptx(filepath)
        elif ext in [".png", ".jpg", ".jpeg", ".gif", ".webp"]:
            return self._read_image(filepath, use_ocr)
        else:
            # 默认按文本读取
            try:
                return filepath.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                return ""

    def ingest_file(
        self,
        filepath: Path,
        source_url: Optional[str] = None,
        use_ocr: bool = False,
        force: bool = False
    ) -> Dict[str, Any]:
        """
        摄入单个文件（支持多格式）

        Args:
            filepath: 原始文件路径
            source_url: 来源 URL（可选，用于网页剪藏）
            use_ocr: 是否对图片使用 OCR
            force: 是否强制重新摄入

        Returns:
            摄入结果字典
        """
        filepath = Path(filepath)

        if not filepath.exists():
            return {"status": "error", "message": f"File not found: {filepath}"}

        # 计算 SHA-256
        sha256 = self.compute_sha256(filepath)

        # 读取内容（多格式支持）
        content = self.read_file(filepath, use_ocr=use_ocr)

        if not content:
            return {"status": "error", "message": f"Could not read content from {filepath}"}

        # 解析 frontmatter（如果有）
        fm = self.parse_frontmatter(content) or {}

        # 提取标题
        title = fm.get("title") or self.extract_title(content, filepath)

        # 生成 slug
        slug = self.generate_slug(title)

        # 检查是否已摄入
        source_file = self.config.sources_dir / f"{slug}.md"
        if source_file.exists() and not force:
            existing_fm = self.parse_frontmatter(source_file.read_text(encoding="utf-8"))
            if existing_fm and existing_fm.get("raw_sha256") == sha256:
                return {
                    "status": "skipped",
                    "message": f"Already ingested: {slug}",
                    "slug": slug
                }

        # 确定来源类型
        source_type = self._detect_source_type(filepath, fm)

        # 创建 source 页面
        source_content = self._create_source_page(
            title=title,
            slug=slug,
            filepath=filepath,
            sha256=sha256,
            source_url=source_url,
            content=content,
            fm=fm,
            source_type=source_type
        )

        # 写入文件
        source_file.parent.mkdir(parents=True, exist_ok=True)
        source_file.write_text(source_content, encoding="utf-8")

        return {
            "status": "success",
            "message": f"Ingested: {slug}",
            "slug": slug,
            "source_file": str(source_file),
            "format": filepath.suffix.lower()
        }

    def _detect_source_type(self, filepath: Path, fm: Dict) -> str:
        """检测来源类型"""
        if fm.get("type") == "personal-writing":
            return "personal"
        if "personal" in str(filepath):
            return "personal"
        if fm.get("type") == "pdf-reference":
            return "pdf"
        if filepath.suffix.lower() == ".pdf":
            return "pdf"
        if filepath.suffix.lower() in [".html", ".htm"]:
            return "webclip"
        return "external"

    def _create_source_page(
        self,
        title: str,
        slug: str,
        filepath: Path,
        sha256: str,
        source_url: Optional[str],
        content: str,
        fm: Dict,
        source_type: str
    ) -> str:
        """创建 source 页面内容"""
        today = datetime.now().strftime("%Y-%m-%d")
        # 使用绝对路径计算相对路径
        filepath_abs = filepath.resolve() if not filepath.is_absolute() else filepath
        base_dir_abs = self.config.base_dir.resolve()
        raw_file = str(filepath_abs.relative_to(base_dir_abs))

        # 构建 frontmatter
        frontmatter = f"""---
type: source
title: "{title}"
date: {today}
source_url: {source_url or ""}
domain: {"personal" if source_type == "personal" else "academic"}
author: {fm.get("author", "Unknown")}
tags: {fm.get("tags", [])}
processed: true
raw_file: {raw_file}
raw_sha256: {sha256}
last_verified: {today}
possibly_outdated: false
language: {"zh" if any(ord(c) > 127 for c in title) else "en"}
canonical_source: {fm.get("source", "")}
source_format: {filepath.suffix.lower()}
---
"""

        # 正文内容
        body = f"""
# {title}

## Summary

<!-- TODO: Add summary -->

## Key Points

<!-- TODO: Extract key points -->

## Pros

<!-- TODO: Extract pros -->

## Cons

<!-- TODO: Extract cons -->

## Concepts Extracted

<!-- TODO: Extract concepts -->

## Entities Extracted

<!-- TODO: Extract entities -->

## Contradictions

None identified

## My Notes

<!-- TODO: Add notes -->

---

## Raw Content

<!-- 以下是原始文件内容 -->

{content[:5000]}{"..." if len(content) > 5000 else ""}
"""

        return frontmatter + body

    def ingest_batch(self, filepaths: List[Path], use_ocr: bool = False) -> List[Dict]:
        """批量摄入文件"""
        results = []
        total = len(filepaths)

        print(f"Ingesting {total} files...")

        for i, filepath in enumerate(filepaths):
            result = self.ingest_file(filepath, use_ocr=use_ocr)
            results.append(result)
            print(f"[{i+1}/{total}] [{result['status']}] {result.get('message', '')}")

        return results

    def ingest_directory(
        self,
        directory: Path,
        recursive: bool = True,
        use_ocr: bool = False
    ) -> List[Dict]:
        """
        摄入整个目录

        Args:
            directory: 目录路径
            recursive: 是否递归子目录
            use_ocr: 是否对图片使用 OCR
        """
        directory = Path(directory)

        if not directory.exists():
            return []

        # 收集所有支持的文件
        extensions = [".md", ".pdf", ".html", ".htm", ".pptx", ".png", ".jpg", ".jpeg"]
        files = []

        if recursive:
            for ext in extensions:
                files.extend(directory.rglob(f"*{ext}"))
        else:
            for ext in extensions:
                files.extend(directory.glob(f"*{ext}"))

        return self.ingest_batch(files, use_ocr=use_ocr)


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description="Enhanced Document Ingestor")
    parser.add_argument("files", nargs="*", help="Files to ingest")
    parser.add_argument("--ocr", action="store_true", help="Use OCR for images")
    parser.add_argument("--force", action="store_true", help="Force re-ingest")
    parser.add_argument("--dir", help="Ingest entire directory")

    args = parser.parse_args()

    ingestor = Ingestor()

    if args.dir:
        results = ingestor.ingest_directory(Path(args.dir), use_ocr=args.ocr)
    elif args.files:
        results = ingestor.ingest_batch([Path(f) for f in args.files], use_ocr=args.ocr)
    else:
        parser.print_help()
        return

    # Summary
    success = sum(1 for r in results if r.get("status") == "success")
    skipped = sum(1 for r in results if r.get("status") == "skipped")
    errors = sum(1 for r in results if r.get("status") == "error")

    print(f"\n=== Summary ===")
    print(f"Success: {success}")
    print(f"Skipped: {skipped}")
    print(f"Errors: {errors}")


if __name__ == "__main__":
    main()
