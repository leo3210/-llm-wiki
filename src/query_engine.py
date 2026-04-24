#!/usr/bin/env python3
"""
Enhanced Query Engine

Features:
- Long-context query (hybrid/full/qmd modes)
- Multi-turn conversation with history
- Citation tracing to source documents
- REFLECT mode for comprehensive analysis
"""

import os
import glob
import json
import subprocess
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Dict, Any, Tuple


class KarpathyKnowledgeBase:
    """
    基于 Karpathy LLM Wiki 思路的知识库查询引擎

    支持模式：
    1. qmd 检索模式（快速，低成本）
    2. 长上下文模式（全量加载，高覆盖率）
    3. 多轮对话（带历史记录）
    4. REFLECT 综合分析
    """

    def __init__(self, wiki_dir: str = "wiki/", base_dir: str = None, config=None, session_id: Optional[str] = None):
        from .config import Config
        self.config = config or Config()
        self.base_dir = self.config.base_dir
        self.wiki_dir = self.config.wiki_dir
        self.qmd_index = self.base_dir / ".qmd" / "index.json"
        self.sessions_dir = self.base_dir / "outputs" / "sessions"

        # 会话管理
        self.session_id = session_id or datetime.now().strftime("%Y%m%d-%H%M%S")
        self.session_file = self.sessions_dir / f"session-{self.session_id}.json"

        # 对话历史
        self.chat_history: List[Dict] = []
        self.citations: List[Dict] = []

        # 加载已有会话（如果存在）
        self._load_session()

    def _load_wiki(self, exclude_system: bool = True) -> str:
        """加载整个 wiki 作为上下文"""
        system_files = {"log.md", "index.md", "overview.md", "QUESTIONS.md"}
        exclude_dirs = {"templates", "outputs"}

        wiki_files = []
        for root, _, filenames in os.walk(self.wiki_dir):
            if any(exclude in root for exclude in exclude_dirs):
                continue
            for f in filenames:
                if f.endswith(".md"):
                    filepath = Path(root) / f
                    if exclude_system and f in system_files:
                        continue
                    wiki_files.append(filepath)

        full_context = []
        for filepath in sorted(wiki_files):
            rel_path = filepath.relative_to(self.base_dir)
            try:
                content = filepath.read_text(encoding='utf-8')
                full_context.append(f"\n---\nFILE: {rel_path}\n---\n{content}")
            except UnicodeDecodeError:
                pass

        return "\n".join(full_context)

    def _qmd_query(self, question: str, limit: int = 5) -> List[str]:
        """使用 qmd 工具进行检索"""
        try:
            result = subprocess.run(
                ["python", str(self.base_dir / "src" / "qmd.py"), "query", question, "--json"],
                capture_output=True,
                text=True,
                cwd=self.base_dir
            )
            if result.returncode == 0:
                data = json.loads(result.stdout)
                return data.get("results", [])[:limit]
        except Exception as e:
            pass
        return []

    def _load_files(self, file_paths: List[str]) -> Tuple[str, List[Dict]]:
        """加载指定文件列表的内容，并记录引用"""
        content = []
        citations = []

        for filepath in file_paths:
            full_path = self.base_dir / filepath
            if full_path.exists():
                try:
                    text = full_path.read_text(encoding='utf-8')
                    rel_path = str(filepath)
                    content.append(f"\n---\nFILE: {rel_path}\n---\n{text}")

                    # 记录引用信息
                    citations.append({
                        "file": rel_path,
                        "type": self._detect_file_type(rel_path),
                        "loaded_at": datetime.now().isoformat()
                    })
                except UnicodeDecodeError:
                    pass

        return "\n".join(content), citations

    def _detect_file_type(self, filepath: str) -> str:
        """检测文件类型"""
        if "/sources/" in filepath:
            return "source"
        elif "/concepts/" in filepath:
            return "concept"
        elif "/entities/" in filepath:
            return "entity"
        elif "/synthesis/" in filepath:
            return "synthesis"
        return "other"

    def _extract_citations_from_response(self, response: str) -> List[Dict]:
        """从响应中提取 wikilink 引用"""
        import re
        citations = []

        # 提取 [[wikilink]] 格式的引用
        links = re.findall(r'\[\[([\w\-/]+)\]\]', response)

        for link in links:
            # 查找对应的 source 文件
            source_file = self.config.sources_dir / f"{link}.md"
            if source_file.exists():
                content = source_file.read_text(encoding='utf-8')
                citations.append({
                    "file": f"wiki/sources/{link}.md",
                    "type": "source",
                    "excerpt": content[:200] + "..." if len(content) > 200 else content
                })

        return citations

    def query(
        self,
        question: str,
        mode: str = "hybrid",
        use_history: bool = True,
        max_tokens: int = 4000,
        include_citations: bool = True
    ) -> Dict[str, Any]:
        """
        查询知识库

        Args:
            question: 用户问题
            mode: 查询模式 (hybrid/full/qmd)
            use_history: 是否使用对话历史
            max_tokens: 最大生成 token 数
            include_citations: 是否包含引用溯源

        Returns:
            {
                "answer": str,
                "citations": List[Dict],
                "confidence": str,
                "mode": str
            }
        """
        system_prompt = """你是一个基于个人知识库的 AI 助手。
你拥有以下知识库的全部内容（由用户提供的 Markdown 文件组成）。
请仅基于这些材料回答问题，如果知识库中没有相关信息，请明确说明。

**重要**：
1. 回答时必须引用具体文件来源，使用 [[文件名]] 格式
2. 如果多个来源支持同一观点，全部列出
3. 如果来源之间有矛盾，明确指出
4. 在回答末尾添加「📚 来源」部分，列出所有引用的文件
"""

        # 加载上下文
        if mode == "full":
            context = self._load_wiki(exclude_system=True)
            mode_info = "Full context"

        elif mode == "hybrid":
            top_files = self._qmd_query(question, limit=5)
            if top_files:
                context, loaded_citations = self._load_files(top_files)
                self.citations.extend(loaded_citations)
                mode_info = f"Hybrid ({len(top_files)} files)"
            else:
                context = self._load_wiki(exclude_system=True)
                mode_info = "Hybrid (fallback to full)"

        elif mode == "qmd":
            top_files = self._qmd_query(question, limit=5)
            return {
                "answer": f"相关文件:\n" + "\n".join(f"- {f}" for f in top_files),
                "citations": [{"file": f, "type": "reference"} for f in top_files],
                "confidence": "N/A",
                "mode": "qmd"
            }
        else:
            raise ValueError(f"Unknown mode: {mode}")

        # 构建消息
        messages = [{"role": "system", "content": f"{system_prompt}\n\n知识库内容：\n{context}"}]

        # 添加对话历史
        if use_history and self.chat_history:
            messages.extend(self.chat_history[-10:])  # 保留最近 10 轮

        messages.append({"role": "user", "content": question})

        # 调用 LLM
        response = self._call_llm(messages, max_tokens=max_tokens)

        # 提取引用
        if include_citations:
            response_citations = self._extract_citations_from_response(response)
            all_citations = self.citations + response_citations
            # 去重
            seen = set()
            unique_citations = []
            for c in all_citations:
                if c["file"] not in seen:
                    seen.add(c["file"])
                    unique_citations.append(c)
        else:
            unique_citations = []

        # 更新对话历史
        if use_history:
            self.chat_history.append({"role": "user", "content": question})
            self.chat_history.append({"role": "assistant", "content": response})
            # 限制历史记录长度
            if len(self.chat_history) > 20:
                self.chat_history = self.chat_history[-20:]

        # 保存会话
        self._save_session()

        # 评估置信度
        confidence = self._evaluate_confidence(unique_citations, response)

        return {
            "answer": response,
            "citations": unique_citations,
            "confidence": confidence,
            "mode": mode_info
        }

    def _evaluate_confidence(self, citations: List[Dict], response: str) -> str:
        """评估答案置信度"""
        source_count = sum(1 for c in citations if c.get("type") == "source")

        if source_count == 0:
            return "low (无来源支持)"
        elif source_count == 1:
            return "low (1 个来源)"
        elif source_count <= 3:
            return "medium (2-3 个来源)"
        elif "矛盾" in response or "conflict" in response.lower():
            return "medium (多来源但有分歧)"
        else:
            return "high ({}个来源，无分歧)".format(source_count)

    def clear_history(self):
        """清空对话历史"""
        self.chat_history = []
        self.citations = []
        self._save_session()

    def get_history_summary(self) -> str:
        """获取对话历史摘要"""
        if not self.chat_history:
            return "No conversation history"

        turns = len(self.chat_history) // 2
        return f"{turns} turns, {len(self.citations)} citations"

    def _load_session(self):
        """加载会话历史"""
        if self.session_file.exists():
            try:
                with open(self.session_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.chat_history = data.get("history", [])
                    self.citations = data.get("citations", [])
            except (json.JSONDecodeError, IOError):
                pass

    def _save_session(self):
        """保存会话历史"""
        self.sessions_dir.mkdir(parents=True, exist_ok=True)
        data = {
            "session_id": self.session_id,
            "created_at": datetime.now().isoformat(),
            "history": self.chat_history,
            "citations": self.citations
        }
        with open(self.session_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def list_sessions(self) -> List[str]:
        """列出所有保存的会话"""
        if not self.sessions_dir.exists():
            return []
        return [f.stem for f in self.sessions_dir.glob("session-*.json")]

    def load_session(self, session_id: str) -> bool:
        """加载指定会话"""
        session_file = self.sessions_dir / f"session-{session_id}.json"
        if session_file.exists():
            try:
                with open(session_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.chat_history = data.get("history", [])
                    self.citations = data.get("citations", [])
                    self.session_id = session_id
                    self.session_file = session_file
                return True
            except (json.JSONDecodeError, IOError):
                return False
        return False

    def _call_llm(self, messages: List[Dict], max_tokens: int) -> str:
        """调用 LLM API"""
        # Claude API
        if self.config.llm_provider == "claude" and self.config.anthropic_api_key:
            try:
                from anthropic import Anthropic
                client = Anthropic(api_key=self.config.anthropic_api_key)
                response = client.messages.create(
                    model=self.config.claude_model,
                    max_tokens=max_tokens,
                    messages=messages
                )
                return response.content[0].text
            except ImportError:
                pass

        # Ollama
        if self.config.llm_provider == "ollama":
            try:
                import ollama
                response = ollama.chat(model=self.config.ollama_model, messages=messages)
                return response['message']['content']
            except ImportError:
                pass

        # OpenAI
        if self.config.llm_provider == "openai" and self.config.openai_api_key:
            try:
                from openai import OpenAI
                client = OpenAI(api_key=self.config.openai_api_key)
                response = client.chat.completions.create(
                    model=self.config.openai_model,
                    max_tokens=max_tokens,
                    messages=messages
                )
                return response.choices[0].message.content
            except ImportError:
                pass

        return "[待实现] 请安装依赖或配置 API Key。"

    def reflect(self, topic: str, output_path: Optional[str] = None) -> str:
        """
        REFLECT 综合分析

        Stage 0: 反向检验（搜索反驳证据）
        Stage 1: 模式扫描
        Stage 2: 深度合成
        Stage 3: Gap Analysis
        """
        # 加载所有概念和合成文件
        context_parts = []
        files_loaded = []

        for filepath in list(self.config.concepts_dir.glob("*.md")) + list(self.config.synthesis_dir.glob("*.md")):
            rel_path = filepath.relative_to(self.base_dir)
            content = filepath.read_text(encoding='utf-8')
            context_parts.append(f"\n---\nFILE: {rel_path}\n---\n{content}")
            files_loaded.append(str(rel_path))

        context = "\n".join(context_parts)

        system_prompt = f"""你是一个知识综合分析师。请基于以下知识库内容，对主题"{topic}"进行综合分析。

**分析框架**：

Stage 0 - 反向检验:
- 主动搜索反驳证据和反面观点
- 如果找不到反驳来源，标注「⚠ 回音室风险」

Stage 1 - 模式识别:
- 识别跨文档的共同主题和模式
- 发现隐性关联和知识空白

Stage 2 - 深度合成:
- 整合有证据支撑的结论
- 明确指出矛盾和不确定性

Stage 3 - Gap 分析:
- 指出 source_count=1 的孤立概念
- 指出多处提及但无独立页面的概念（隐性盲区）

**输出格式**：
1. Thesis (中心论点)
2. Evidence (支持证据，带引用)
3. Counter-evidence (反面证据)
4. Synthesis (综合分析)
5. Limitations (局限性和知识空白)
6. Sources (所有引用来源)

知识库内容：
{context}
"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"请综合分析：{topic}"}
        ]

        response = self._call_llm(messages, max_tokens=self.config.max_reflect_tokens)

        # 保存到文件
        if output_path:
            output_file = self.base_dir / output_path
            output_file.parent.mkdir(parents=True, exist_ok=True)

            # 添加 frontmatter
            frontmatter = f"""---
type: reflection
topic: {topic}
date: {datetime.now().strftime('%Y-%m-%d')}
files_analyzed: {len(files_loaded)}
graph-excluded: true
---

"""
            output_file.write_text(frontmatter + response, encoding='utf-8')

        return response

    def export_session(self, output_path: str) -> str:
        """导出当前对话会话"""
        session_content = f"""# Session Export - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Statistics
- Turns: {len(self.chat_history) // 2}
- Citations: {len(self.citations)}

## Conversation

"""
        for i in range(0, len(self.chat_history), 2):
            if i + 1 < len(self.chat_history):
                user_msg = self.chat_history[i]
                assistant_msg = self.chat_history[i + 1]
                session_content += f"### User\n\n{user_msg['content']}\n\n"
                session_content += f"### Assistant\n\n{assistant_msg['content']}\n\n"

        if self.citations:
            session_content += "## Citations\n\n"
            for c in self.citations:
                session_content += f"- `{c['file']}` ({c.get('type', 'unknown')})\n"

        output_file = self.base_dir / output_path
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(session_content, encoding='utf-8')

        return str(output_file)


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description="Enhanced Knowledge Base Query Engine")
    parser.add_argument("query", nargs="?", help="查询问题")
    parser.add_argument("--mode", choices=["hybrid", "full", "qmd"], default="hybrid")
    parser.add_argument("--no-history", action="store_true", help="不使用对话历史")
    parser.add_argument("--reflect", help="REFLECT 模式：分析指定主题")
    parser.add_argument("--export", help="导出会话到指定文件")

    args = parser.parse_args()

    kb = KarpathyKnowledgeBase()

    if args.reflect:
        output_path = f"outputs/sessions/reflect-{args.reflect.replace(' ', '-')}.md"
        response = kb.reflect(args.reflect, output_path=output_path)
        print("\n" + "="*50)
        print(f"REFLECT: {args.reflect}")
        print("="*50)
        print(response)

    elif args.query:
        result = kb.query(args.query, mode=args.mode, use_history=not args.no_history)
        print("\n" + "="*50)
        print(f"Q: {args.query}")
        print(f"Mode: {result['mode']}")
        print(f"Confidence: {result['confidence']}")
        print("="*50)
        print(result['answer'])

        if result['citations']:
            print("\n" + "="*50)
            print("📚 来源:")
            for c in result['citations'][:5]:
                print(f"- {c['file']} ({c.get('type', 'unknown')})")

    elif args.export:
        output_file = kb.export_session(args.export)
        print(f"Session exported to: {output_file}")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
