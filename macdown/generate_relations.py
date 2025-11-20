import json

# 读取entities数据
with open('/workspace/backend/data/knowledge_graph/entities.json', 'r', encoding='utf-8') as f:
    entities_data = json.load(f)

# 读取assessment items数据
with open('/workspace/backend/data/knowledge_graph/assessment_items.json', 'r', encoding='utf-8') as f:
    items_data = json.load(f)

# 存储所有关系
relations = []

# 域ID映射
domain_id_map = {
    "gross_motor": "domain_gross_motor",
    "fine_motor": "domain_fine_motor",
    "adaptive": "domain_adaptive",
    "language": "domain_language",
    "social": "domain_social"
}

# 年龄阶段映射
age_phase_map = {}
for month in range(1, 13):
    age_phase_map[month] = "age_phase_1_12"
for month in [15, 18, 21, 24, 27, 30, 33, 36]:
    age_phase_map[month] = "age_phase_15_36"
for month in [42, 48, 54, 60, 66, 72, 78, 84]:
    age_phase_map[month] = "age_phase_42_84"

# 1. 为每个评估项目创建关系
for item in items_data['assessment_items']:
    item_id = f"item_{item['item_id']}"
    age_month = item['age_month']
    domain_id = item['domain_id']

    # belongs_to_domain: 评估项目属于某个发展领域
    relations.append({
        "id": f"rel_{item_id}_domain",
        "type": "belongs_to_domain",
        "source": item_id,
        "target": domain_id_map[domain_id],
        "properties": {
            "domain_name": item['domain'],
            "relation_desc": f"评估项目 {item['description']} 属于 {item['domain']} 领域"
        }
    })

    # suitable_for_age: 评估项目适用于某个月龄段
    relations.append({
        "id": f"rel_{item_id}_age",
        "type": "suitable_for_age",
        "source": item_id,
        "target": f"age_{age_month}",
        "properties": {
            "age_month": age_month,
            "relation_desc": f"评估项目 {item['description']} 适用于 {age_month}月龄儿童"
        }
    })

    # governed_by_policy: 评估项目受政策标准管理
    relations.append({
        "id": f"rel_{item_id}_policy",
        "type": "governed_by_policy",
        "source": item_id,
        "target": "policy_ws_t_580_2017",
        "properties": {
            "policy_reference": item.get('policy_reference', 'WS/T 580-2017 附录B 表B.1'),
            "relation_desc": f"评估项目 {item['description']} 依据 WS/T 580-2017 标准"
        }
    })

# 2. 为每个月龄段创建与年龄阶段的关系
for age_month, phase_id in age_phase_map.items():
    relations.append({
        "id": f"rel_age{age_month}_phase",
        "type": "belongs_to_phase",
        "source": f"age_{age_month}",
        "target": phase_id,
        "properties": {
            "age_month": age_month,
            "relation_desc": f"{age_month}月龄属于{phase_id.replace('age_phase_', '')}月龄阶段"
        }
    })

# 3. 为年龄阶段创建与政策标准的关系
for phase_id in ["age_phase_1_12", "age_phase_15_36", "age_phase_42_84"]:
    relations.append({
        "id": f"rel_{phase_id}_policy",
        "type": "defined_by_policy",
        "source": phase_id,
        "target": "policy_ws_t_580_2017",
        "properties": {
            "relation_desc": f"{phase_id} 由 WS/T 580-2017 标准定义"
        }
    })

# 4. 为发展领域创建与政策标准的关系
for domain_key in domain_id_map.keys():
    domain_entity_id = domain_id_map[domain_key]
    relations.append({
        "id": f"rel_{domain_entity_id}_policy",
        "type": "defined_by_policy",
        "source": domain_entity_id,
        "target": "policy_ws_t_580_2017",
        "properties": {
            "relation_desc": f"{domain_entity_id} 由 WS/T 580-2017 标准定义"
        }
    })

# 构建最终的关系数据结构
relations_data = {
    "meta": {
        "version": "1.0.0",
        "description": "WS/T 580-2017 政策标准知识图谱关系数据",
        "total_relations": len(relations),
        "relation_types": {
            "belongs_to_domain": "评估项目属于发展领域",
            "suitable_for_age": "评估项目适用于月龄段",
            "governed_by_policy": "实体受政策标准管理",
            "belongs_to_phase": "月龄段属于年龄阶段",
            "defined_by_policy": "实体由政策标准定义"
        },
        "relation_counts": {
            "belongs_to_domain": sum(1 for r in relations if r['type'] == 'belongs_to_domain'),
            "suitable_for_age": sum(1 for r in relations if r['type'] == 'suitable_for_age'),
            "governed_by_policy": sum(1 for r in relations if r['type'] == 'governed_by_policy'),
            "belongs_to_phase": sum(1 for r in relations if r['type'] == 'belongs_to_phase'),
            "defined_by_policy": sum(1 for r in relations if r['type'] == 'defined_by_policy')
        }
    },
    "relations": relations
}

# 保存关系数据
with open('/workspace/backend/data/knowledge_graph/relations.json', 'w', encoding='utf-8') as f:
    json.dump(relations_data, f, ensure_ascii=False, indent=2)

print(f"✓ 成功生成 {len(relations)} 条关系")
print(f"  - belongs_to_domain: {relations_data['meta']['relation_counts']['belongs_to_domain']}")
print(f"  - suitable_for_age: {relations_data['meta']['relation_counts']['suitable_for_age']}")
print(f"  - governed_by_policy: {relations_data['meta']['relation_counts']['governed_by_policy']}")
print(f"  - belongs_to_phase: {relations_data['meta']['relation_counts']['belongs_to_phase']}")
print(f"  - defined_by_policy: {relations_data['meta']['relation_counts']['defined_by_policy']}")
