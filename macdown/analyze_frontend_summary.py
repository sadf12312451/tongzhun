#!/usr/bin/env python3
import re
from collections import defaultdict
import json

def extract_apis_and_tables(file_path):
    """从前端总结文档中提取所有API和数据表信息"""

    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 分割成各个组件部分
    components = re.split(r'^## (?!备注)', content, flags=re.MULTILINE)

    all_apis = {}
    all_tables = {}

    for component in components[1:]:  # 跳过第一个空部分
        lines = component.strip().split('\n')
        if not lines:
            continue

        component_name = lines[0].strip()

        # 提取API信息
        api_pattern = r'- \*\*API\*\*: ([A-Z]+ /[\w/\-{}]+)'
        apis = re.findall(api_pattern, component)

        for api in apis:
            if api not in all_apis:
                all_apis[api] = []
            all_apis[api].append(component_name)

        # 提取数据表信息
        table_pattern = r'^#### \d+\. (\w+) 表'
        tables = re.findall(table_pattern, component, re.MULTILINE)

        for table in tables:
            if table not in all_tables:
                all_tables[table] = []
            all_tables[table].append(component_name)

    return all_apis, all_tables

def main():
    apis, tables = extract_apis_and_tables('/workspace/前端总结.md')

    # 统计API
    print("="*60)
    print("API端点统计")
    print("="*60)

    # 按方法分类API
    api_by_method = defaultdict(list)
    for api in sorted(apis.keys()):
        method = api.split()[0]
        endpoint = api.split()[1]
        api_by_method[method].append({
            'endpoint': endpoint,
            'components': apis[api]
        })

    for method in ['GET', 'POST', 'PUT', 'DELETE']:
        if method in api_by_method:
            print(f"\n{method} 方法 ({len(api_by_method[method])}个):")
            for api_info in sorted(api_by_method[method], key=lambda x: x['endpoint']):
                print(f"  - {api_info['endpoint']}")
                if len(api_info['components']) > 1:
                    print(f"    使用组件: {', '.join(api_info['components'])}")

    # 统计数据表
    print("\n" + "="*60)
    print("数据表统计")
    print("="*60)

    # 按字母顺序输出表
    unique_tables = sorted(set(tables.keys()))
    print(f"\n共 {len(unique_tables)} 张表:")

    # 分类输出
    categories = {
        '用户相关': ['users', 'user_settings', 'user_roles', 'user_tokens', 'user_sessions',
                    'user_statistics', 'user_class_relations', 'user_dashboard_settings'],
        '幼儿相关': ['children', 'child_development_scores', 'child_development_trends',
                    'child_health_records', 'child_emergency_contacts', 'child_attendance',
                    'parent_child_relations'],
        '班级相关': ['classes', 'class_statistics'],
        '评估相关': ['assessments', 'assessment_domains', 'assessment_items', 'assessment_standards'],
        '报告相关': ['reports', 'report_domains', 'report_items', 'report_templates',
                    'report_shares', 'report_generation_tasks', 'report_statistics'],
        '记录相关': ['observation_records', 'record_media', 'record_interactions',
                    'record_comments', 'record_shares', 'record_categories',
                    'record_tags', 'record_tag_relations', 'record_templates'],
        'AI相关': ['ai_analysis_results', 'ai_conversations', 'ai_insights', 'ai_knowledge_insights',
                  'ai_chat_sessions', 'ai_chat_messages', 'ai_chat_resources', 'ai_chat_feedback',
                  'ai_quick_questions', 'ai_chat_attachments', 'ai_knowledge_base', 'ai_usage_statistics'],
        '知识图谱': ['knowledge_entities', 'knowledge_relations', 'knowledge_indicators',
                    'knowledge_graph_stats', 'knowledge_search_logs', 'policies'],
        '任务相关': ['tasks', 'attention_alerts', 'quick_actions_log', 'growth_milestones'],
        '文件相关': ['uploaded_files', 'import_logs'],
        '系统相关': ['notifications', 'activity_logs', 'login_logs', 'feedback',
                    'system_configs', 'teaching_resources'],
        '分析相关': ['domain_analysis', 'analysis_cache', 'trend_predictions',
                    'comparative_analysis', 'dashboard_cache', 'dashboard_insights']
    }

    for category, table_list in categories.items():
        category_tables = [t for t in table_list if t in unique_tables]
        if category_tables:
            print(f"\n{category} ({len(category_tables)}张):")
            for table in category_tables:
                print(f"  - {table}")
                if len(tables[table]) > 1:
                    print(f"    使用组件: {', '.join(tables[table])}")

    # 找出未分类的表
    all_categorized = set()
    for table_list in categories.values():
        all_categorized.update(table_list)

    uncategorized = set(unique_tables) - all_categorized
    if uncategorized:
        print(f"\n未分类表 ({len(uncategorized)}张):")
        for table in sorted(uncategorized):
            print(f"  - {table}")

    # 输出统计摘要
    print("\n" + "="*60)
    print("总体统计")
    print("="*60)
    print(f"- API端点总数: {len(apis)}")
    print(f"- 数据表总数: {len(unique_tables)}")
    print(f"- 涉及组件数: {len(set(c for components in apis.values() for c in components))}")

    # 找出重复定义的API
    duplicate_apis = {api: components for api, components in apis.items() if len(components) > 1}
    if duplicate_apis:
        print(f"\n多个组件使用的API ({len(duplicate_apis)}个):")
        for api, components in sorted(duplicate_apis.items()):
            print(f"  - {api}: {', '.join(components)}")

    # 找出重复定义的表
    duplicate_tables = {table: components for table, components in tables.items() if len(components) > 1}
    if duplicate_tables:
        print(f"\n多个组件使用的表 ({len(duplicate_tables)}张):")
        for table, components in sorted(duplicate_tables.items()):
            print(f"  - {table}: {', '.join(components)}")

if __name__ == "__main__":
    main()