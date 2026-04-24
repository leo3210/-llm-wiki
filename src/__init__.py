"""
Karpathy Knowledge Base

A personal knowledge base system inspired by Karpathy's LLM Wiki.
"""

__version__ = "0.1.0"
__author__ = "leo3210"

from .config import Config
from .ingest import Ingestor
from .compiler import KnowledgeCompiler
from .query_engine import KarpathyKnowledgeBase
from .linter import KnowledgeLinter

__all__ = [
    "Config",
    "Ingestor",
    "KnowledgeCompiler",
    "KarpathyKnowledgeBase",
    "KnowledgeLinter",
]
