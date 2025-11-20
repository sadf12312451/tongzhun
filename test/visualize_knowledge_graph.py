#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
知识图谱可视化脚本
以5大发展领域为核心，按月龄组织，展示详细评估项目
"""

import json
import networkx as nx
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from collections import defaultdict
import pandas as pd

# 设置颜色主题
DOMAIN_COLORS = {
    'domain_gross_motor': '#FF6B6B',      # 大运动 - 红色
    'domain_fine_motor': '#4ECDC4',       # 精细动作 - 青色
    'domain_adaptability': '#95E77E',     # 适应能力 - 绿色
    'domain_language': '#FFD93D',         # 语言能力 - 黄色
    'domain_social': '#A8E6CF'            # 社交行为 - 浅绿色
}

DOMAIN_NAMES = {
    'domain_gross_motor': '大运动',
    'domain_fine_motor': '精细动作',
    'domain_adaptability': '适应能力',
    'domain_language': '语言能力',
    'domain_social': '社交行为'
}

def load_knowledge_graph():
    """加载知识图谱数据"""
    with open('/workspace/backend/data/knowledge_graph/entities.json', 'r', encoding='utf-8') as f:
        entities_data = json.load(f)

    with open('/workspace/backend/data/knowledge_graph/relations.json', 'r', encoding='utf-8') as f:
        relations_data = json.load(f)

    with open('/workspace/backend/data/knowledge_graph/assessment_items.json', 'r', encoding='utf-8') as f:
        items_data = json.load(f)

    return entities_data, relations_data, items_data

def build_hierarchical_graph(entities_data, relations_data, items_data):
    """构建层次化的图结构"""
    G = nx.DiGraph()

    # 添加中心节点
    G.add_node('center', name='智慧幼教AI评估系统', type='center', level=0)

    # 添加5大领域节点
    domains = [e for e in entities_data['entities'] if e['type'] == 'Domain']
    for domain in domains:
        G.add_node(
            domain['id'],
            name=DOMAIN_NAMES.get(domain['id'], domain['name']),
            type='domain',
            level=1,
            color=DOMAIN_COLORS.get(domain['id'], '#999999'),
            description=domain['description']
        )
        G.add_edge('center', domain['id'])

    # 添加年龄组节点
    age_groups = [e for e in entities_data['entities'] if e['type'] == 'AgeGroup']

    # 按领域和月龄组织评估项目
    domain_age_items = defaultdict(lambda: defaultdict(list))

    # 修正：使用正确的键名 assessment_items
    for item in items_data['assessment_items']:
        # 构建domain_id
        domain_id_map = {
            '大运动': 'domain_gross_motor',
            '精细动作': 'domain_fine_motor',
            '适应能力': 'domain_adaptability',
            '语言': 'domain_language',  # 修正：语言，不是语言能力
            '社会行为': 'domain_social'  # 修正：社会行为，不是社交行为
        }
        domain_id = domain_id_map.get(item['domain'], 'domain_gross_motor')

        # 构建age_group_id
        age_month = item['age_month']
        if age_month <= 12:
            age_group_id = f'age_month_{age_month}'
        elif age_month <= 24:
            age_group_id = f'age_month_{age_month}'
        elif age_month <= 36:
            age_group_id = f'age_month_{age_month}'
        else:
            age_group_id = f'age_month_{age_month}'

        domain_age_items[domain_id][age_group_id].append(item)

    # 为每个领域添加年龄节点和评估项目
    for domain_id in domain_age_items:
        for age_group_id in sorted(domain_age_items[domain_id].keys()):
            age_node_id = f"{domain_id}_{age_group_id}"

            # 从age_group_id提取月龄信息
            if 'age_month_' in age_group_id:
                month = int(age_group_id.split('_')[-1])
                age_name = f"{month}月龄"
            else:
                age_name = age_group_id

            G.add_node(
                age_node_id,
                name=age_name,
                type='age_group',
                level=2,
                domain_id=domain_id,
                color=DOMAIN_COLORS.get(domain_id, '#999999')
            )
            G.add_edge(domain_id, age_node_id)

            # 添加该年龄段的评估项目
            items = domain_age_items[domain_id][age_group_id]
            for item in items[:3]:  # 只显示前3个项目，避免过于密集
                item_node_id = f"item_{item['item_id']}"
                G.add_node(
                    item_node_id,
                    name=item['description'][:20] + '...' if len(item['description']) > 20 else item['description'],
                    full_content=item['description'],
                    type='assessment_item',
                    level=3,
                    domain_id=domain_id,
                    color=DOMAIN_COLORS.get(domain_id, '#999999'),
                    policy_reference=item.get('policy_reference', ''),
                    age_month=item.get('age_month', 0)
                )
                G.add_edge(age_node_id, item_node_id)

    return G

def create_radial_layout(G):
    """创建径向布局"""
    pos = {}

    # 中心节点
    pos['center'] = (0, 0)

    # 第一层：5大领域
    domains = [n for n in G.nodes() if G.nodes[n].get('type') == 'domain']
    domain_angle = 2 * np.pi / len(domains) if domains else 1
    for i, domain in enumerate(domains):
        angle = i * domain_angle
        pos[domain] = (2 * np.cos(angle), 2 * np.sin(angle))

    # 第二层：年龄组
    for domain in domains:
        age_groups = [n for n in G.successors(domain) if G.nodes[n].get('type') == 'age_group']
        if age_groups:
            # 计算该领域的角度范围
            domain_angle_base = domains.index(domain) * domain_angle
            angle_range = domain_angle * 0.8  # 使用80%的角度范围
            angle_step = angle_range / (len(age_groups) + 1) if len(age_groups) > 0 else 0

            for j, age_group in enumerate(sorted(age_groups)):
                angle = domain_angle_base - angle_range/2 + (j+1) * angle_step
                pos[age_group] = (4 * np.cos(angle), 4 * np.sin(angle))

                # 第三层：评估项目
                items = [n for n in G.successors(age_group) if G.nodes[n].get('type') == 'assessment_item']
                if items:
                    item_angle_range = angle_step * 0.6
                    item_angle_step = item_angle_range / (len(items) + 1) if len(items) > 0 else 0

                    for k, item in enumerate(items):
                        item_angle = angle - item_angle_range/2 + (k+1) * item_angle_step
                        pos[item] = (6 * np.cos(item_angle), 6 * np.sin(item_angle))

    return pos

def create_interactive_plot(G, pos):
    """创建交互式Plotly图表"""
    edge_trace = []

    # 绘制边，跳过没有位置的节点
    for edge in G.edges():
        if edge[0] in pos and edge[1] in pos:
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]

            edge_trace.append(
                go.Scatter(
                    x=[x0, x1, None],
                    y=[y0, y1, None],
                    mode='lines',
                    line=dict(width=0.5, color='#888'),
                    hoverinfo='none',
                    showlegend=False
                )
            )

    # 按类型创建节点
    node_traces = []

    # 中心节点
    center_nodes = [n for n in G.nodes() if G.nodes[n].get('type') == 'center' and n in pos]
    if center_nodes:
        center_x = [pos[n][0] for n in center_nodes]
        center_y = [pos[n][1] for n in center_nodes]
        center_text = [G.nodes[n]['name'] for n in center_nodes]

        node_traces.append(
            go.Scatter(
                x=center_x, y=center_y,
                mode='markers+text',
                name='中心',
                marker=dict(size=30, color='#FF4136'),
                text=center_text,
                textposition='top center',
                hoverinfo='text',
                hovertext=center_text
            )
        )

    # 领域节点
    for domain_id, domain_name in DOMAIN_NAMES.items():
        domain_nodes = [n for n in G.nodes() if n == domain_id and n in pos]
        if domain_nodes:
            domain_x = [pos[n][0] for n in domain_nodes]
            domain_y = [pos[n][1] for n in domain_nodes]
            domain_text = [G.nodes[n]['name'] for n in domain_nodes]
            domain_hover = [f"{G.nodes[n]['name']}<br>{G.nodes[n].get('description', '')}" for n in domain_nodes]

            node_traces.append(
                go.Scatter(
                    x=domain_x, y=domain_y,
                    mode='markers+text',
                    name=domain_name,
                    marker=dict(size=25, color=DOMAIN_COLORS[domain_id]),
                    text=domain_text,
                    textposition='top center',
                    hoverinfo='text',
                    hovertext=domain_hover
                )
            )

    # 年龄组节点
    age_nodes = [n for n in G.nodes() if G.nodes[n].get('type') == 'age_group' and n in pos]
    if age_nodes:
        # 按领域分组
        for domain_id in DOMAIN_NAMES.keys():
            domain_age_nodes = [n for n in age_nodes if G.nodes[n].get('domain_id') == domain_id]
            if domain_age_nodes:
                age_x = [pos[n][0] for n in domain_age_nodes]
                age_y = [pos[n][1] for n in domain_age_nodes]
                age_text = [G.nodes[n]['name'] for n in domain_age_nodes]

                node_traces.append(
                    go.Scatter(
                        x=age_x, y=age_y,
                        mode='markers+text',
                        name=f'{DOMAIN_NAMES[domain_id]}-月龄',
                        marker=dict(
                            size=15,
                            color=DOMAIN_COLORS[domain_id],
                            symbol='square',
                            opacity=0.7
                        ),
                        text=age_text,
                        textposition='top center',
                        textfont=dict(size=9),
                        hoverinfo='text',
                        hovertext=age_text,
                        showlegend=False
                    )
                )

    # 评估项目节点
    item_nodes = [n for n in G.nodes() if G.nodes[n].get('type') == 'assessment_item' and n in pos]
    if item_nodes:
        for domain_id in DOMAIN_NAMES.keys():
            domain_item_nodes = [n for n in item_nodes if G.nodes[n].get('domain_id') == domain_id]
            if domain_item_nodes:
                item_x = [pos[n][0] for n in domain_item_nodes]
                item_y = [pos[n][1] for n in domain_item_nodes]
                item_text = [G.nodes[n]['name'] for n in domain_item_nodes]
                item_hover = [
                    f"<b>评估项目</b><br>" +
                    f"内容: {G.nodes[n]['full_content']}<br>" +
                    f"政策: {G.nodes[n].get('policy_reference', '')}<br>" +
                    f"月龄: {G.nodes[n].get('age_month', 0)}月"
                    for n in domain_item_nodes
                ]

                node_traces.append(
                    go.Scatter(
                        x=item_x, y=item_y,
                        mode='markers',
                        name=f'{DOMAIN_NAMES[domain_id]}-项目',
                        marker=dict(
                            size=8,
                            color=DOMAIN_COLORS[domain_id],
                            symbol='circle',
                            opacity=0.5
                        ),
                        hoverinfo='text',
                        hovertext=item_hover,
                        showlegend=False
                    )
                )

    # 创建图表
    fig = go.Figure(data=edge_trace + node_traces)

    fig.update_layout(
        title={
            'text': '智慧幼教AI评估系统 - 知识图谱可视化<br><sub>基于WS/T 580-2017标准，以5大发展领域为核心</sub>',
            'x': 0.5,
            'xanchor': 'center'
        },
        showlegend=True,
        hovermode='closest',
        margin=dict(b=20, l=5, r=5, t=80),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        plot_bgcolor='white',
        height=800,
        width=1200,
        legend=dict(
            x=1.05,
            y=1,
            bgcolor='rgba(255, 255, 255, 0.8)',
            bordercolor='black',
            borderwidth=1
        )
    )

    return fig

def create_statistics_chart(entities_data, items_data):
    """创建统计图表"""
    # 统计各领域的评估项目数量
    domain_counts = defaultdict(int)
    age_domain_counts = defaultdict(lambda: defaultdict(int))

    # 领域映射
    domain_id_map = {
        '大运动': 'domain_gross_motor',
        '精细动作': 'domain_fine_motor',
        '适应能力': 'domain_adaptability',
        '语言': 'domain_language',  # 修正：语言，不是语言能力
        '社会行为': 'domain_social'  # 修正：社会行为，不是社交行为
    }

    for item in items_data['assessment_items']:
        domain_id = domain_id_map.get(item['domain'], 'domain_gross_motor')
        age_month = item['age_month']

        domain_counts[domain_id] += 1

        # 按月龄范围分组
        if age_month <= 6:
            age_range = '0-6月'
        elif age_month <= 12:
            age_range = '7-12月'
        elif age_month <= 18:
            age_range = '13-18月'
        elif age_month <= 24:
            age_range = '19-24月'
        elif age_month <= 36:
            age_range = '25-36月'
        elif age_month <= 48:
            age_range = '37-48月'
        elif age_month <= 60:
            age_range = '49-60月'
        else:
            age_range = '61-72月'

        age_domain_counts[age_range][domain_id] += 1

    # 创建子图
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('各领域评估项目总数', '各月龄段评估项目分布',
                       '评估项目月龄覆盖热图', '知识图谱实体统计'),
        specs=[[{'type': 'bar'}, {'type': 'bar'}],
               [{'type': 'heatmap'}, {'type': 'pie'}]]
    )

    # 1. 各领域评估项目总数
    domains = list(DOMAIN_NAMES.keys())
    domain_labels = list(DOMAIN_NAMES.values())
    domain_values = [domain_counts.get(d, 0) for d in domains]
    domain_colors_list = [DOMAIN_COLORS[d] for d in domains]

    fig.add_trace(
        go.Bar(
            x=domain_labels,
            y=domain_values,
            marker_color=domain_colors_list,
            text=domain_values,
            textposition='auto',
            name='评估项目数'
        ),
        row=1, col=1
    )

    # 2. 各月龄段评估项目分布
    age_ranges = sorted(age_domain_counts.keys())

    for domain_id, domain_name in DOMAIN_NAMES.items():
        values = [age_domain_counts[age][domain_id] for age in age_ranges]
        fig.add_trace(
            go.Bar(
                x=age_ranges,
                y=values,
                name=domain_name,
                marker_color=DOMAIN_COLORS[domain_id]
            ),
            row=1, col=2
        )

    # 3. 评估项目月龄覆盖热图
    heatmap_data = []
    for domain_name in domain_labels:
        domain_id = [k for k, v in DOMAIN_NAMES.items() if v == domain_name][0]
        row_data = [age_domain_counts[age][domain_id] for age in age_ranges[:10]]  # 只显示前10个月龄段
        heatmap_data.append(row_data)

    fig.add_trace(
        go.Heatmap(
            z=heatmap_data,
            x=age_ranges[:10],
            y=domain_labels,
            colorscale='YlOrRd',
            text=heatmap_data,
            texttemplate='%{text}',
            textfont={"size": 10}
        ),
        row=2, col=1
    )

    # 4. 知识图谱实体统计
    entity_counts = entities_data['meta']['entity_counts']
    fig.add_trace(
        go.Pie(
            labels=['政策标准', '年龄阶段', '月龄段', '发展领域', '评估项目'],
            values=[
                entity_counts['PolicyStandard'],
                entity_counts['AgePhase'],
                entity_counts['AgeGroup'],
                entity_counts['Domain'],
                entity_counts['AssessmentItem']
            ],
            hole=0.3,
            marker=dict(colors=['#FF4136', '#FF851B', '#FFDC00', '#2ECC40', '#0074D9'])
        ),
        row=2, col=2
    )

    fig.update_layout(
        title='智慧幼教AI评估系统 - 知识图谱统计分析',
        showlegend=True,
        height=800,
        width=1400
    )

    return fig

def main():
    """主函数"""
    print("=" * 60)
    print("智慧幼教AI评估系统 - 知识图谱可视化")
    print("=" * 60)

    # 加载数据
    print("\n📊 加载知识图谱数据...")
    entities_data, relations_data, items_data = load_knowledge_graph()

    print(f"✅ 加载完成:")
    print(f"  - 实体总数: {entities_data['meta']['total_entities']}")
    print(f"  - 关系总数: {len(relations_data['relations'])}")
    print(f"  - 评估项目: {len(items_data['assessment_items'])}")

    # 构建图
    print("\n🔨 构建层次化图结构...")
    G = build_hierarchical_graph(entities_data, relations_data, items_data)
    print(f"✅ 图构建完成: {G.number_of_nodes()} 个节点, {G.number_of_edges()} 条边")

    # 创建布局
    print("\n📐 计算径向布局...")
    pos = create_radial_layout(G)

    # 创建交互式图表
    print("\n🎨 生成交互式可视化...")
    fig1 = create_interactive_plot(G, pos)
    fig1.write_html('/workspace/knowledge_graph_visualization.html')
    print("✅ 知识图谱可视化已保存: knowledge_graph_visualization.html")

    # 创建统计图表
    print("\n📈 生成统计分析图表...")
    fig2 = create_statistics_chart(entities_data, items_data)
    fig2.write_html('/workspace/knowledge_graph_statistics.html')
    print("✅ 统计分析图表已保存: knowledge_graph_statistics.html")

    # 生成文本报告
    print("\n📝 生成知识图谱分析报告...")

    # 统计各领域信息
    domain_stats = defaultdict(lambda: {
        'total_items': 0,
        'age_groups': set(),
        'min_age': 999,
        'max_age': 0
    })

    # 领域映射
    domain_id_map = {
        '大运动': 'domain_gross_motor',
        '精细动作': 'domain_fine_motor',
        '适应能力': 'domain_adaptability',
        '语言': 'domain_language',  # 修正：语言，不是语言能力
        '社会行为': 'domain_social'  # 修正：社会行为，不是社交行为
    }

    for item in items_data['assessment_items']:
        domain_id = domain_id_map.get(item['domain'], 'domain_gross_motor')
        age_month = item['age_month']

        domain_stats[domain_id]['total_items'] += 1
        domain_stats[domain_id]['age_groups'].add(age_month)
        domain_stats[domain_id]['min_age'] = min(domain_stats[domain_id]['min_age'], age_month)
        domain_stats[domain_id]['max_age'] = max(domain_stats[domain_id]['max_age'], age_month)

    report = []
    report.append("# 知识图谱分析报告\n")
    report.append("## 基础信息")
    report.append(f"- 标准依据: WS/T 580-2017《0-6岁儿童发育行为评估标准》")
    report.append(f"- 实体总数: {entities_data['meta']['total_entities']}")
    report.append(f"- 关系总数: {len(relations_data['relations'])}")
    report.append(f"- 评估项目总数: {len(items_data['assessment_items'])}\n")

    report.append("## 五大发展领域分析\n")
    for domain_id, domain_name in DOMAIN_NAMES.items():
        stats = domain_stats[domain_id]
        report.append(f"### {domain_name}")
        report.append(f"- 评估项目数: {stats['total_items']}")
        report.append(f"- 覆盖月龄段: {len(stats['age_groups'])} 个")
        if stats['min_age'] < 999 and stats['max_age'] > 0:
            report.append(f"- 月龄范围: {stats['min_age']}-{stats['max_age']} 月")
        if len(stats['age_groups']) > 0:
            report.append(f"- 平均每月龄段项目数: {stats['total_items']/len(stats['age_groups']):.1f}")
        report.append("")

    report.append("## 可视化说明\n")
    report.append("### 图形结构")
    report.append("- **中心节点**: 智慧幼教AI评估系统")
    report.append("- **第一层（领域）**: 5大发展领域，用不同颜色区分")
    report.append("- **第二层（月龄）**: 各领域下的月龄段分组")
    report.append("- **第三层（项目）**: 具体的评估测查项目（示例）\n")

    report.append("### 交互功能")
    report.append("- 鼠标悬停查看详细信息")
    report.append("- 点击图例可显示/隐藏特定类别")
    report.append("- 支持缩放和平移操作")
    report.append("- 双击重置视图\n")

    report_content = '\n'.join(report)
    with open('/workspace/knowledge_graph_report.md', 'w', encoding='utf-8') as f:
        f.write(report_content)
    print("✅ 分析报告已保存: knowledge_graph_report.md")

    print("\n" + "=" * 60)
    print("✨ 所有文件生成完成！")
    print("\n📁 生成的文件:")
    print("  1. knowledge_graph_visualization.html - 交互式知识图谱")
    print("  2. knowledge_graph_statistics.html - 统计分析图表")
    print("  3. knowledge_graph_report.md - 文本分析报告")
    print("\n💡 提示: 在浏览器中打开HTML文件查看交互式可视化")
    print("=" * 60)

if __name__ == "__main__":
    main()