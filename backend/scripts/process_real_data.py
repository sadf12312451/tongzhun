"""
真实数据处理脚本
处理卓米贝贝幼儿园218名幼儿体检数据
"""

import pandas as pd
import json
import re
from pathlib import Path

def parse_age_to_months(age_str):
    """
    将年龄字符串转换为月龄
    例如：'2.4岁' -> 29个月, '4岁' -> 48个月, '3.10岁' -> 46个月
    """
    if pd.isna(age_str):
        return None

    age_str = str(age_str).strip()

    # 移除"岁"字
    age_str = age_str.replace('岁', '')

    try:
        # 尝试直接转换为浮点数
        age_float = float(age_str)

        # 检查是否有小数部分
        if '.' in str(age_str):
            # 分离整数和小数部分
            parts = str(age_str).split('.')
            years = int(parts[0])
            months = int(parts[1]) if parts[1] else 0

            # 计算总月龄
            total_months = years * 12 + months
        else:
            # 只有整数年龄
            total_months = int(age_float * 12)

        return total_months
    except:
        # 如果转换失败，返回None
        print(f"⚠️  无法解析年龄: {age_str}")
        return None

def standardize_gender(gender_str):
    """
    标准化性别
    """
    if pd.isna(gender_str):
        return None

    gender_str = str(gender_str).strip()
    if gender_str in ['男', '男孩', 'M', 'male']:
        return 'male'
    elif gender_str in ['女', '女孩', 'F', 'female']:
        return 'female'
    else:
        return None

def clean_numeric_value(value):
    """
    清理数值，转换为float
    """
    if pd.isna(value):
        return None

    try:
        return float(value)
    except:
        return None

def process_excel_data(excel_path):
    """
    处理Excel文件，提取所有工作表的学生数据
    """
    print(f"📖 正在读取Excel文件: {excel_path}")

    # 读取Excel文件
    excel_file = pd.ExcelFile(excel_path)

    all_students = []
    student_id = 1

    # 处理每个工作表（班级）
    for sheet_name in excel_file.sheet_names:
        print(f"\n📋 处理工作表: {sheet_name}")

        # 读取工作表，跳过前2行标题
        df = pd.read_excel(excel_file, sheet_name=sheet_name, skiprows=2)

        # 设置列名
        if len(df.columns) >= 17:
            df.columns = [
                '编号', '姓名', '性别', '年龄', '体重', '身高',
                '视力左', '视力右', '营养状况', '体格发育', '结论',
                'Hb', '贫血', '肝功', '甲肝抗体', '抗HBS', '备注'
            ] + [f'Unnamed_{i}' for i in range(len(df.columns) - 17)]

        # 删除姓名为空的行（无效数据）
        df = df.dropna(subset=['姓名'])

        # 过滤掉备注行：
        # 1. 姓名包含"备注"
        # 2. 姓名以数字开头（如"2.轻度贫血..."）
        # 3. 年龄为空（真正的学生一定有年龄）
        df['姓名'] = df['姓名'].astype(str).str.strip()
        df = df[~df['姓名'].str.contains('备注|^[0-9]\.', regex=True, na=False)]
        df = df.dropna(subset=['年龄'])

        # 处理每一行
        for idx, row in df.iterrows():
            # 解析年龄
            age_month = parse_age_to_months(row['年龄'])

            # 标准化性别
            gender = standardize_gender(row['性别'])

            # 构建学生数据
            student = {
                'id': student_id,
                'name': str(row['姓名']).strip(),
                'gender': gender,
                'age_original': str(row['年龄']) if not pd.isna(row['年龄']) else None,
                'age_month': age_month,
                'weight': clean_numeric_value(row['体重']),
                'height': clean_numeric_value(row['身高']),
                'vision_left': str(row['视力左']).strip() if not pd.isna(row['视力左']) and str(row['视力左']).strip() != '/' else None,
                'vision_right': str(row['视力右']).strip() if not pd.isna(row['视力右']) and str(row['视力右']).strip() != '/' else None,
                'nutrition_status': str(row['营养状况']).strip() if not pd.isna(row['营养状况']) else None,
                'physical_development': str(row['体格发育']).strip() if not pd.isna(row['体格发育']) else None,
                'conclusion': str(row['结论']).strip() if not pd.isna(row['结论']) else None,
                'hemoglobin': clean_numeric_value(row['Hb']),
                'anemia': str(row['贫血']).strip() if not pd.isna(row['贫血']) else None,
                'liver_function': str(row['肝功']).strip() if not pd.isna(row['肝功']) else None,
                'hep_a_antibody': str(row['甲肝抗体']).strip() if not pd.isna(row['甲肝抗体']) else None,
                'hbs_antibody': str(row['抗HBS']).strip() if not pd.isna(row['抗HBS']) else None,
                'remarks': str(row['备注']).strip() if not pd.isna(row['备注']) else None,
                'class': sheet_name,
                'source': '卓米贝贝幼儿园',
                'exam_date': '2025年秋季'
            }

            all_students.append(student)
            student_id += 1

        print(f"   ✅ {sheet_name}: 提取 {len(df)} 名学生")

    return all_students

def generate_statistics(students):
    """
    生成统计信息
    """
    stats = {
        'total_students': len(students),
        'classes': {},
        'gender_distribution': {'male': 0, 'female': 0, 'unknown': 0},
        'age_distribution': {
            'min_months': None,
            'max_months': None,
            'avg_months': None
        },
        'nutrition_status': {},
        'physical_development': {}
    }

    # 统计各班级人数
    for student in students:
        class_name = student['class']
        stats['classes'][class_name] = stats['classes'].get(class_name, 0) + 1

    # 统计性别分布
    for student in students:
        gender = student['gender']
        if gender == 'male':
            stats['gender_distribution']['male'] += 1
        elif gender == 'female':
            stats['gender_distribution']['female'] += 1
        else:
            stats['gender_distribution']['unknown'] += 1

    # 统计年龄分布
    ages = [s['age_month'] for s in students if s['age_month'] is not None]
    if ages:
        stats['age_distribution']['min_months'] = min(ages)
        stats['age_distribution']['max_months'] = max(ages)
        stats['age_distribution']['avg_months'] = round(sum(ages) / len(ages), 1)

    # 统计营养状况
    for student in students:
        nutrition = student.get('nutrition_status')
        if nutrition:
            stats['nutrition_status'][nutrition] = stats['nutrition_status'].get(nutrition, 0) + 1

    # 统计体格发育
    for student in students:
        development = student.get('physical_development')
        if development:
            stats['physical_development'][development] = stats['physical_development'].get(development, 0) + 1

    return stats

def main():
    """
    主函数
    """
    print("=" * 80)
    print("🏥 卓米贝贝幼儿园真实数据处理")
    print("=" * 80)

    # 文件路径
    excel_path = '/workspace/doc/2025年秋季卓米贝贝 (1).xlsx'
    output_dir = Path('/workspace/backend/data/real_data')
    output_file = output_dir / 'processed_data.json'

    # 确保输出目录存在
    output_dir.mkdir(parents=True, exist_ok=True)

    # 处理Excel数据
    students = process_excel_data(excel_path)

    # 生成统计信息
    stats = generate_statistics(students)

    print("\n" + "=" * 80)
    print("📊 数据统计")
    print("=" * 80)
    print(f"总学生数: {stats['total_students']}")
    print(f"\n班级分布:")
    for class_name, count in stats['classes'].items():
        print(f"  - {class_name}: {count}名")
    print(f"\n性别分布:")
    print(f"  - 男: {stats['gender_distribution']['male']}名")
    print(f"  - 女: {stats['gender_distribution']['female']}名")
    if stats['gender_distribution']['unknown'] > 0:
        print(f"  - 未知: {stats['gender_distribution']['unknown']}名")
    print(f"\n年龄分布:")
    print(f"  - 最小月龄: {stats['age_distribution']['min_months']}个月")
    print(f"  - 最大月龄: {stats['age_distribution']['max_months']}个月")
    print(f"  - 平均月龄: {stats['age_distribution']['avg_months']}个月")
    print(f"\n营养状况:")
    for status, count in stats['nutrition_status'].items():
        print(f"  - {status}: {count}名")
    print(f"\n体格发育:")
    for status, count in stats['physical_development'].items():
        print(f"  - {status}: {count}名")

    # 构建最终JSON数据
    output_data = {
        'meta': {
            'source': '卓米贝贝幼儿园',
            'exam_date': '2025年秋季',
            'total_students': stats['total_students'],
            'classes': list(stats['classes'].keys()),
            'num_classes': len(stats['classes']),
            'data_fields': [
                'id', 'name', 'gender', 'age_month', 'weight', 'height',
                'vision_left', 'vision_right', 'nutrition_status',
                'physical_development', 'conclusion', 'hemoglobin', 'anemia',
                'liver_function', 'hep_a_antibody', 'hbs_antibody',
                'remarks', 'class'
            ],
            'processed_date': '2025-11-07',
            'statistics': stats
        },
        'students': students
    }

    # 保存JSON文件
    print(f"\n💾 保存数据到: {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)

    print(f"\n✅ 数据处理完成！")
    print(f"   - 输出文件: {output_file}")
    print(f"   - 文件大小: {output_file.stat().st_size / 1024:.1f} KB")
    print("=" * 80)

    return output_data

if __name__ == '__main__':
    main()
