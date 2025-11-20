#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
增强版知识图谱可视化 - 更美观的展示方案
支持多种布局方式和高级视觉效果
"""

import json
import networkx as nx
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from collections import defaultdict
import pandas as pd
import colorsys
import math

# 配色方案 - 使用渐变色系
def generate_gradient_colors(n, base_hue=0.6):
    """生成渐变色系"""
    colors = []
    for i in range(n):
        hue = (base_hue + i * 0.15) % 1.0
        saturation = 0.7 - (i * 0.05)
        lightness = 0.6 + (i * 0.05)
        rgb = colorsys.hls_to_rgb(hue, lightness, saturation)
        colors.append(f'rgb({int(rgb[0]*255)},{int(rgb[1]*255)},{int(rgb[2]*255)})')
    return colors

# 专业配色方案
PROFESSIONAL_COLORS = {
    'domain_gross_motor': '#FF6B9D',      # 大运动 - 珊瑚粉
    'domain_fine_motor': '#C44569',       # 精细动作 - 深玫瑰
    'domain_adaptability': '#723C70',     # 适应能力 - 紫罗兰
    'domain_language': '#5C4D7D',         # 语言能力 - 深紫
    'domain_social': '#455A8B'            # 社交行为 - 靛蓝
}

# 柔和配色方案
SOFT_COLORS = {
    'domain_gross_motor': '#FFB6C1',      # 浅粉红
    'domain_fine_motor': '#87CEEB',       # 天蓝色
    'domain_adaptability': '#98FB98',     # 淡绿色
    'domain_language': '#DDA0DD',         # 梅红色
    'domain_social': '#F0E68C'            # 卡其色
}

# 活力配色方案
VIBRANT_COLORS = {
    'domain_gross_motor': '#FF1744',      # 红色
    'domain_fine_motor': '#00E676',       # 绿色
    'domain_adaptability': '#FFD600',     # 黄色
    'domain_language': '#2979FF',         # 蓝色
    'domain_social': '#E040FB'            # 紫色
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

def create_sunburst_chart(items_data):
    """创建旭日图（Sunburst Chart）- 层次结构可视化"""

    # 准备数据
    labels = ['智慧幼教AI']
    parents = ['']
    values = [261]
    colors = ['#FFFFFF']

    # 领域映射
    domain_map = {
        '大运动': 'domain_gross_motor',
        '精细动作': 'domain_fine_motor',
        '适应能力': 'domain_adaptability',
        '语言': 'domain_language',
        '社会行为': 'domain_social'
    }

    # 统计数据
    domain_stats = defaultdict(lambda: defaultdict(list))

    for item in items_data['assessment_items']:
        domain = item['domain']
        age_month = item['age_month']

        # 按年龄段分组
        if age_month <= 6:
            age_group = '0-6月'
        elif age_month <= 12:
            age_group = '7-12月'
        elif age_month <= 24:
            age_group = '1-2岁'
        elif age_month <= 36:
            age_group = '2-3岁'
        elif age_month <= 48:
            age_group = '3-4岁'
        elif age_month <= 60:
            age_group = '4-5岁'
        elif age_month <= 72:
            age_group = '5-6岁'
        else:
            age_group = '6-7岁'

        domain_stats[domain][age_group].append(item)

    # 添加领域层
    for domain_cn, domain_id in domain_map.items():
        if domain_cn in domain_stats:
            labels.append(domain_cn)
            parents.append('智慧幼教AI')
            values.append(sum(len(items) for items in domain_stats[domain_cn].values()))
            colors.append(VIBRANT_COLORS[domain_id])

    # 添加年龄段层
    for domain_cn in domain_stats:
        for age_group in sorted(domain_stats[domain_cn].keys()):
            items = domain_stats[domain_cn][age_group]
            if items:
                labels.append(f"{domain_cn}-{age_group}")
                parents.append(domain_cn)
                values.append(len(items))
                # 使用领域颜色的淡化版本
                domain_id = domain_map[domain_cn]
                base_color = VIBRANT_COLORS[domain_id]
                colors.append(base_color)

    # 创建旭日图
    fig = go.Figure(go.Sunburst(
        labels=labels,
        parents=parents,
        values=values,
        branchvalues="total",
        marker=dict(
            colors=colors,
            line=dict(color='white', width=2)
        ),
        textinfo="label+value+percent parent",
        hovertemplate='<b>%{label}</b><br>评估项目数: %{value}<br>占比: %{percentParent}<extra></extra>',
        insidetextfont=dict(size=12, family='Arial')
    ))

    fig.update_layout(
        title={
            'text': '知识图谱层次结构 - 旭日图',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 20, 'family': 'Arial Black'}
        },
        width=900,
        height=900,
        margin=dict(l=10, r=10, t=60, b=10),
        paper_bgcolor='#F5F5F5',
        plot_bgcolor='#FFFFFF'
    )

    return fig

def create_3d_network(entities_data, items_data):
    """创建3D网络图 - 立体空间展示"""

    G = nx.Graph()

    # 添加中心节点
    G.add_node('center', name='智慧幼教AI', type='center', level=0)

    # 添加领域节点
    domains = [e for e in entities_data['entities'] if e['type'] == 'Domain']
    for domain in domains:
        G.add_node(domain['id'],
                  name=DOMAIN_NAMES.get(domain['id'], domain['name']),
                  type='domain',
                  level=1)
        G.add_edge('center', domain['id'])

    # 统计月龄分布
    domain_map = {
        '大运动': 'domain_gross_motor',
        '精细动作': 'domain_fine_motor',
        '适应能力': 'domain_adaptability',
        '语言': 'domain_language',
        '社会行为': 'domain_social'
    }

    domain_ages = defaultdict(set)
    for item in items_data['assessment_items']:
        domain_id = domain_map.get(item['domain'])
        if domain_id:
            domain_ages[domain_id].add(item['age_month'])

    # 添加月龄节点（简化版，每个领域只显示关键月龄）
    key_months = [1, 3, 6, 12, 18, 24, 36, 48, 60, 72]
    for domain_id, ages in domain_ages.items():
        for month in key_months:
            if month in ages or any(abs(age - month) <= 2 for age in ages):
                node_id = f"{domain_id}_month_{month}"
                G.add_node(node_id,
                          name=f"{month}月",
                          type='age',
                          level=2)
                G.add_edge(domain_id, node_id)

    # 使用3D力导向布局
    pos_3d = nx.spring_layout(G, dim=3, k=2, iterations=50)

    # 提取坐标
    Xn = [pos_3d[node][0] for node in G.nodes()]
    Yn = [pos_3d[node][1] for node in G.nodes()]
    Zn = [pos_3d[node][2] for node in G.nodes()]

    # 边的坐标
    Xe = []
    Ye = []
    Ze = []
    for edge in G.edges():
        Xe += [pos_3d[edge[0]][0], pos_3d[edge[1]][0], None]
        Ye += [pos_3d[edge[0]][1], pos_3d[edge[1]][1], None]
        Ze += [pos_3d[edge[0]][2], pos_3d[edge[1]][2], None]

    # 节点颜色和大小
    node_colors = []
    node_sizes = []
    node_texts = []

    for node in G.nodes():
        node_data = G.nodes[node]
        if node_data.get('type') == 'center':
            node_colors.append('#FFD700')
            node_sizes.append(30)
        elif node_data.get('type') == 'domain':
            node_colors.append(VIBRANT_COLORS.get(node, '#999'))
            node_sizes.append(20)
        else:
            # 根据所属领域着色
            domain_id = node.split('_month_')[0] if '_month_' in node else 'domain_gross_motor'
            node_colors.append(SOFT_COLORS.get(domain_id, '#DDD'))
            node_sizes.append(10)
        node_texts.append(node_data.get('name', node))

    # 创建3D图
    trace_edges = go.Scatter3d(
        x=Xe, y=Ye, z=Ze,
        mode='lines',
        line=dict(color='rgba(150,150,150,0.3)', width=1),
        hoverinfo='none',
        showlegend=False
    )

    trace_nodes = go.Scatter3d(
        x=Xn, y=Yn, z=Zn,
        mode='markers+text',
        marker=dict(
            size=node_sizes,
            color=node_colors,
            line=dict(color='white', width=1),
            opacity=0.9
        ),
        text=node_texts,
        textposition='top center',
        textfont=dict(size=10, color='#333'),
        hovertext=node_texts,
        hoverinfo='text',
        showlegend=False
    )

    fig = go.Figure(data=[trace_edges, trace_nodes])

    fig.update_layout(
        title={
            'text': '知识图谱3D网络 - 空间结构',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 20, 'family': 'Arial Black'}
        },
        width=1000,
        height=800,
        showlegend=False,
        scene=dict(
            xaxis=dict(showbackground=False, showticklabels=False, showgrid=False, zeroline=False),
            yaxis=dict(showbackground=False, showticklabels=False, showgrid=False, zeroline=False),
            zaxis=dict(showbackground=False, showticklabels=False, showgrid=False, zeroline=False),
            camera=dict(
                eye=dict(x=1.5, y=1.5, z=1.5),
                center=dict(x=0, y=0, z=0),
                up=dict(x=0, y=0, z=1)
            ),
            bgcolor='#F8F8F8'
        ),
        margin=dict(l=0, r=0, t=60, b=0),
        paper_bgcolor='#F5F5F5'
    )

    return fig

def create_circular_packing(items_data):
    """创建圆形包装图（Circle Packing）- 嵌套圆形展示"""

    # 准备数据结构
    domain_map = {
        '大运动': 'domain_gross_motor',
        '精细动作': 'domain_fine_motor',
        '适应能力': 'domain_adaptability',
        '语言': 'domain_language',
        '社会行为': 'domain_social'
    }

    # 统计各领域各月龄的项目数
    data = []

    for domain_cn, domain_id in domain_map.items():
        domain_items = [item for item in items_data['assessment_items'] if item['domain'] == domain_cn]

        if domain_items:
            # 按月龄分组
            age_groups = defaultdict(list)
            for item in domain_items:
                age_month = item['age_month']
                if age_month <= 12:
                    group = f'0-1岁'
                elif age_month <= 24:
                    group = f'1-2岁'
                elif age_month <= 36:
                    group = f'2-3岁'
                elif age_month <= 48:
                    group = f'3-4岁'
                elif age_month <= 60:
                    group = f'4-5岁'
                else:
                    group = f'5-7岁'
                age_groups[group].append(item)

            # 生成圆形数据
            for age_group, items in age_groups.items():
                data.append({
                    'domain': domain_cn,
                    'age_group': age_group,
                    'count': len(items),
                    'color': PROFESSIONAL_COLORS[domain_id]
                })

    # 创建气泡图
    fig = go.Figure()

    # 按领域分组添加气泡
    for domain_cn in domain_map.keys():
        domain_data = [d for d in data if d['domain'] == domain_cn]
        if domain_data:
            x_values = []
            y_values = []
            sizes = []
            texts = []

            # 计算位置（按领域分区）
            domain_idx = list(domain_map.keys()).index(domain_cn)
            angle = 2 * np.pi * domain_idx / len(domain_map)
            base_x = 3 * np.cos(angle)
            base_y = 3 * np.sin(angle)

            for i, d in enumerate(domain_data):
                # 在领域区域内分散
                offset_angle = 2 * np.pi * i / len(domain_data)
                offset_r = 0.8
                x = base_x + offset_r * np.cos(offset_angle)
                y = base_y + offset_r * np.sin(offset_angle)

                x_values.append(x)
                y_values.append(y)
                sizes.append(d['count'] * 5)
                texts.append(f"{d['age_group']}<br>{d['count']}项")

            fig.add_trace(go.Scatter(
                x=x_values,
                y=y_values,
                mode='markers+text',
                marker=dict(
                    size=sizes,
                    color=PROFESSIONAL_COLORS[domain_map[domain_cn]],
                    opacity=0.7,
                    line=dict(color='white', width=2)
                ),
                text=texts,
                textposition='middle center',
                textfont=dict(size=10, color='white', family='Arial Black'),
                name=domain_cn,
                hovertemplate=f'<b>{domain_cn}</b><br>%{{text}}<extra></extra>'
            ))

    # 添加中心节点
    fig.add_trace(go.Scatter(
        x=[0],
        y=[0],
        mode='markers+text',
        marker=dict(
            size=80,
            color='#FFD700',
            opacity=0.9,
            line=dict(color='white', width=3)
        ),
        text=['智慧幼教<br>AI评估'],
        textposition='middle center',
        textfont=dict(size=14, color='#333', family='Arial Black'),
        name='中心',
        showlegend=False,
        hoverinfo='skip'
    ))

    fig.update_layout(
        title={
            'text': '评估项目分布 - 圆形包装图',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 20, 'family': 'Arial Black'}
        },
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, scaleanchor='x'),
        width=900,
        height=900,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.15,
            xanchor="center",
            x=0.5,
            bgcolor='rgba(255,255,255,0.8)',
            bordercolor='#333',
            borderwidth=1
        ),
        plot_bgcolor='#FAFAFA',
        paper_bgcolor='#F5F5F5',
        margin=dict(l=50, r=50, t=80, b=100)
    )

    return fig

def create_heatmap_timeline(items_data):
    """创建时间线热力图 - 展示发展进程"""

    # 准备数据矩阵
    domains = ['大运动', '精细动作', '适应能力', '语言', '社会行为']
    months = list(range(1, 85))  # 1-84月

    # 初始化矩阵
    matrix = np.zeros((len(domains), len(months)))

    # 填充数据
    for item in items_data['assessment_items']:
        if item['domain'] in domains and 1 <= item['age_month'] <= 84:
            domain_idx = domains.index(item['domain'])
            month_idx = item['age_month'] - 1
            matrix[domain_idx][month_idx] += 1

    # 应用平滑处理
    from scipy.ndimage import gaussian_filter1d
    for i in range(len(domains)):
        matrix[i] = gaussian_filter1d(matrix[i], sigma=2)

    # 创建热力图
    fig = go.Figure(data=go.Heatmap(
        z=matrix,
        x=[f'{m}月' if m <= 12 else f'{m//12}岁{m%12}月' if m % 12 > 0 else f'{m//12}岁'
           for m in months],
        y=domains,
        colorscale=[
            [0, '#FFFFFF'],
            [0.25, '#FFE4E1'],
            [0.5, '#FFA07A'],
            [0.75, '#FF6347'],
            [1, '#8B0000']
        ],
        showscale=True,
        colorbar=dict(
            title=dict(text='评估项目密度', side='right'),
            thickness=15,
            len=0.7,
            bgcolor='rgba(255,255,255,0.8)',
            bordercolor='#333',
            borderwidth=1
        ),
        hovertemplate='<b>%{y}</b><br>月龄: %{x}<br>项目密度: %{z:.2f}<extra></extra>'
    ))

    # 添加年龄段分隔线
    age_milestones = [12, 24, 36, 48, 60, 72]
    shapes = []
    annotations = []

    for milestone in age_milestones:
        shapes.append(dict(
            type='line',
            x0=milestone - 0.5,
            x1=milestone - 0.5,
            y0=-0.5,
            y1=4.5,
            line=dict(color='rgba(0,0,0,0.3)', width=1, dash='dot')
        ))

        annotations.append(dict(
            x=milestone - 0.5,
            y=5,
            text=f'{milestone//12}岁',
            showarrow=False,
            font=dict(size=10, color='#666'),
            xanchor='center'
        ))

    fig.update_layout(
        title={
            'text': '儿童发展评估时间线 - 热力图',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 20, 'family': 'Arial Black'}
        },
        xaxis=dict(
            title='年龄',
            tickmode='array',
            tickvals=list(range(0, 84, 6)),
            ticktext=[f'{m}月' if m <= 12 else f'{m//12}岁' for m in range(0, 84, 6)],
            showgrid=False
        ),
        yaxis=dict(
            title='发展领域',
            showgrid=False
        ),
        width=1400,
        height=500,
        shapes=shapes,
        annotations=annotations,
        plot_bgcolor='white',
        paper_bgcolor='#F5F5F5',
        margin=dict(l=100, r=100, t=80, b=60)
    )

    return fig

def create_radar_comparison(items_data):
    """创建雷达图 - 多维度对比"""

    # 按年龄段统计各领域项目数
    age_groups = {
        '0-1岁': (0, 12),
        '1-2岁': (13, 24),
        '2-3岁': (25, 36),
        '3-4岁': (37, 48),
        '4-5岁': (49, 60),
        '5-6岁': (61, 72),
        '6-7岁': (73, 84)
    }

    domains = ['大运动', '精细动作', '适应能力', '语言', '社会行为']

    fig = go.Figure()

    colors = generate_gradient_colors(len(age_groups))

    for idx, (age_group, (min_month, max_month)) in enumerate(age_groups.items()):
        values = []
        for domain in domains:
            count = sum(1 for item in items_data['assessment_items']
                       if item['domain'] == domain and min_month <= item['age_month'] <= max_month)
            values.append(count)

        # 归一化到0-100
        max_val = max(values) if values else 1
        values_norm = [v / max_val * 100 for v in values]

        fig.add_trace(go.Scatterpolar(
            r=values_norm,
            theta=domains,
            fill='toself',
            name=age_group,
            line=dict(color=colors[idx], width=2),
            marker=dict(size=8, color=colors[idx]),
            opacity=0.6,
            hovertemplate='%{theta}<br>%{r:.1f}%<extra></extra>'
        ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                tickmode='array',
                tickvals=[0, 25, 50, 75, 100],
                ticktext=['0%', '25%', '50%', '75%', '100%']
            ),
            angularaxis=dict(
                direction='clockwise',
                period=5
            ),
            bgcolor='#FAFAFA'
        ),
        showlegend=True,
        legend=dict(
            orientation="v",
            yanchor="middle",
            y=0.5,
            xanchor="left",
            x=1.05,
            bgcolor='rgba(255,255,255,0.8)',
            bordercolor='#333',
            borderwidth=1
        ),
        title={
            'text': '各年龄段能力发展雷达图',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 20, 'family': 'Arial Black'}
        },
        width=900,
        height=700,
        paper_bgcolor='#F5F5F5',
        margin=dict(l=80, r=200, t=80, b=80)
    )

    return fig

def create_combined_dashboard():
    """创建综合仪表板"""

    # 加载数据
    entities_data, relations_data, items_data = load_knowledge_graph()

    print("=" * 60)
    print("智慧幼教AI评估系统 - 美观知识图谱可视化")
    print("=" * 60)
    print(f"\n📊 数据概览:")
    print(f"  - 实体总数: {entities_data['meta']['total_entities']}")
    print(f"  - 关系总数: {len(relations_data['relations'])}")
    print(f"  - 评估项目: {len(items_data['assessment_items'])}")

    # 生成各种可视化
    print("\n🎨 生成可视化图表...")

    # 1. 旭日图
    print("  1. 创建旭日图...")
    fig1 = create_sunburst_chart(items_data)
    fig1.write_html('/workspace/kg_visual_sunburst.html')

    # 2. 3D网络图
    print("  2. 创建3D网络图...")
    fig2 = create_3d_network(entities_data, items_data)
    fig2.write_html('/workspace/kg_visual_3d_network.html')

    # 3. 圆形包装图
    print("  3. 创建圆形包装图...")
    fig3 = create_circular_packing(items_data)
    fig3.write_html('/workspace/kg_visual_circle_packing.html')

    # 4. 时间线热力图
    print("  4. 创建时间线热力图...")
    fig4 = create_heatmap_timeline(items_data)
    fig4.write_html('/workspace/kg_visual_heatmap.html')

    # 5. 雷达对比图
    print("  5. 创建雷达对比图...")
    fig5 = create_radar_comparison(items_data)
    fig5.write_html('/workspace/kg_visual_radar.html')

    # 创建综合仪表板HTML
    print("\n📝 生成综合仪表板...")

    dashboard_html = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>智慧幼教AI评估系统 - 知识图谱可视化仪表板</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Microsoft YaHei', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }

        .header {
            text-align: center;
            color: white;
            margin-bottom: 30px;
            animation: fadeInDown 1s;
        }

        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }

        .header p {
            font-size: 1.2em;
            opacity: 0.9;
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
        }

        .stats-row {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }

        .stat-card {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            padding: 20px;
            text-align: center;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
            backdrop-filter: blur(4px);
            animation: fadeIn 1s;
            transition: transform 0.3s;
        }

        .stat-card:hover {
            transform: translateY(-5px);
        }

        .stat-number {
            font-size: 2.5em;
            font-weight: bold;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .stat-label {
            color: #666;
            margin-top: 5px;
            font-size: 0.9em;
        }

        .nav-tabs {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            padding: 10px;
            margin-bottom: 20px;
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
        }

        .nav-tab {
            padding: 12px 24px;
            border-radius: 10px;
            background: white;
            border: 2px solid #e0e0e0;
            cursor: pointer;
            transition: all 0.3s;
            font-weight: 500;
        }

        .nav-tab:hover {
            border-color: #667eea;
            background: #f8f9ff;
        }

        .nav-tab.active {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-color: transparent;
        }

        .content-area {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            padding: 30px;
            min-height: 500px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
            animation: fadeInUp 1s;
        }

        .visualization-frame {
            width: 100%;
            height: 800px;
            border: none;
            border-radius: 10px;
        }

        .description {
            margin-bottom: 20px;
            padding: 15px;
            background: #f8f9ff;
            border-radius: 10px;
            border-left: 4px solid #667eea;
        }

        .description h3 {
            color: #333;
            margin-bottom: 10px;
        }

        .description p {
            color: #666;
            line-height: 1.6;
        }

        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }

        @keyframes fadeInDown {
            from {
                opacity: 0;
                transform: translateY(-20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .footer {
            text-align: center;
            color: white;
            margin-top: 40px;
            padding: 20px;
            opacity: 0.8;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>🌟 智慧幼教AI评估系统</h1>
        <p>基于WS/T 580-2017标准的知识图谱可视化仪表板</p>
    </div>

    <div class="container">
        <!-- 统计卡片 -->
        <div class="stats-row">
            <div class="stat-card">
                <div class="stat-number">261</div>
                <div class="stat-label">评估项目</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">5</div>
                <div class="stat-label">发展领域</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">84</div>
                <div class="stat-label">月龄跨度</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">298</div>
                <div class="stat-label">知识实体</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">819</div>
                <div class="stat-label">关系连接</div>
            </div>
        </div>

        <!-- 导航标签 -->
        <div class="nav-tabs">
            <div class="nav-tab active" onclick="showVisualization('sunburst')">旭日图</div>
            <div class="nav-tab" onclick="showVisualization('3d')">3D网络</div>
            <div class="nav-tab" onclick="showVisualization('circle')">圆形包装</div>
            <div class="nav-tab" onclick="showVisualization('heatmap')">时间热力图</div>
            <div class="nav-tab" onclick="showVisualization('radar')">雷达对比</div>
        </div>

        <!-- 内容区域 -->
        <div class="content-area">
            <div id="sunburst" class="viz-content">
                <div class="description">
                    <h3>📊 旭日图 - 层次结构展示</h3>
                    <p>以同心圆的方式展示知识图谱的层次结构，从中心向外依次为：系统核心 → 五大发展领域 → 年龄段分组 → 具体评估项目。点击任意扇形可以放大查看细节。</p>
                </div>
                <iframe src="kg_visual_sunburst.html" class="visualization-frame"></iframe>
            </div>

            <div id="3d" class="viz-content" style="display: none;">
                <div class="description">
                    <h3>🌐 3D网络图 - 空间关系展示</h3>
                    <p>在三维空间中展示知识实体之间的关系网络，支持旋转、缩放和拖动操作，帮助您从不同角度观察知识结构。</p>
                </div>
                <iframe src="kg_visual_3d_network.html" class="visualization-frame"></iframe>
            </div>

            <div id="circle" class="viz-content" style="display: none;">
                <div class="description">
                    <h3>🔵 圆形包装图 - 分布密度展示</h3>
                    <p>使用大小不同的圆形表示各领域、各年龄段的评估项目数量，圆形越大表示该类别的项目越多。</p>
                </div>
                <iframe src="kg_visual_circle_packing.html" class="visualization-frame"></iframe>
            </div>

            <div id="heatmap" class="viz-content" style="display: none;">
                <div class="description">
                    <h3>🔥 时间线热力图 - 发展进程展示</h3>
                    <p>展示0-7岁儿童在五大发展领域的评估项目分布密度，颜色越深表示该月龄段的评估项目越密集。</p>
                </div>
                <iframe src="kg_visual_heatmap.html" class="visualization-frame"></iframe>
            </div>

            <div id="radar" class="viz-content" style="display: none;">
                <div class="description">
                    <h3>📡 雷达对比图 - 多维度对比</h3>
                    <p>对比不同年龄段在五大发展领域的能力分布特征，帮助理解儿童发展的阶段性特点。</p>
                </div>
                <iframe src="kg_visual_radar.html" class="visualization-frame"></iframe>
            </div>
        </div>
    </div>

    <div class="footer">
        <p>© 2024 智慧幼教AI评估系统 | 基于国家卫生健康委员会WS/T 580-2017标准</p>
    </div>

    <script>
        function showVisualization(type) {
            // 隐藏所有内容
            document.querySelectorAll('.viz-content').forEach(el => {
                el.style.display = 'none';
            });

            // 移除所有active类
            document.querySelectorAll('.nav-tab').forEach(el => {
                el.classList.remove('active');
            });

            // 显示选中的内容
            document.getElementById(type).style.display = 'block';

            // 添加active类到选中的标签
            event.target.classList.add('active');
        }
    </script>
</body>
</html>
    """

    with open('/workspace/kg_visual_dashboard.html', 'w', encoding='utf-8') as f:
        f.write(dashboard_html)

    print("\n" + "=" * 60)
    print("✨ 美观可视化生成完成！")
    print("\n📁 生成的文件:")
    print("  1. kg_visual_dashboard.html    - 📊 综合仪表板（推荐打开这个）")
    print("  2. kg_visual_sunburst.html      - ☀️ 旭日图")
    print("  3. kg_visual_3d_network.html    - 🌐 3D网络图")
    print("  4. kg_visual_circle_packing.html - 🔵 圆形包装图")
    print("  5. kg_visual_heatmap.html       - 🔥 时间线热力图")
    print("  6. kg_visual_radar.html         - 📡 雷达对比图")
    print("\n💡 提示: 在浏览器中打开 kg_visual_dashboard.html 查看完整的交互式仪表板")
    print("=" * 60)

if __name__ == "__main__":
    create_combined_dashboard()