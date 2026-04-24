"""
Knowledge Graph Visualization

Generate interactive graph visualization of the knowledge base.
Supports:
- NetworkX + PyVis for interactive HTML
- Obsidian-compatible graph settings
"""

import json
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Set, Tuple, Optional


class KnowledgeGraph:
    """
    知识库图谱生成器

    功能：
    1. 解析 wikilinks 构建图结构
    2. 生成 interactive HTML 图谱
    3. 导出 Obsidian 兼容配置
    4. 节点/边统计
    """

    def __init__(self, config=None):
        # Support running as script (python src/visualization.py) or module
        try:
            from .config import Config
        except ImportError:
            from config import Config
        self.config = config or Config()
        self.wiki_dir = self.config.wiki_dir

        # 图数据结构
        self.nodes: Dict[str, Dict] = {}
        self.edges: List[Tuple[str, str, Dict]] = []

    def extract_wikilinks(self, content: str) -> List[str]:
        """提取文中的 wikilinks"""
        return re.findall(r'\[\[([\w\-/]+)\]\]', content)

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

    def build_graph(self) -> Dict[str, any]:
        """
        构建图谱数据结构

        遍历 wiki/ 下所有文件，解析 wikilinks 建立连接
        """
        self.nodes = {}
        self.edges = []

        system_files = self.config.graph_excluded

        for filepath in self.wiki_dir.glob("**/*.md"):
            # 跳过系统文件和模板
            if filepath.name in system_files:
                continue
            if "templates" in str(filepath):
                continue
            if "outputs" in str(filepath):
                continue

            content = filepath.read_text(encoding='utf-8')
            fm = self.parse_frontmatter(content)

            # 节点 ID（文件 slug）
            node_id = filepath.stem

            # 节点标签（优先使用 frontmatter title）
            label = fm.get("title", node_id) if fm else node_id

            # 节点类型
            node_type = self._get_node_type(filepath)

            # 添加节点
            self.nodes[node_id] = {
                "id": node_id,
                "label": label,
                "type": node_type,
                "file": str(filepath.relative_to(self.config.base_dir)),
                "source_count": fm.get("source_count", 0) if fm else 0,
                "confidence": fm.get("confidence", "unknown") if fm else "unknown"
            }

            # 提取 wikilinks 建立边
            links = self.extract_wikilinks(content)
            for link in links:
                # 跳过系统文件
                if link in system_files:
                    continue

                # 添加边
                self.edges.append({
                    "source": node_id,
                    "target": link,
                    "type": "wikilink"
                })

        return {
            "nodes": list(self.nodes.values()),
            "edges": self.edges,
            "stats": self.get_stats()
        }

    def _get_node_type(self, filepath: Path) -> str:
        """根据路径确定节点类型"""
        path_str = str(filepath).replace("\\", "/")
        if "/concepts/" in path_str:
            return "concept"
        elif "/entities/" in path_str:
            return "entity"
        elif "/sources/" in path_str:
            return "source"
        elif "/synthesis/" in path_str:
            return "synthesis"
        else:
            return "other"

    def get_stats(self) -> Dict[str, any]:
        """获取图谱统计信息"""
        node_types = {}
        for node in self.nodes.values():
            t = node["type"]
            node_types[t] = node_types.get(t, 0) + 1

        return {
            "total_nodes": len(self.nodes),
            "total_edges": len(self.edges),
            "node_types": node_types,
            "avg_degree": len(self.edges) / len(self.nodes) if self.nodes else 0
        }

    def generate_html(self, output_path: Optional[str] = None) -> str:
        """
        生成交互式 HTML 图谱

        使用 PyVis 生成可交互的网络图谱
        """
        try:
            from pyvis.network import Network
        except ImportError:
            return self._generate_html_fallback()

        # 创建网络
        net = Network(height="800px", width="100%", bgcolor="#222222", font_color="white")

        # 节点颜色配置
        color_map = {
            "concept": "#4CAF50",    # 绿色
            "entity": "#2196F3",     # 蓝色
            "source": "#FF9800",     # 橙色
            "synthesis": "#9C27B0",  # 紫色
            "other": "#9E9E9E"       # 灰色
        }

        # 添加节点
        for node_id, node_data in self.nodes.items():
            color = color_map.get(node_data["type"], "#9E9E9E")
            size = 10 + node_data.get("source_count", 0) * 2  # 根据来源数量调整大小

            net.add_node(
                node_id,
                label=node_data["label"],
                title=f"{node_data['type']}\n来源数：{node_data.get('source_count', 0)}",
                color=color,
                size=size
            )

        # 添加边
        for edge in self.edges:
            # 只添加两端都存在的边
            if edge["source"] in self.nodes and edge["target"] in self.nodes:
                net.add_edge(edge["source"], edge["target"])

        # 配置物理效果
        net.set_options("""
{
    "physics": {
        "forceAtlas2Based": {
            "gravitationalConstant": -50,
            "centralGravity": 0.005,
            "springLength": 100,
            "springConstant": 0.18
        },
        "maxVelocity": 146,
        "solver": "forceAtlas2Based",
        "timestep": 0.35,
        "stabilization": {"iterations": 150}
    }
}
""")

        # 生成 HTML
        if output_path:
            output_file = self.config.base_dir / output_path
            output_file.parent.mkdir(parents=True, exist_ok=True)
            net.save_graph(str(output_file))
            return str(output_file)
        else:
            return net.generate_html()

    def _generate_html_fallback(self) -> str:
        """PyVis 不可用时的回退方案：简单 HTML + D3.js"""
        graph_data = {
            "nodes": [{"id": k, **v} for k, v in self.nodes.items()],
            "links": [{"source": e["source"], "target": e["target"]} for e in self.edges
                      if e["source"] in self.nodes and e["target"] in self.nodes]
        }

        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Knowledge Graph</title>
    <script src="https://d3js.org/d3.v7.min.js"></script>
    <style>
        body {{ margin: 0; background: #1a1a1a; }}
        #graph {{ width: 100vw; height: 100vh; }}
        .node {{ stroke: #fff; stroke-width: 1.5px; }}
        .link {{ stroke: #999; stroke-opacity: 0.6; }}
        .label {{ font-family: sans-serif; font-size: 12px; fill: #fff; }}
    </style>
</head>
<body>
    <div id="graph"></div>
    <script>
        const data = {json.dumps(graph_data)};

        const width = window.innerWidth;
        const height = window.innerHeight;

        const svg = d3.select("#graph")
            .append("svg")
            .attr("viewBox", [0, 0, width, height]);

        const link = svg.append("g")
            .selectAll("line")
            .data(data.links)
            .join("line")
            .attr("class", "link")
            .attr("stroke-width", 1);

        const node = svg.append("g")
            .selectAll("circle")
            .data(data.nodes)
            .join("circle")
            .attr("class", "node")
            .attr("r", 8)
            .call(d3.drag()
                .on("start", dragstarted)
                .on("drag", dragged)
                .on("end", dragended));

        const label = svg.append("g")
            .selectAll("text")
            .data(data.nodes)
            .join("text")
            .attr("class", "label")
            .text(d => d.label);

        const simulation = d3.forceSimulation(data.nodes)
            .force("link", d3.forceLink(data.links).id(d => d.id).distance(100))
            .force("charge", d3.forceManyBody().strength(-300))
            .force("center", d3.forceCenter(width / 2, height / 2));

        simulation.on("tick", () => {{
            link
                .attr("x1", d => d.source.x)
                .attr("y1", d => d.source.y)
                .attr("x2", d => d.target.x)
                .attr("y2", d => d.target.y);

            node
                .attr("cx", d => d.x)
                .attr("cy", d => d.y);

            label
                .attr("x", d => d.x + 10)
                .attr("y", d => d.y + 4);
        }});

        function dragstarted(event, d) {{
            if (!event.active) simulation.alphaTarget(0.3).restart();
            d.fx = d.x;
            d.fy = d.y;
        }}

        function dragged(event, d) {{
            d.fx = event.x;
            d.fy = event.y;
        }}

        function dragended(event, d) {{
            if (!event.active) simulation.alphaTarget(0);
            d.fx = null;
            d.fy = null;
        }}
    </script>
</body>
</html>
"""
        return html

    def generate_obsidian_config(self) -> str:
        """生成 Obsidian 图谱配置建议"""
        stats = self.get_stats()

        return f"""# Obsidian 图谱配置指南

## 当前知识库统计

| 指标 | 数值 |
|------|------|
| 总节点数 | {stats['total_nodes']} |
| 总连接数 | {stats['total_edges']} |
| 平均度数 | {stats['avg_degree']:.2f} |

### 节点类型分布

| 类型 | 数量 |
|------|------|
| Concepts | {stats['node_types'].get('concept', 0)} |
| Entities | {stats['node_types'].get('entity', 0)} |
| Sources | {stats['node_types'].get('source', 0)} |
| Synthesis | {stats['node_types'].get('synthesis', 0)} |
| Other | {stats['node_types'].get('other', 0)} |

## 配置步骤

### 方法一：使用插件（推荐）

1. 安装插件：**Frontmatter Title** 或 **Various Complements**
2. 插件会自动读取 frontmatter 中的 `title` 字段作为节点显示名称

### 方法二：原生配置

1. 打开 Obsidian 设置 → 外观
2. 关闭「显示文件名」（Show file name）
3. 图谱将使用文件内第一个 H1 标题作为节点名称

### 过滤系统文件

1. 打开右侧图谱视图
2. 点击设置（齿轮图标）
3. 在「搜索」框中输入：`-graph-excluded:true`

## 图谱筛选器

在图谱视图中使用以下筛选条件：

```
# 只看概念页面
type:concept

# 只看高置信度内容
confidence:high

# 排除系统文件
-graph-excluded:true

# 只看有多个来源的页面
source_count:>1
```

## 颜色方案建议

| 类型 | 建议颜色 |
|------|----------|
| Concepts | 绿色 (#4CAF50) |
| Entities | 蓝色 (#2196F3) |
| Sources | 橙色 (#FF9800) |
| Synthesis | 紫色 (#9C27B0) |
"""

    def export_graph_json(self, output_path: str) -> str:
        """导出图谱数据为 JSON"""
        graph_data = {
            "generated_at": datetime.now().isoformat(),
            "stats": self.get_stats(),
            "nodes": list(self.nodes.values()),
            "edges": self.edges
        }

        output_file = self.config.base_dir / output_path
        output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(graph_data, f, indent=2, ensure_ascii=False)

        return str(output_file)

    def export_gephi_gexf(self, output_path: str) -> str:
        """
        导出为 Gephi 可读的 GEXF 格式

        GEXF (Graph Exchange XML Format) is supported by Gephi
        """
        output_file = self.config.base_dir / output_path
        output_file.parent.mkdir(parents=True, exist_ok=True)

        # 颜色映射
        color_map = {
            "concept": "#4CAF50",
            "entity": "#2196F3",
            "source": "#FF9800",
            "synthesis": "#9C27B0",
            "other": "#9E9E9E"
        }

        # 构建 GEXF XML
        xml_parts = ['''<?xml version="1.0" encoding="UTF-8"?>
<gexf xmlns="http://www.gexf.net/1.2draft" version="1.2">
    <meta lastmodifieddate="''' + datetime.now().strftime("%Y-%m-%d") + '''">
        <creator>Knowledge Base Exporter</creator>
        <description>Knowledge Graph Export</description>
    </meta>
    <graph defaultedgetype="undirected">
        <attributes class="node">
            <attribute id="0" title="type" type="string"/>
            <attribute id="1" title="source_count" type="integer"/>
            <attribute id="2" title="confidence" type="string"/>
        </attributes>
        <nodes>''']

        # 导出节点
        for node_id, node_data in self.nodes.items():
            color = color_map.get(node_data["type"], "#9E9E9E")
            source_count = node_data.get("source_count", 0)
            confidence = node_data.get("confidence", "unknown")

            xml_parts.append(f'''
            <node id="{node_id}" label="{node_data['label']}">
                <attvalues>
                    <attvalue for="0" value="{node_data['type']}"/>
                    <attvalue for="1" value="{source_count}"/>
                    <attvalue for="2" value="{confidence}"/>
                </attvalues>
                <viz:color xmlns:viz="http://www.gexf.net/1.2draft/viz" r="{int(color[1:3], 16)}" g="{int(color[3:5], 16)}" b="{int(color[5:7], 16)}"/>
            </node>''')

        xml_parts.append('''
        </nodes>
        <edges>''')

        # 导出边
        for edge_id, edge in enumerate(self.edges):
            if edge["source"] in self.nodes and edge["target"] in self.nodes:
                xml_parts.append(f'''
            <edge id="{edge_id}" source="{edge['source']}" target="{edge['target']}"/>''')

        xml_parts.append('''
        </edges>
    </graph>
</gexf>''')

        xml_content = "".join(xml_parts)
        output_file.write_text(xml_content, encoding='utf-8')

        return str(output_file)

    def export_d3_json(self, output_path: str) -> str:
        """
        导出为 D3.js 力导向图可读的 JSON 格式

        格式兼容 D3.js force simulation
        """
        output_file = self.config.base_dir / output_path
        output_file.parent.mkdir(parents=True, exist_ok=True)

        # 颜色映射
        color_map = {
            "concept": "#4CAF50",
            "entity": "#2196F3",
            "source": "#FF9800",
            "synthesis": "#9C27B0",
            "other": "#9E9E9E"
        }

        # 构建 D3.js 格式数据
        d3_data = {
            "nodes": [],
            "links": []
        }

        for node_id, node_data in self.nodes.items():
            d3_data["nodes"].append({
                "id": node_id,
                "label": node_data["label"],
                "type": node_data["type"],
                "color": color_map.get(node_data["type"], "#9E9E9E"),
                "source_count": node_data.get("source_count", 0),
                "confidence": node_data.get("confidence", "unknown"),
                "file": node_data["file"]
            })

        for edge in self.edges:
            if edge["source"] in self.nodes and edge["target"] in self.nodes:
                d3_data["links"].append({
                    "source": edge["source"],
                    "target": edge["target"],
                    "type": edge.get("type", "wikilink")
                })

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(d3_data, f, indent=2, ensure_ascii=False)

        return str(output_file)


def main():
    """命令行工具"""
    import argparse

    parser = argparse.ArgumentParser(description="Knowledge Graph Visualization")
    parser.add_argument("--stats", action="store_true", help="显示图谱统计")
    parser.add_argument("--html", help="生成 HTML 图谱到指定路径")
    parser.add_argument("--json", help="导出 JSON 到指定路径")
    parser.add_argument("--gephi", help="导出 GEXF 格式到指定路径（Gephi 可读）")
    parser.add_argument("--d3", help="导出 D3.js JSON 格式到指定路径")
    parser.add_argument("--obsidian", action="store_true", help="输出 Obsidian 配置指南")

    args = parser.parse_args()

    graph = KnowledgeGraph()
    graph.build_graph()

    if args.stats:
        stats = graph.get_stats()
        print("=== Knowledge Graph Statistics ===\n")
        print(f"Total Nodes: {stats['total_nodes']}")
        print(f"Total Edges: {stats['total_edges']}")
        print(f"Average Degree: {stats['avg_degree']:.2f}")
        print("\nNode Types:")
        for t, count in stats['node_types'].items():
            print(f"  {t}: {count}")

    if args.html:
        output = graph.generate_html(args.html)
        print(f"HTML graph saved to: {output}")

    if args.json:
        output = graph.export_graph_json(args.json)
        print(f"JSON graph saved to: {output}")

    if args.gephi:
        output = graph.export_gephi_gexf(args.gephi)
        print(f"GEXF graph saved to: {output}")

    if args.d3:
        output = graph.export_d3_json(args.d3)
        print(f"D3.js JSON graph saved to: {output}")

    if args.obsidian:
        print(graph.generate_obsidian_config())

    if not any([args.stats, args.html, args.json, args.gephi, args.d3, args.obsidian]):
        parser.print_help()


if __name__ == "__main__":
    main()
