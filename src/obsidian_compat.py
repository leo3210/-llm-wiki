"""
Obsidian Compatibility Utilities

Handle Obsidian-specific features like graph view, wikilinks, and frontmatter.
"""

import re
from pathlib import Path
from typing import List, Dict, Optional


class ObsidianCompat:
    """
    Obsidian 兼容性处理

    功能：
    1. 图谱节点中文显示配置
    2. Wikilink 格式验证
    3. Frontmatter 字段同步
    4. 系统文件过滤
    """

    def __init__(self, config=None):
        from .config import Config
        self.config = config or Config()

    def validate_wikilink(self, link: str) -> bool:
        """
        验证 wikilink 格式

        规则：必须是英文小写连字符格式
        ✅ [[value-investing]]
        ❌ [[价值投资]] [[ValueInvesting]] [[value_investing]]
        """
        # 排除系统文件
        if link in self.config.graph_excluded:
            return True

        # 检查是否包含非 ASCII 字符（中文等）
        if not link.isascii():
            return False

        # 检查格式：小写字母、数字、连字符
        pattern = re.compile(r"^[a-z][a-z0-9\-]*$")
        return bool(pattern.match(link))

    def find_broken_wikilinks(self, filepath: Path) -> List[str]:
        """查找文件中的无效 wikilinks"""
        content = filepath.read_text(encoding="utf-8")

        # 提取所有 wikilinks
        links = re.findall(r"\[\[([\w\-/]+?)\]\]", content)

        broken = []
        for link in links:
            # 跳过系统文件
            if link in self.config.graph_excluded:
                continue
            # 跳过 outputs 目录
            if link.startswith("outputs/"):
                continue

            # 检查目标文件是否存在
            link_name = link.split("/")[-1]
            found = False

            for search_dir in [
                self.config.wiki_dir,
                self.config.sources_dir,
                self.config.concepts_dir,
                self.config.entities_dir,
                self.config.synthesis_dir
            ]:
                if (search_dir / f"{link_name}.md").exists():
                    found = True
                    break

            if not found:
                broken.append(link)

        return broken

    def get_graph_excluded_pattern(self) -> str:
        """获取图谱排除文件的搜索模式"""
        return "-graph-excluded:true"

    def sync_frontmatter_title(self, filepath: Path) -> bool:
        """
        同步 frontmatter title 到 H1 标题

        确保图谱显示正确的中文名称
        """
        content = filepath.read_text(encoding="utf-8")

        # 解析 frontmatter
        match = re.match(r"^---\n(.*?)\n---\n", content, re.DOTALL)
        if not match:
            return False

        import yaml
        try:
            fm = yaml.safe_load(match.group(1))
        except yaml.YAMLError:
            return False

        title = fm.get("title")
        if not title:
            return False

        # 查找并更新 H1 标题
        h1_match = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
        if h1_match:
            current_h1 = h1_match.group(1).strip()
            # 如果 H1 已经是中文，跳过
            if not current_h1.isascii():
                return False

            # 更新 H1
            new_h1 = f"# {title}"
            content = re.sub(r"^#\s+.+$", new_h1, content, flags=re.MULTILINE)
            filepath.write_text(content, encoding="utf-8")
            return True

        return False

    def fix_all_wikilinks(self) -> Dict[str, List[str]]:
        """批量修复所有 wikilinks"""
        results = {"fixed": [], "skipped": []}

        for filepath in self.config.wiki_dir.glob("**/*.md"):
            if filepath.name in self.config.graph_excluded:
                continue

            broken = self.find_broken_wikilinks(filepath)
            if broken:
                results["skipped"].extend([f"{filepath.name}: {link}" for link in broken])

        return results

    def generate_graph_settings(self) -> str:
        """生成 Obsidian 图谱配置建议"""
        return f"""# Obsidian 图谱配置

## 方法一：使用插件
安装插件：**Frontmatter Title** 或 **Various Complements**

## 方法二：原生配置
1. 设置 → 外观 → 关闭「显示文件名」
2. 图谱将使用 H1 标题作为节点名称

## 过滤系统文件
在图谱视图中输入搜索条件：
```
{self.get_graph_excluded_pattern()}
```

## 排除的文件
以下文件不会出现在图谱中：
{chr(10).join('- ' + f for f in self.config.graph_excluded)}
"""

    def create_obsidian_config(self, output_path: Optional[str] = None):
        """创建 Obsidian 配置文件"""
        config_content = self.generate_graph_settings()

        if output_path:
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)
            output_file.write_text(config_content, encoding="utf-8")

        return config_content


def main():
    """命令行工具"""
    import argparse
    parser = argparse.ArgumentParser(description="Obsidian Compatibility Tools")
    parser.add_argument("--check-links", action="store_true", help="检查无效 wikilinks")
    parser.add_argument("--graph-settings", action="store_true", help="输出图谱配置")

    args = parser.parse_args()

    obsidian = ObsidianCompat()

    if args.check_links:
        results = obsidian.fix_all_wikilinks()
        if results["fixed"]:
            print("Fixed links:")
            for link in results["fixed"]:
                print(f"  - {link}")
        if results["skipped"]:
            print("Broken links (manual fix required):")
            for link in results["skipped"]:
                print(f"  - {link}")

    if args.graph_settings:
        print(obsidian.generate_graph_settings())

    if not args.check_links and not args.graph_settings:
        parser.print_help()


if __name__ == "__main__":
    main()
