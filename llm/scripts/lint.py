#!/usr/bin/env python3
"""
Knowledge Base Linter

Performs 9 comprehensive checks on the wiki directory:
1. YAML frontmatter validity
2. Broken wikilinks
3. Index consistency
4. Stub pages detection
5. Near-duplicate concept names (Jaccard similarity)
6. SHA-256 integrity
7. Stale pages detection
8. Cross-language duplicates
9. Wikilink format validation

Output: wiki/outputs/lint-YYYY-MM-DD.md
"""

import os
import re
import hashlib
import yaml
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Set, Tuple
from collections import defaultdict


BASE_DIR = Path(__file__).parent.parent
WIKI_DIR = BASE_DIR / "wiki"
RAW_DIR = BASE_DIR / "raw"
OUTPUTS_DIR = BASE_DIR / "outputs"

SYSTEM_FILES = {"log.md", "index.md", "overview.md", "QUESTIONS.md"}


def get_all_wiki_files() -> List[Path]:
    """Get all .md files in wiki directory excluding templates."""
    files = []
    for root, _, filenames in os.walk(WIKI_DIR):
        if "templates" in root:
            continue
        for f in filenames:
            if f.endswith(".md"):
                files.append(Path(root) / f)
    return files


def parse_frontmatter(content: str) -> dict:
    """Parse YAML frontmatter from markdown content."""
    match = re.match(r"^---\n(.*?)\n---\n", content, re.DOTALL)
    if not match:
        return None
    try:
        return yaml.safe_load(match.group(1))
    except yaml.YAMLError:
        return None


def get_body_content(content: str) -> str:
    """Get markdown body after frontmatter."""
    match = re.match(r"^---\n.*?\n---\n(.*)", content, re.DOTALL)
    if match:
        return match.group(1)
    return content


def extract_wikilinks(content: str) -> List[str]:
    """Extract all [[wikilink]] targets from content."""
    return re.findall(r"\[\[([\w\-/]+?)\]\]", content)


def compute_sha256(filepath: Path) -> str:
    """Compute SHA-256 hash of a file."""
    if not filepath.exists():
        return None
    sha256_hash = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256_hash.update(chunk)
    return sha256_hash.hexdigest()


def jaccard_similarity(s1: str, s2: str) -> float:
    """Calculate Jaccard similarity between two strings."""
    set1 = set(s1.lower())
    set2 = set(s2.lower())
    if not set1 or not set2:
        return 0.0
    intersection = len(set1 & set2)
    union = len(set1 | set2)
    return intersection / union


def url_similarity(url1: str, url2: str) -> float:
    """Simple URL similarity check."""
    if not url1 or not url2:
        return 0.0
    return jaccard_similarity(url1, url2)


def slug_to_filename(slug: str) -> str:
    """Convert slug to filename."""
    return f"{slug}.md"


def check_1_frontmatter_validity() -> List[str]:
    """Check 1: YAML frontmatter validity."""
    issues = []
    for filepath in get_all_wiki_files():
        content = filepath.read_text(encoding="utf-8")
        fm = parse_frontmatter(content)
        if fm is None:
            issues.append(f"❌ {filepath.relative_to(WIKI_DIR)}: 缺少或无效的 YAML frontmatter")
        elif "type" not in fm:
            issues.append(f"⚠️ {filepath.relative_to(WIKI_DIR)}: frontmatter 缺少 type 字段")
        elif "date" not in fm:
            issues.append(f"⚠️ {filepath.relative_to(WIKI_DIR)}: frontmatter 缺少 date 字段")
    return issues


def check_2_broken_wikilinks() -> List[str]:
    """Check 2: Broken wikilinks."""
    issues = []
    existing_pages = set()

    # Build set of existing pages (without .md extension)
    for filepath in get_all_wiki_files():
        slug = filepath.stem
        existing_pages.add(slug)
        # Also add with subdirectory prefix
        rel_path = filepath.relative_to(WIKI_DIR)
        existing_pages.add(str(rel_path.with_suffix("")))

    # Check all wikilinks
    for filepath in get_all_wiki_files():
        content = filepath.read_text(encoding="utf-8")
        links = extract_wikilinks(content)

        for link in links:
            # Skip system files
            if link in ["log", "index", "overview", "QUESTIONS"]:
                continue
            # Skip output files
            if link.startswith("outputs/"):
                continue

            # Check if link exists
            link_target = link.split("/")[-1] if "/" in link else link
            if link_target not in existing_pages:
                issues.append(f"🔗 {filepath.relative_to(WIKI_DIR)}: 引用了不存在的页面 [[{link}]]")

    return issues


def check_3_index_consistency() -> List[str]:
    """Check 3: Index consistency."""
    issues = []
    index_file = WIKI_DIR / "index.md"

    if not index_file.exists():
        return issues

    content = index_file.read_text(encoding="utf-8")

    # Extract wikilinks from index
    linked_pages = extract_wikilinks(content)

    for page in linked_pages:
        if page.startswith("outputs/") or page in ["log", "overview", "QUESTIONS"]:
            continue
        # Find the actual file
        found = False
        for ext in [".md", ""]:
            for search_dir in [WIKI_DIR, WIKI_DIR / "sources", WIKI_DIR / "concepts",
                               WIKI_DIR / "entities", WIKI_DIR / "synthesis"]:
                test_path = search_dir / f"{page}{ext}"
                if test_path.exists():
                    found = True
                    break
            if found:
                break

        if not found:
            issues.append(f"📑 {page}: 在 index.md 中被引用但文件不存在")

    return issues


def check_4_stub_pages() -> List[str]:
    """Check 4: Stub pages (body < 100 characters)."""
    issues = []
    for filepath in get_all_wiki_files():
        # Skip system files
        if filepath.name in SYSTEM_FILES:
            continue

        content = filepath.read_text(encoding="utf-8")
        body = get_body_content(content)

        # Remove comments and whitespace for accurate count
        body_clean = re.sub(r"<!--.*?-->", "", body, flags=re.DOTALL)
        body_clean = body_clean.strip()

        if len(body_clean) < 100:
            issues.append(f"📄 {filepath.relative_to(WIKI_DIR)}: 空壳页面 (正文仅 {len(body_clean)} 字)")

    return issues


def check_5_near_duplicate_concepts() -> List[str]:
    """Check 5: Near-duplicate concept names (Jaccard > 0.7)."""
    issues = []
    concept_dir = WIKI_DIR / "concepts"

    if not concept_dir.exists():
        return issues

    concept_files = list(concept_dir.glob("*.md"))

    for i, f1 in enumerate(concept_files):
        for f2 in concept_files[i+1:]:
            slug1 = f1.stem
            slug2 = f2.stem

            similarity = jaccard_similarity(slug1, slug2)
            if similarity > 0.7:
                issues.append(f"🔄 {slug1} ↔ {slug2}: 名称相似度过高 (Jaccard={similarity:.2f})")

    return issues


def check_6_sha256_integrity() -> List[str]:
    """Check 6: SHA-256 integrity for raw files."""
    issues = []
    source_dir = WIKI_DIR / "sources"

    if not source_dir.exists():
        return issues

    for filepath in source_dir.glob("*.md"):
        content = filepath.read_text(encoding="utf-8")
        fm = parse_frontmatter(content)

        if fm is None:
            continue

        raw_file = fm.get("raw_file")
        stored_sha256 = fm.get("raw_sha256")

        if not raw_file or not stored_sha256:
            continue

        raw_path = BASE_DIR / raw_file
        if not raw_path.exists():
            issues.append(f"⚠️ {filepath.relative_to(WIKI_DIR)}: 原始文件 {raw_file} 不存在")
            continue

        current_sha256 = compute_sha256(raw_path)
        if current_sha256 != stored_sha256:
            issues.append(f"⚠️ SOURCE MODIFIED: {filepath.relative_to(WIKI_DIR)} - 原始文件哈希已变更")

    return issues


def check_7_stale_pages() -> List[str]:
    """Check 7: Stale pages based on domain_volatility."""
    issues = []
    concept_dir = WIKI_DIR / "concepts"

    if not concept_dir.exists():
        return issues

    today = datetime.now().date()

    # Volatility thresholds in days
    thresholds = {
        "high": 90,
        "medium": 180,
        "low": 365
    }

    for filepath in concept_dir.glob("*.md"):
        content = filepath.read_text(encoding="utf-8")
        fm = parse_frontmatter(content)

        if fm is None:
            continue

        volatility = fm.get("domain_volatility", "medium")
        last_reviewed = fm.get("last_reviewed")

        if not last_reviewed:
            issues.append(f"🕒 {filepath.relative_to(WIKI_DIR)}: 缺少 last_reviewed 字段")
            continue

        try:
            # Handle both string and date types
            if isinstance(last_reviewed, datetime):
                reviewed_date = last_reviewed.date()
            elif isinstance(last_reviewed, str):
                reviewed_date = datetime.strptime(last_reviewed, "%Y-%m-%d").date()
            else:
                reviewed_date = datetime.strptime(str(last_reviewed), "%Y-%m-%d").date()
            threshold = thresholds.get(volatility, 180)
            days_since_review = (today - reviewed_date).days

            if days_since_review > threshold:
                issues.append(f"🕒 {filepath.relative_to(WIKI_DIR)}: Stale 页面 (上次审查 {days_since_review} 天前，阈值={threshold}天)")
        except ValueError:
            issues.append(f"🕒 {filepath.relative_to(WIKI_DIR)}: last_reviewed 日期格式无效")

    return issues


def check_8_cross_language_duplicates() -> List[str]:
    """Check 8: Cross-language duplicates."""
    issues = []

    # Check 8a: Source URL similarity
    source_dir = WIKI_DIR / "sources"
    if source_dir.exists():
        source_files = list(source_dir.glob("*.md"))
        source_urls = {}

        for filepath in source_files:
            content = filepath.read_text(encoding="utf-8")
            fm = parse_frontmatter(content)
            if fm and fm.get("source_url"):
                source_urls[filepath.stem] = fm["source_url"]

        # Compare URLs
        checked_pairs = set()
        for slug1, url1 in source_urls.items():
            for slug2, url2 in source_urls.items():
                if slug1 >= slug2:
                    continue
                pair = (min(slug1, slug2), max(slug1, slug2))
                if pair in checked_pairs:
                    continue
                checked_pairs.add(pair)

                similarity = url_similarity(url1, url2)
                if similarity > 0.8:
                    issues.append(f"🌐 {slug1} ↔ {slug2}: 来源 URL 高度相似 ({similarity:.2f})")

    # Check 8b: Alias overlap between concepts
    concept_dir = WIKI_DIR / "concepts"
    if concept_dir.exists():
        concept_aliases = {}

        for filepath in concept_dir.glob("*.md"):
            content = filepath.read_text(encoding="utf-8")
            fm = parse_frontmatter(content)
            if fm and fm.get("aliases"):
                concept_aliases[filepath.stem] = set(fm["aliases"])

        # Check for overlapping aliases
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


def check_9_wikilink_format() -> List[str]:
    """Check 9: Wikilink format validation."""
    issues = []

    # Valid format: lowercase english letters and hyphens
    valid_pattern = re.compile(r"^[a-z][a-z0-9\-]*$")

    for filepath in get_all_wiki_files():
        # Skip template files
        if "templates" in str(filepath):
            continue

        content = filepath.read_text(encoding="utf-8")
        links = extract_wikilinks(content)

        for link in links:
            # Skip system files
            if link in ["log", "index", "overview", "QUESTIONS"]:
                continue
            # Skip paths with slashes (check only the filename part)
            link_name = link.split("/")[-1] if "/" in link else link

            # Check for non-ASCII characters (Chinese, etc.)
            if not link_name.isascii():
                issues.append(f"🔗 {filepath.relative_to(WIKI_DIR)}: 非英文 wikilink [[{link}]]")
            # Check for invalid characters (uppercase, underscores)
            elif not valid_pattern.match(link_name):
                if link_name != link_name.lower():
                    issues.append(f"🔗 {filepath.relative_to(WIKI_DIR)}: 驼峰命名 wikilink [[{link}]]")
                elif "_" in link_name:
                    issues.append(f"🔗 {filepath.relative_to(WIKI_DIR)}: 下划线命名 wikilink [[{link}]]")

    return issues


def generate_lint_report(issues_by_check: Dict[str, List[str]]) -> str:
    """Generate markdown lint report."""
    date_str = datetime.now().strftime("%Y-%m-%d")

    report = f"""---
type: lint-report
graph-excluded: true
date: {date_str}
---

# Lint Report - {date_str}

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

    # Detailed issues
    for check_name, issues in issues_by_check.items():
        if issues:
            report += f"## {check_name}\n\n"
            for issue in issues:
                report += f"- {issue}\n"
            report += "\n"

    if total_issues == 0:
        report += "## 🎉 All checks passed!\n"

    return report


def main():
    """Run all lint checks and generate report."""
    print("Running Knowledge Base Linter...")

    checks = [
        ("1. YAML Frontmatter 合法性", check_1_frontmatter_validity),
        ("2. Broken Wikilinks", check_2_broken_wikilinks),
        ("3. Index 一致性", check_3_index_consistency),
        ("4. Stub 页面", check_4_stub_pages),
        ("5. 近重复概念名称", check_5_near_duplicate_concepts),
        ("6. SHA-256 完整性", check_6_sha256_integrity),
        ("7. Stale 页面", check_7_stale_pages),
        ("8. 跨语言重复", check_8_cross_language_duplicates),
        ("9. Wikilink 格式规范", check_9_wikilink_format),
    ]

    issues_by_check = {}

    for check_name, check_func in checks:
        print(f"  Running: {check_name}...")
        issues = check_func()
        issues_by_check[check_name] = issues
        print(f"    Found {len(issues)} issue(s)")

    # Generate report
    report = generate_lint_report(issues_by_check)

    # Write report
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    report_file = OUTPUTS_DIR / f"lint-{datetime.now().strftime('%Y-%m-%d')}.md"
    report_file.write_text(report, encoding="utf-8")

    print(f"\n[OK] Lint report written to: {report_file}")
    print(f"   Total issues found: {sum(len(v) for v in issues_by_check.values())}")


if __name__ == "__main__":
    main()
