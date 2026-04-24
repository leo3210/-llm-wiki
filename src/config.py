"""
Configuration Management

Manage LLM API keys, paths, and other settings.
"""

import os
from pathlib import Path
from typing import Optional


class Config:
    """
    知识库配置管理

    支持环境变量和配置文件两种方式
    """

    def __init__(self, base_dir: Optional[str] = None):
        self.base_dir = Path(base_dir) if base_dir else Path.cwd()

        # ===== LLM API 配置 =====
        # 支持的提供商：claude, openai, ollama
        self.llm_provider = os.getenv("LLM_PROVIDER", "claude").lower()

        # API Keys（通过环境变量设置，避免硬编码）
        # export ANTHROPIC_API_KEY="sk-..."
        # export OPENAI_API_KEY="sk-..."
        self.anthropic_api_key = os.getenv("ANTHROPIC_API_KEY", "")
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "")

        # 模型选择
        self.claude_model = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")
        self.openai_model = os.getenv("OPENAI_MODEL", "gpt-4-turbo")
        self.ollama_model = os.getenv("OLLAMA_MODEL", "qwen2.5:32b")

        # Ollama 服务地址
        self.ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")

        # ===== 目录配置 =====
        self.raw_dir = self.base_dir / "raw"
        self.wiki_dir = self.base_dir / "wiki"
        self.outputs_dir = self.base_dir / "outputs"
        self.src_dir = self.base_dir / "src"

        # raw 子目录
        self.papers_dir = self.raw_dir / "papers"
        self.notes_dir = self.raw_dir / "notes"
        self.webclips_dir = self.raw_dir / "webclips"

        # wiki 子目录
        self.concepts_dir = self.wiki_dir / "concepts"
        self.people_dir = self.wiki_dir / "people"
        self.index_dir = self.wiki_dir / "index"
        self.sources_dir = self.wiki_dir / "sources"
        self.entities_dir = self.wiki_dir / "entities"
        self.synthesis_dir = self.wiki_dir / "synthesis"
        self.templates_dir = self.wiki_dir / "templates"

        # outputs 子目录
        self.sessions_dir = self.outputs_dir / "sessions"

        # ===== 查询配置 =====
        self.default_query_mode = os.getenv("QUERY_MODE", "hybrid")  # hybrid/full/qmd
        self.max_query_tokens = int(os.getenv("MAX_QUERY_TOKENS", "4000"))
        self.max_reflect_tokens = int(os.getenv("MAX_REFLECT_TOKENS", "8000"))

        # ===== Lint 配置 =====
        self.stub_threshold = int(os.getenv("STUB_THRESHOLD", "100"))  # 正文字数阈值
        self.stale_thresholds = {
            "high": int(os.getenv("STALE_HIGH", "90")),
            "medium": int(os.getenv("STALE_MEDIUM", "180")),
            "low": int(os.getenv("STALE_LOW", "365")),
        }
        self.jaccard_threshold = float(os.getenv("JACCARD_THRESHOLD", "0.7"))

        # ===== Obsidian 兼容配置 =====
        self.graph_excluded = [
            "log.md",
            "index.md",
            "overview.md",
            "QUESTIONS.md",
        ]

    def ensure_directories(self):
        """确保所有目录存在"""
        for dir_path in [
            self.raw_dir,
            self.papers_dir,
            self.notes_dir,
            self.webclips_dir,
            self.wiki_dir,
            self.concepts_dir,
            self.people_dir,
            self.index_dir,
            self.outputs_dir,
            self.sessions_dir,
        ]:
            dir_path.mkdir(parents=True, exist_ok=True)

    def to_dict(self) -> dict:
        """导出配置为字典"""
        return {
            "llm_provider": self.llm_provider,
            "claude_model": self.claude_model,
            "openai_model": self.openai_model,
            "ollama_model": self.ollama_model,
            "default_query_mode": self.default_query_mode,
            "stub_threshold": self.stub_threshold,
        }

    def __repr__(self) -> str:
        return f"Config(llm_provider={self.llm_provider}, base_dir={self.base_dir})"


# 全局配置实例
config = Config()
