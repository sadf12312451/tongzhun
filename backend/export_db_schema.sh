#!/bin/bash

# MySQL 数据库结构导出脚本

DB_USER="root"
DB_PASS="password123"
DB_NAME="kindergarten_ai"
OUTPUT_FILE="/workspace/backend/DATABASE_SCHEMA.md"

echo "📊 开始导出数据库结构..."
echo "数据库: $DB_NAME"

# 创建 Markdown 文件头部
cat > "$OUTPUT_FILE" << EOF
# 智慧幼教 AI 评估系统 - 数据库结构文档

**生成时间**: $(date "+%Y-%m-%d %H:%M:%S")
**数据库**: $DB_NAME
**主机**: localhost

---

## 目录

EOF

# 获取所有表名
echo "📋 获取表列表..."
TABLES=$(mysql -u$DB_USER -p$DB_PASS $DB_NAME -N -e "SHOW TABLES;")

# 计数
TABLE_COUNT=$(echo "$TABLES" | wc -l)
echo "**表数量**: $TABLE_COUNT" >> "$OUTPUT_FILE"
echo "" >> "$OUTPUT_FILE"

# 添加目录
i=1
for TABLE in $TABLES; do
    echo "$i. [$TABLE](#$TABLE)" >> "$OUTPUT_FILE"
    i=$((i+1))
done

echo "" >> "$OUTPUT_FILE"
echo "---" >> "$OUTPUT_FILE"
echo "" >> "$OUTPUT_FILE"

# 遍历每个表
for TABLE in $TABLES; do
    echo "📋 处理表: $TABLE"

    echo "## $TABLE" >> "$OUTPUT_FILE"
    echo "" >> "$OUTPUT_FILE"

    # 表注释
    TABLE_COMMENT=$(mysql -u$DB_USER -p$DB_PASS $DB_NAME -N -e "SELECT TABLE_COMMENT FROM information_schema.TABLES WHERE TABLE_SCHEMA='$DB_NAME' AND TABLE_NAME='$TABLE';")
    if [ -n "$TABLE_COMMENT" ]; then
        echo "**说明**: $TABLE_COMMENT" >> "$OUTPUT_FILE"
        echo "" >> "$OUTPUT_FILE"
    fi

    # 列信息
    echo "### 列信息" >> "$OUTPUT_FILE"
    echo "" >> "$OUTPUT_FILE"
    echo "| 列名 | 类型 | 可空 | 默认值 | 键 | 额外 | 说明 |" >> "$OUTPUT_FILE"
    echo "|------|------|------|--------|-----|------|------|" >> "$OUTPUT_FILE"

    mysql -u$DB_USER -p$DB_PASS $DB_NAME -N -e "
        SELECT
            CONCAT(
                CASE WHEN COLUMN_KEY = 'PRI' THEN '🔑 ' ELSE '' END,
                COLUMN_NAME
            ),
            COLUMN_TYPE,
            CASE WHEN IS_NULLABLE = 'YES' THEN '✅' ELSE '❌' END,
            IFNULL(COLUMN_DEFAULT, ''),
            COLUMN_KEY,
            EXTRA,
            COLUMN_COMMENT
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = '$DB_NAME' AND TABLE_NAME = '$TABLE'
        ORDER BY ORDINAL_POSITION;
    " | sed 's/\t/ | /g' | sed 's/^/| /' | sed 's/$/ |/' >> "$OUTPUT_FILE"

    echo "" >> "$OUTPUT_FILE"

    # 外键信息
    FK_COUNT=$(mysql -u$DB_USER -p$DB_PASS $DB_NAME -N -e "
        SELECT COUNT(*)
        FROM information_schema.KEY_COLUMN_USAGE
        WHERE TABLE_SCHEMA = '$DB_NAME'
        AND TABLE_NAME = '$TABLE'
        AND REFERENCED_TABLE_NAME IS NOT NULL;
    ")

    if [ "$FK_COUNT" -gt "0" ]; then
        echo "### 外键约束" >> "$OUTPUT_FILE"
        echo "" >> "$OUTPUT_FILE"
        echo "| 列名 | 引用表 | 引用列 |" >> "$OUTPUT_FILE"
        echo "|------|--------|--------|" >> "$OUTPUT_FILE"

        mysql -u$DB_USER -p$DB_PASS $DB_NAME -N -e "
            SELECT
                COLUMN_NAME,
                REFERENCED_TABLE_NAME,
                REFERENCED_COLUMN_NAME
            FROM information_schema.KEY_COLUMN_USAGE
            WHERE TABLE_SCHEMA = '$DB_NAME'
            AND TABLE_NAME = '$TABLE'
            AND REFERENCED_TABLE_NAME IS NOT NULL;
        " | sed 's/\t/ | /g' | sed 's/^/| /' | sed 's/$/ |/' >> "$OUTPUT_FILE"

        echo "" >> "$OUTPUT_FILE"
    fi

    # 索引信息
    echo "### 索引" >> "$OUTPUT_FILE"
    echo "" >> "$OUTPUT_FILE"
    echo "| 索引名 | 列 | 唯一 | 类型 |" >> "$OUTPUT_FILE"
    echo "|--------|-----|------|------|" >> "$OUTPUT_FILE"

    mysql -u$DB_USER -p$DB_PASS $DB_NAME -N -e "
        SELECT
            INDEX_NAME,
            GROUP_CONCAT(COLUMN_NAME ORDER BY SEQ_IN_INDEX),
            CASE WHEN NON_UNIQUE = 0 THEN '✓' ELSE '' END,
            INDEX_TYPE
        FROM information_schema.STATISTICS
        WHERE TABLE_SCHEMA = '$DB_NAME' AND TABLE_NAME = '$TABLE'
        GROUP BY INDEX_NAME, NON_UNIQUE, INDEX_TYPE;
    " | sed 's/\t/ | /g' | sed 's/^/| /' | sed 's/$/ |/' >> "$OUTPUT_FILE"

    echo "" >> "$OUTPUT_FILE"

    # 建表语句
    echo "### 建表语句" >> "$OUTPUT_FILE"
    echo "" >> "$OUTPUT_FILE"
    echo "\`\`\`sql" >> "$OUTPUT_FILE"
    mysql -u$DB_USER -p$DB_PASS $DB_NAME -N -e "SHOW CREATE TABLE $TABLE;" | cut -f2 >> "$OUTPUT_FILE"
    echo "\`\`\`" >> "$OUTPUT_FILE"
    echo "" >> "$OUTPUT_FILE"
    echo "---" >> "$OUTPUT_FILE"
    echo "" >> "$OUTPUT_FILE"
done

echo ""
echo "✅ 数据库结构已导出到: $OUTPUT_FILE"
echo "📄 文件大小: $(wc -c < "$OUTPUT_FILE") 字节"
echo "🎉 导出成功！"
