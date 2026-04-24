"""
Knowledge Compiler

Core module: Compile raw documents into structured wiki pages.
Uses LLM-based compilation with structured prompts.
"""

import re
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple


# ===== Compilation Prompt (Core) =====

COMPILATION_PROMPT = """
你是一个知识编译器。请将以下原始资料整理成结构化的 Markdown 知识库。

## 任务要求：

1. **实体识别**：提取所有重要概念、人名、术语，创建独立页面
2. **自动链接**：使用 [[双向链接]] 语法连接相关概念
3. **层级结构**：
   - 每个实体一个 Markdown 文件
   - Frontmatter 包含：title, date, tags, sources
   - 正文包含：摘要、详细说明、相关链接、待探索问题
4. **冲突处理**：如果多个来源信息矛盾，保留并标注争议点
5. **索引生成**：创建 README.md 作为知识库入口

## 输出格式示例：

```markdown
---
title: "注意力机制"
date: 2026-04-08
tags: ["深度学习", "Transformer"]
sources: ["attention-is-all-you-need.pdf", "karpathy-lecture.md"]
---

# 注意力机制

## 摘要
一种在 [[深度学习]] 中让模型关注输入特定部分的机制...

## 详细说明
...

## 相关概念
- [[Transformer]]
- [[自注意力]]
- [[BERT]]

## 待探索
- [ ] 与 RNN 的详细对比
```

## 输入资料：

{source_content}

## 请输出：

1. 识别出的概念列表（JSON 格式）
2. 识别出的实体列表（JSON 格式）
3. 概念之间的关系（JSON 格式）
4. 检测到的矛盾点（如有）
"""


class KnowledgeCompiler:
    """
    知识编译器

    核心功能：
    1. 从 source 页面提取概念和实体
    2. 创建/更新 concept 和 entity 页面
    3. 维护 Evolution Log
    4. 概念名称对齐（aliases 匹配）
    5. LLM 驱动的智能编译
    """

    def __init__(self, config=None):
        from .config import Config
        self.config = config or Config()

    def extract_concepts(self, source_content: str) -> List[Dict]:
        """
        从 source 内容提取概念

        使用 LLM 进行智能提取（支持中文术语识别和定义生成）
        """
        # 尝试使用 LLM 提取
        concepts = self._extract_concepts_with_llm(source_content)
        if concepts:
            return concepts

        # LLM 不可用时的回退方案
        return self._extract_concepts_fallback(source_content)

    def _extract_concepts_with_llm(self, source_content: str) -> List[Dict]:
        """使用 LLM 提取概念"""
        try:
            # 构建提示
            prompt = COMPILATION_PROMPT.format(source_content=source_content[:5000])

            # 调用 LLM
            response = self._call_llm(prompt)

            # 解析响应（期望包含 JSON 格式的概念列表）
            concepts = self._parse_concepts_from_response(response)
            return concepts

        except Exception as e:
            print(f"LLM concept extraction failed: {e}")
            return []

    def _extract_concepts_fallback(self, source_content: str) -> List[Dict]:
        """回退方案：基于规则的概念提取"""
        concepts = []

        # 匹配可能的术语（大写开头、中文术语）
        en_matches = re.findall(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b', source_content)
        cn_matches = re.findall(r'([^\s]{2,8} (?:机制 | 原理 | 方法 | 技术 | 模型 | 系统 | 传感器 | 发电机))', source_content)

        for match in set(en_matches + cn_matches):
            if len(match) > 3:
                concepts.append({
                    "name_cn": match if any(ord(c) > 127 for c in match) else "",
                    "name_en": match if all(ord(c) < 127 for c in match) else "",
                    "definition": "",
                    "key_points": []
                })

        return concepts

    def _call_llm(self, prompt: str) -> str:
        """调用 LLM API"""
        if self.config.llm_provider == "claude" and self.config.anthropic_api_key:
            try:
                from anthropic import Anthropic
                client = Anthropic(api_key=self.config.anthropic_api_key)
                response = client.messages.create(
                    model=self.config.claude_model,
                    max_tokens=2000,
                    messages=[{"role": "user", "content": prompt}]
                )
                return response.content[0].text
            except ImportError:
                pass

        if self.config.llm_provider == "openai" and self.config.openai_api_key:
            try:
                from openai import OpenAI
                client = OpenAI(api_key=self.config.openai_api_key)
                response = client.chat.completions.create(
                    model=self.config.openai_model,
                    max_tokens=2000,
                    messages=[{"role": "user", "content": prompt}]
                )
                return response.choices[0].message.content
            except ImportError:
                pass

        if self.config.llm_provider == "ollama":
            try:
                import ollama
                response = ollama.chat(model=self.config.ollama_model, messages=[{"role": "user", "content": prompt}])
                return response['message']['content']
            except ImportError:
                pass

        raise RuntimeError("LLM provider not configured")

    def _parse_concepts_from_response(self, response: str) -> List[Dict]:
        """从 LLM 响应中解析概念列表"""
        concepts = []

        # 尝试提取 JSON 块
        json_match = re.search(r'```json\s*(.+?)\s*```', response, re.DOTALL)
        if json_match:
            try:
                data = json.loads(json_match.group(1))
                if isinstance(data, list):
                    for item in data:
                        concepts.append({
                            "name_cn": item.get("name_cn", ""),
                            "name_en": item.get("name_en", ""),
                            "definition": item.get("definition", ""),
                            "key_points": item.get("key_points", [])
                        })
            except json.JSONDecodeError:
                pass

        return concepts

    def extract_entities(self, source_content: str) -> List[Dict]:
        """
        从 source 内容提取实体

        使用 LLM 进行智能提取（人名、机构、论文、工具等）
        """
        entities = self._extract_entities_with_llm(source_content)
        if entities:
            return entities

        return self._extract_entities_fallback(source_content)

    def _extract_entities_with_llm(self, source_content: str) -> List[Dict]:
        """使用 LLM 提取实体"""
        # 实体提取提示
        prompt = f"""
请从以下文本中提取所有实体（人名、机构、论文、工具等）：

{source_content[:5000]}

请以 JSON 数组格式输出，每个实体包含：
- name: 实体名称
- type: 类型 (person/organization/paper/tool)
- description: 简短描述
"""
        try:
            response = self._call_llm(prompt)
            json_match = re.search(r'```json\s*(.+?)\s*```', response, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group(1))
                if isinstance(data, list):
                    return [
                        {
                            "name": item.get("name", ""),
                            "type": item.get("type", "person"),
                            "description": item.get("description", "")
                        }
                        for item in data
                    ]
        except Exception as e:
            print(f"LLM entity extraction failed: {e}")

        return []

    def _extract_entities_fallback(self, source_content: str) -> List[Dict]:
        """回退方案：基于规则的实体提取"""
        entities = []

        # 匹配人名（大写 + 大写模式）
        person_matches = re.findall(r'\b([A-Z][a-z]+\s+[A-Z][a-z]+)\b', source_content)
        for name in set(person_matches):
            entities.append({"name": name, "type": "person", "description": ""})

        return entities

    def normalize_concept_name(self, name: str) -> str:
        """
        将概念名称规范化为 slug

        示例：
        - "第一性原理" → "first-principles-thinking"
        - "Attention Mechanism" → "attention-mechanism"
        """
        # 中文概念映射（需要扩展）
        cn_to_en = {
            "第一性原理": "first-principles-thinking",
            "摩擦纳米发电机": "triboelectric-nanogenerator",
            "液态金属": "liquid-metal",
            "编码电极": "coded-electrode",
            "自供能传感器": "self-powered-sensor",
        }

        if name in cn_to_en:
            return cn_to_en[name]

        # 英文转 slug
        slug = name.lower()
        slug = slug.replace(" ", "-")
        slug = "".join(c for c in slug if c.isalnum() or c == "-")
        return slug.strip("-")

    def check_alias_match(self, concept_name: str) -> Optional[Path]:
        """
        检查概念名称是否匹配已有页面的 aliases

        Returns:
            匹配的页面路径，或 None
        """
        import yaml

        for filepath in self.config.concepts_dir.glob("*.md"):
            content = filepath.read_text(encoding="utf-8")
            match = re.match(r"^---\n(.*?)\n---\n", content, re.DOTALL)
            if match:
                try:
                    fm = yaml.safe_load(match.group(1))
                    aliases = fm.get("aliases", [])

                    # 检查是否匹配
                    if concept_name in aliases or concept_name.lower() in [a.lower() for a in aliases]:
                        return filepath
                except yaml.YAMLError:
                    continue

        return None

    def create_concept_page(
        self,
        name_cn: str,
        name_en: str,
        definition: str,
        key_points: List[str],
        source_slug: str,
        incremental: bool = True,
        related_links: Optional[List[str]] = None,
        contradictions: Optional[List[Dict]] = None
    ) -> Tuple[Path, bool]:
        """
        创建概念页面

        Args:
            name_cn: 中文名称
            name_en: 英文名称
            definition: 定义
            key_points: 关键点列表
            source_slug: 来源文件 slug
            incremental: 是否增量更新
            related_links: 相关链接列表
            contradictions: 矛盾点列表

        Returns:
            (页面路径，是否为新创建)
        """
        today = datetime.now().strftime("%Y-%m-%d")
        slug = self.normalize_concept_name(name_en) or self.normalize_concept_name(name_cn)

        # 检查是否已存在
        concept_file = self.config.concepts_dir / f"{slug}.md"
        if concept_file.exists():
            if incremental:
                self.update_concept_page(concept_file, source_slug)
                return (concept_file, False)

        # 检查 aliases 匹配
        matched = self.check_alias_match(name_cn) or self.check_alias_match(name_en)
        if matched:
            if incremental:
                self.update_concept_page(matched, source_slug)
                return (matched, False)

        # 创建新页面
        frontmatter = f"""---
type: concept
title: "{name_cn}"
date: {today}
updated: {today}
tags: []
source_count: 1
confidence: low
domain_volatility: medium
last_reviewed: {today}
aliases: ["{name_en}", "{name_cn}"]
---
"""

        # 构建相关链接部分
        related_links_section = ""
        if related_links:
            related_links_section = "\n## Related Concepts\n\n"
            for link in related_links:
                related_links_section += f"- [[{link}]]\n"

        # 构建矛盾点部分
        contradictions_section = "\n## Contradictions\n\n"
        if contradictions:
            for c in contradictions:
                contradictions_section += f"- ⚠️ **{c.get('severity', 'medium')}**: {c.get('existing', '')} vs {c.get('new', '')}\n"
        else:
            contradictions_section += "None identified\n"

        body = f"""# {name_cn}（{name_en}）

## Definition

{definition or "TODO: Add definition"}

## Key Points

"""
        for point in key_points:
            body += f"- {point}\n"

        body += f"""
## My Position

<!-- Personal stance -->
{related_links_section}
{contradictions_section}
## Sources

- [[{source_slug}]]

## Evolution Log

- {today} (1 source): Initial concept created
"""

        concept_file.parent.mkdir(parents=True, exist_ok=True)
        concept_file.write_text(frontmatter + body, encoding="utf-8")

        return (concept_file, True)

    def update_concept_page(self, filepath: Path, source_slug: str) -> Path:
        """更新概念页面（追加来源）"""
        content = filepath.read_text(encoding="utf-8")

        # 更新 source_count
        import yaml
        fm = yaml.safe_load(re.match(r"^---\n(.*?)\n---\n", content, re.DOTALL).group(1))
        source_count = fm.get("source_count", 0) + 1

        # 更新 confidence
        confidence = "low"
        if source_count >= 5:
            confidence = "high (pending user confirmation)"
        elif source_count >= 3:
            confidence = "medium"

        # 更新 frontmatter
        today = datetime.now().strftime("%Y-%m-%d")
        content = re.sub(
            r"source_count: \d+",
            f"source_count: {source_count}",
            content
        )
        content = re.sub(
            r"confidence: \w+.*",
            f"confidence: {confidence}",
            content
        )
        content = re.sub(
            r"last_reviewed: .*",
            f"last_reviewed: {today}",
            content
        )

        # 追加来源到 Sources 节
        if f"[[{source_slug}]]" not in content:
            content = re.sub(
                r"(## Sources\n)",
                f"## Sources\n\n- [[{source_slug}]]\n",
                content
            )

        # 追加 Evolution Log
        log_entry = f"- {today} ({source_count} sources): Source added [[{source_slug}]]\n"
        content = re.sub(
            r"(## Evolution Log\n)",
            f"## Evolution Log\n\n{log_entry}",
            content
        )

        filepath.write_text(content, encoding="utf-8")
        return filepath

    def create_entity_page(
        self,
        name: str,
        entity_type: str,
        description: str,
        source_slug: str,
        incremental: bool = True
    ) -> Tuple[Path, bool]:
        """
        创建实体页面

        Returns:
            (页面路径，是否为新创建)
        """
        today = datetime.now().strftime("%Y-%m-%d")
        slug = name.lower().replace(" ", "-").replace(".", "")

        entity_file = self.config.entities_dir / f"{slug}.md"

        if entity_file.exists():
            if incremental:
                self.update_entity_page(entity_file, source_slug)
                return (entity_file, False)

        frontmatter = f"""---
type: entity
title: "{name}"
date: {today}
tags: []
entity_type: {entity_type}
aliases: ["{name}"]
---
"""

        body = f"""# {name}

## Description

{description or "TODO: Add description"}

## Key Contributions

<!-- TODO -->

## Related Concepts

<!-- TODO -->

## Sources

- [[{source_slug}]]
"""

        entity_file.parent.mkdir(parents=True, exist_ok=True)
        entity_file.write_text(frontmatter + body, encoding="utf-8")

        return (entity_file, True)

    def update_entity_page(self, filepath: Path, source_slug: str) -> Path:
        """更新实体页面"""
        content = filepath.read_text(encoding="utf-8")

        if f"[[{source_slug}]]" not in content:
            content = re.sub(
                r"(## Sources\n)",
                f"## Sources\n\n- [[{source_slug}]]\n",
                content
            )

        filepath.write_text(content, encoding="utf-8")
        return filepath

    def detect_contradictions(self, source_content: str, existing_knowledge: Dict[str, str]) -> List[Dict]:
        """
        检测矛盾点

        Args:
            source_content: 新的来源内容
            existing_knowledge: 已有知识（概念名 -> 定义）

        Returns:
            矛盾点列表
        """
        prompt = f"""
请对比以下新来源和已有知识，检测是否存在矛盾：

## 新来源内容：
{source_content[:3000]}

## 已有知识：
{json.dumps(existing_knowledge, ensure_ascii=False)[:2000]}

## 请识别：
1. 是否有与已有定义冲突的描述？
2. 是否有数据、日期、结论的矛盾？
3. 是否有相互矛盾的观点？

请以 JSON 数组格式输出矛盾点：
```json
[
  {
    "concept": "概念名",
    "existing": "已有观点",
    "new": "新来源观点",
    "severity": "high/medium/low"
  }
]
```
"""
        try:
            response = self._call_llm(prompt)
            json_match = re.search(r'```json\s*(.+?)\s*```', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(1))
        except Exception as e:
            print(f"Contradiction detection failed: {e}")

        return []

    def generate_auto_links(self, concept_name: str, all_concepts: List[str]) -> List[str]:
        """
        自动生成双向链接

        Args:
            concept_name: 当前概念名
            all_concepts: 所有已知概念列表

        Returns:
            相关链接列表（wikilink 格式）
        """
        # 基于概念名称相似度推荐链接
        links = []
        concept_lower = concept_name.lower()

        for other in all_concepts:
            if other.lower() == concept_lower:
                continue

            # 检查是否有共同词汇
            words1 = set(re.findall(r'\w+', concept_lower))
            words2 = set(re.findall(r'\w+', other.lower()))

            if words1 & words2:  # 有共同词汇
                links.append(other)

        return links

    def compile_with_llm(self, source_slug: str, source_content: str) -> Dict[str, Any]:
        """
        使用 LLM 进行完整编译

        流程：
        1. 提取概念和实体
        2. 检测矛盾点
        3. 生成自动链接
        4. 创建/更新页面
        """
        # 提取概念
        concepts = self.extract_concepts(source_content)

        # 提取实体
        entities = self.extract_entities(source_content)

        # 获取已有知识用于矛盾检测
        existing_knowledge = {}
        for filepath in self.config.concepts_dir.glob("*.md"):
            content = filepath.read_text(encoding="utf-8")
            fm = self.parse_frontmatter(content)
            if fm:
                existing_knowledge[filepath.stem] = fm.get("definition", "")

        # 检测矛盾
        contradictions = self.detect_contradictions(source_content, existing_knowledge)

        # 创建/更新概念页面
        created_concepts = []
        updated_concepts = []
        all_concept_slugs = [c.get("name_en", "") or c.get("name_cn", "") for c in concepts]

        for concept in concepts:
            name_cn = concept.get("name_cn", "")
            name_en = concept.get("name_en", "")

            # 生成相关链接
            related_links = self.generate_auto_links(
                name_en or name_cn,
                [c for c in all_concept_slugs if c]
            )
            concept["related_links"] = related_links

            try:
                page, is_new = self.create_concept_page(
                    name_cn=name_cn,
                    name_en=name_en,
                    definition=concept.get("definition", ""),
                    key_points=concept.get("key_points", []),
                    source_slug=source_slug,
                    incremental=True,
                    related_links=related_links,
                    contradictions=[c for c in contradictions if c.get("concept") == (name_en or name_cn)]
                )
                if is_new:
                    created_concepts.append(str(page))
                else:
                    updated_concepts.append(str(page))
            except Exception as e:
                print(f"Error creating concept: {e}")

        # 创建/更新实体页面
        created_entities = []
        for entity in entities:
            try:
                page, is_new = self.create_entity_page(
                    name=entity.get("name", ""),
                    entity_type=entity.get("type", "person"),
                    description=entity.get("description", ""),
                    source_slug=source_slug,
                    incremental=True
                )
                if is_new:
                    created_entities.append(str(page))
            except Exception as e:
                print(f"Error creating entity: {e}")

        return {
            "status": "success",
            "source": source_slug,
            "concepts_created": len(created_concepts),
            "concepts_updated": len(updated_concepts),
            "entities_created": len(created_entities),
            "contradictions_found": len(contradictions),
            "concept_files": created_concepts,
            "entity_files": created_entities,
            "contradictions": contradictions
        }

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

    def compile_source(self, source_slug: str, incremental: bool = True, use_llm: bool = True) -> Dict[str, Any]:
        """
        编译单个 source 页面

        流程：
        1. 读取 source 页面
        2. 提取概念和实体（LLM 或规则）
        3. 创建/更新 concept 和 entity 页面
        4. 返回编译结果

        Args:
            source_slug: 来源文件 slug
            incremental: 是否增量编译
            use_llm: 是否使用 LLM（默认尝试）
        """
        source_file = self.config.sources_dir / f"{source_slug}.md"
        if not source_file.exists():
            return {"status": "error", "message": f"Source not found: {source_slug}"}

        content = source_file.read_text(encoding="utf-8")

        if use_llm:
            # 使用 LLM 编译
            return self.compile_with_llm(source_slug, content)

        # 使用规则编译（回退方案）
        concepts = self.extract_concepts(content)
        entities = self.extract_entities(content)

        created_concepts = []
        created_entities = []
        updated_concepts = []

        for concept in concepts:
            try:
                page, is_new = self.create_concept_page(
                    name_cn=concept.get("name_cn", ""),
                    name_en=concept.get("name_en", ""),
                    definition=concept.get("definition", ""),
                    key_points=concept.get("key_points", []),
                    source_slug=source_slug,
                    incremental=incremental
                )
                if is_new:
                    created_concepts.append(str(page))
                else:
                    updated_concepts.append(str(page))
            except Exception as e:
                print(f"Error creating concept: {e}")

        for entity in entities:
            try:
                page, is_new = self.create_entity_page(
                    name=entity.get("name", ""),
                    entity_type=entity.get("type", "person"),
                    description=entity.get("description", ""),
                    source_slug=source_slug,
                    incremental=incremental
                )
                if is_new:
                    created_entities.append(str(page))
            except Exception as e:
                print(f"Error creating entity: {e}")

        return {
            "status": "success",
            "source": source_slug,
            "incremental": incremental,
            "concepts_created": len(created_concepts),
            "concepts_updated": len(updated_concepts),
            "entities_created": len(created_entities),
            "concept_files": created_concepts,
            "entity_files": created_entities
        }


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description="Knowledge Compiler")
    parser.add_argument("source", help="Source slug to compile")

    args = parser.parse_args()

    compiler = KnowledgeCompiler()
    result = compiler.compile_source(args.source)

    print(f"Status: {result['status']}")
    print(f"Concepts: {result['concepts_created']}")
    print(f"Entities: {result['entities_created']}")


if __name__ == "__main__":
    main()
