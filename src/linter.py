#!/usr/bin/env python3
"""
Knowledge Base Linter

Performs 9 comprehensive checks on the wiki directory.
Output: outputs/lint-YYYY-MM-DD.md
"""

import os
import re
import hashlib
import yaml
from pathlib import Path
from datetime import datetime
from typing import Dict, List


def get_config():
    """Get config module"""
    try:
        from .config import Config
        return Config()
    except ImportError:
        import sys
        sys.path.insert(0, os.path.dirname(__file__))
        from config import Config
        return Config()


class KnowledgeLinter:
    """知识库健康检查器"""

    def __init__(self, config=None):
        self.config = config or get_config()
        self.wiki_dir = self.config.wiki_dir
        self.outputs_dir = self.config.outputs_dir

    def get_all_wiki_files(self) -> List[Path]:
        """获取所有 wiki 文件（排除 templates）"""
        files = []
        for root, _, filenames in os.walk(self.wiki_dir):
            if "templates" in root:
                continue
            for f in filenames:
                if f.endswith(".md"):
                    files.append(Path(root) / f)
        return files

    def parse_frontmatter(self, content: str) -> dict:
        """解析 YAML frontmatter"""
        match = re.match(r"^---\n(.*?)\n---\n", content, re.DOTALL)
        if not match:
            return None
        try:
            return yaml.safe_load(match.group(1))
        except yaml.YAMLError:
            return None

    def get_body_content(self, content: str) -> str:
        """获取正文内容"""
        match = re.match(r"^---\n.*?\n---\n(.*)", content, re.DOTALL)
        if match:
            return match.group(1)
        return content

    def extract_wikilinks(self, content: str) -> List[str]:
        """提取 wikilinks"""
        return re.findall(r"\[\[([\w\-/]+?)\]\]", content)

    def compute_sha256(self, filepath: Path) -> str:
        """计算 SHA-256 哈希"""
        if not filepath.exists():
            return None
        sha256_hash = hashlib.sha256()
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256_hash.update(chunk)
        return sha256_hash.hexdigest()

    def jaccard_similarity(self, s1: str, s2: str) -> float:
        """计算 Jaccard 相似度"""
        set1 = set(s1.lower())
        set2 = set(s2.lower())
        if not set1 or not set2:
            return 0.0
        return len(set1 & set2) / len(set1 | set2)

    # ===== 9 项检查 =====

    def check_1_frontmatter_validity(self) -> List[str]:
        """Check 1: YAML Frontmatter 合法性"""
        issues = []
        for filepath in self.get_all_wiki_files():
            content = filepath.read_text(encoding="utf-8")
            fm = self.parse_frontmatter(content)
            if fm is None:
                issues.append(f"❌ {filepath.name}: 缺少或无效的 YAML frontmatter")
            elif "type" not in fm:
                issues.append(f"⚠️ {filepath.name}: frontmatter 缺少 type 字段")
            elif "date" not in fm:
                issues.append(f"⚠️ {filepath.name}: frontmatter 缺少 date 字段")
        return issues

    def check_2_broken_wikilinks(self) -> List[str]:
        """Check 2: Broken Wikilinks"""
        issues = []
        existing_pages = set()

        for filepath in self.get_all_wiki_files():
            slug = filepath.stem
            existing_pages.add(slug)

        for filepath in self.get_all_wiki_files():
            content = filepath.read_text(encoding="utf-8")
            links = self.extract_wikilinks(content)

            for link in links:
                if link in self.config.graph_excluded:
                    continue
                if link.startswith("outputs/"):
                    continue

                link_target = link.split("/")[-1] if "/" in link else link
                if link_target not in existing_pages:
                    issues.append(f"🔗 {filepath.name}: 引用了不存在的页面 [[{link}]]")

        return issues

    def check_3_index_consistency(self) -> List[str]:
        """Check 3: Index 一致性"""
        issues = []
        index_file = self.wiki_dir / "index.md"

        if not index_file.exists():
            return issues

        content = index_file.read_text(encoding="utf-8")
        linked_pages = self.extract_wikilinks(content)

        for page in linked_pages:
            if page.startswith("outputs/") or page in self.config.graph_excluded:
                continue

            found = False
            for search_dir in [self.wiki_dir, self.config.sources_dir,
                               self.config.concepts_dir, self.config.entities_dir]:
                if (search_dir / f"{page}.md").exists():
                    found = True
                    break

            if not found:
                issues.append(f"📑 {page}: 在 index.md 中被引用但文件不存在")

        return issues

    def check_4_stub_pages(self) -> List[str]:
        """Check 4: Stub 页面"""
        issues = []
        for filepath in self.get_all_wiki_files():
            if filepath.name in self.config.graph_excluded:
                continue

            content = filepath.read_text(encoding="utf-8")
            body = self.get_body_content(content)
            body_clean = re.sub(r"<!--.*?-->", "", body, flags=re.DOTALL).strip()

            if len(body_clean) < self.config.stub_threshold:
                issues.append(f"📄 {filepath.name}: 空壳页面 (正文仅 {len(body_clean)} 字)")

        return issues

    def check_5_near_duplicate_concepts(self) -> List[str]:
        """Check 5: 近重复概念名称"""
        issues = []

        if not self.config.concepts_dir.exists():
            return issues

        concept_files = list(self.config.concepts_dir.glob("*.md"))

        for i, f1 in enumerate(concept_files):
            for f2 in concept_files[i+1:]:
                similarity = self.jaccard_similarity(f1.stem, f2.stem)
                if similarity > self.config.jaccard_threshold:
                    issues.append(f"🔄 {f1.stem} ↔ {f2.stem}: 名称相似度过高 (Jaccard={similarity:.2f})")

        return issues

    def check_6_sha256_integrity(self) -> List[str]:
        """Check 6: SHA-256 完整性"""
        issues = []

        if not self.config.sources_dir.exists():
            return issues

        for filepath in self.config.sources_dir.glob("*.md"):
            content = filepath.read_text(encoding="utf-8")
            fm = self.parse_frontmatter(content)

            if fm is None:
                continue

            raw_file = fm.get("raw_file")
            stored_sha256 = fm.get("raw_sha256")

            if not raw_file or not stored_sha256:
                continue

            raw_path = self.config.base_dir / raw_file
            if not raw_path.exists():
                issues.append(f"⚠️ {filepath.name}: 原始文件 {raw_file} 不存在")
                continue

            current_sha256 = self.compute_sha256(raw_path)
            if current_sha256 != stored_sha256:
                issues.append(f"⚠️ SOURCE MODIFIED: {filepath.name} - 原始文件哈希已变更")

        return issues

    def check_7_stale_pages(self) -> List[str]:
        """Check 7: Stale 页面"""
        issues = []
        today = datetime.now().date()

        if not self.config.concepts_dir.exists():
            return issues

        for filepath in self.config.concepts_dir.glob("*.md"):
            content = filepath.read_text(encoding="utf-8")
            fm = self.parse_frontmatter(content)

            if fm is None:
                continue

            volatility = fm.get("domain_volatility", "medium")
            last_reviewed = fm.get("last_reviewed")

            if not last_reviewed:
                issues.append(f"🕒 {filepath.name}: 缺少 last_reviewed 字段")
                continue

            try:
                reviewed_date = datetime.strptime(str(last_reviewed), "%Y-%m-%d").date()
                threshold = self.config.stale_thresholds.get(volatility, 180)
                days_since_review = (today - reviewed_date).days

                if days_since_review > threshold:
                    issues.append(f"🕒 {filepath.name}: Stale 页面 (上次审查 {days_since_review} 天前)")
            except ValueError:
                issues.append(f"🕒 {filepath.name}: last_reviewed 日期格式无效")

        return issues

    def check_8_cross_language_duplicates(self) -> List[str]:
        """Check 8: 跨语言重复"""
        issues = []

        # 检查 concept aliases 重叠
        if self.config.concepts_dir.exists():
            concept_aliases = {}

            for filepath in self.config.concepts_dir.glob("*.md"):
                content = filepath.read_text(encoding="utf-8")
                fm = self.parse_frontmatter(content)
                if fm and fm.get("aliases"):
                    concept_aliases[filepath.stem] = set(fm["aliases"])

            checked_pairs = set()
            for slug1, aliases1 in concept_aliases.items():
                for slug2, aliases2 in concept_aliases.items():
                    if slug1 >= slug2:
                        continue
                    pair = (min(slug1, slug2), max(slug1, slug2))
                    if pair in checked_pairs:
                        continue
                    checked_pairs.add(pair)

                    overlap = aliases1 & aliases2
                    if overlap:
                        issues.append(f"🏷️ {slug1} ↔ {slug2}: 共享别名 {overlap}")

        return issues

    def check_9_wikilink_format(self) -> List[str]:
        """Check 9: Wikilink 格式规范"""
        issues = []
        valid_pattern = re.compile(r"^[a-z][a-z0-9\-]*$")

        for filepath in self.get_all_wiki_files():
            if "templates" in str(filepath):
                continue

            content = filepath.read_text(encoding="utf-8")
            links = self.extract_wikilinks(content)

            for link in links:
                if link in self.config.graph_excluded:
                    continue

                link_name = link.split("/")[-1] if "/" in link else link

                if not link_name.isascii():
                    issues.append(f"🔗 {filepath.name}: 非英文 wikilink [[{link}]]")
                elif not valid_pattern.match(link_name):
                    if link_name != link_name.lower():
                        issues.append(f"🔗 {filepath.name}: 驼峰命名 wikilink [[{link}]]")
                    elif "_" in link_name:
                        issues.append(f"🔗 {filepath.name}: 下划线命名 wikilink [[{link}]]")

        return issues

    def check_10_isolated_concepts(self) -> List[str]:
        """Check 10: 孤立概念检测 (source_count = 1 且超过 30 天)"""
        issues = []
        today = datetime.now().date()

        if not self.config.concepts_dir.exists():
            return issues

        for filepath in self.config.concepts_dir.glob("*.md"):
            content = filepath.read_text(encoding="utf-8")
            fm = self.parse_frontmatter(content)

            if fm is None:
                continue

            source_count = fm.get("source_count", 0)
            created_date = fm.get("date")

            if source_count == 1 and created_date:
                try:
                    created = datetime.strptime(str(created_date), "%Y-%m-%d").date()
                    days_old = (today - created).days
                    if days_old > 30:
                        issues.append(f"🔍 孤立概念：{filepath.name} (仅 1 个来源，已创建 {days_old} 天)")
                except ValueError:
                    pass

        return issues

    def check_11_contradictions(self) -> List[str]:
        """Check 11: 矛盾陈述检测"""
        issues = []

        # 检查所有包含 Contradictions 节的页面
        for filepath in self.get_all_wiki_files():
            content = filepath.read_text(encoding="utf-8")

            # 查找 Contradictions 节
            contradiction_match = re.search(r'## Contradictions\n+(.+?)(?=\n##|\Z)', content, re.DOTALL)
            if contradiction_match:
                contradiction_section = contradiction_match.group(1).strip()
                # 跳过空值或默认值
                if contradiction_section and contradiction_section.lower() not in ['none identified', '', '- none identified']:
                    issues.append(f"⚠️ 矛盾陈述：{filepath.name} 存在未解决的矛盾")

        return issues

    def check_12_orphan_concepts(self) -> List[str]:
        """Check 12: 无链接概念（未被任何其他页面引用）"""
        issues = []

        if not self.config.concepts_dir.exists():
            return issues

        # 收集所有概念 slug
        concept_slugs = set(f.stem for f in self.config.concepts_dir.glob("*.md"))

        # 收集所有被引用的概念
        referenced = set()
        for filepath in self.get_all_wiki_files():
            content = filepath.read_text(encoding="utf-8")
            links = self.extract_wikilinks(content)
            for link in links:
                link_name = link.split("/")[-1] if "/" in link else link
                if link_name in concept_slugs:
                    referenced.add(link_name)

        # 找出未被引用的概念
        for slug in concept_slugs:
            if slug not in referenced:
                issues.append(f"🔍 孤立概念：{slug} (未被任何其他页面引用)")

        return issues

    def run_lint(self) -> Dict[str, List[str]]:
        """运行所有 lint 检查"""
        checks = [
            ("1. YAML Frontmatter 合法性", self.check_1_frontmatter_validity),
            ("2. Broken Wikilinks", self.check_2_broken_wikilinks),
            ("3. Index 一致性", self.check_3_index_consistency),
            ("4. Stub 页面", self.check_4_stub_pages),
            ("5. 近重复概念名称", self.check_5_near_duplicate_concepts),
            ("6. SHA-256 完整性", self.check_6_sha256_integrity),
            ("7. Stale 页面", self.check_7_stale_pages),
            ("8. 跨语言重复", self.check_8_cross_language_duplicates),
            ("9. Wikilink 格式规范", self.check_9_wikilink_format),
            ("10. 孤立概念检测", self.check_10_isolated_concepts),
            ("11. 矛盾陈述检测", self.check_11_contradictions),
            ("12. 无链接概念", self.check_12_orphan_concepts),
        ]

        issues_by_check = {}
        print("Running Knowledge Base Linter...")

        for check_name, check_func in checks:
            print(f"  Running: {check_name}...")
            issues = check_func()
            issues_by_check[check_name] = issues
            print(f"    Found {len(issues)} issue(s)")

        # Generate report
        self._generate_report(issues_by_check)

        return issues_by_check

    def _generate_report(self, issues_by_check: Dict[str, List[str]]) -> Path:
        """生成 lint 报告"""
        today = datetime.now().strftime("%Y-%m-%d")
        report_file = self.outputs_dir / f"lint-{today}.md"

        report = f"""---
type: lint-report
graph-excluded: true
date: {today}
---

# Lint Report - {today}

## Summary

| Check | Status | Issues |
|-------|--------|--------|
"""

        total_issues = 0
        for check_name, issues in issues_by_check.items():
            status = "✅" if not issues else "❌"
            count = len(issues)
            total_issues += count
            report += f"| {check_name} | {status} | {count} |\n"

        report += f"\n**Total Issues: {total_issues}**\n\n"

        for check_name, issues in issues_by_check.items():
            if issues:
                report += f"## {check_name}\n\n"
                for issue in issues:
                    report += f"- {issue}\n"
                report += "\n"

        if total_issues == 0:
            report += "## 🎉 All checks passed!\n"

        report_file.parent.mkdir(parents=True, exist_ok=True)
        report_file.write_text(report, encoding="utf-8")

        print(f"\n[OK] Lint report written to: {report_file}")
        print(f"   Total issues found: {total_issues}")

        return report_file


def run_lint():
    """便捷函数：运行 lint"""
    linter = KnowledgeLinter()
    linter.run_lint()


if __name__ == "__main__":
    run_lint()
