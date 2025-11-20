#!/usr/bin/env python3
"""
交互式RAG系统测试工具
可以实时输入查询，查看RAG的处理过程和返回结果
"""

import sys
import os
import time
import json
from datetime import datetime
from typing import List, Dict, Any

# 添加项目路径
sys.path.append('/workspace/backend')

# ANSI颜色代码
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
WHITE = "\033[97m"
RESET = "\033[0m"
BOLD = "\033[1m"
UNDERLINE = "\033[4m"


def print_colored(message, color=RESET, bold=False):
    """打印带颜色的消息"""
    prefix = BOLD if bold else ""
    print(f"{prefix}{color}{message}{RESET}")


def print_header(title):
    """打印标题"""
    width = 80
    print(f"\n{BOLD}{'='*width}{RESET}")
    print(f"{BOLD}{CYAN}{title.center(width)}{RESET}")
    print(f"{BOLD}{'='*width}{RESET}\n")


def print_section(title, color=BLUE):
    """打印小节标题"""
    print(f"\n{BOLD}{color}▶ {title}{RESET}")
    print(f"{color}{'─'*60}{RESET}")


def format_json(obj):
    """格式化JSON对象"""
    return json.dumps(obj, ensure_ascii=False, indent=2)


def truncate_text(text, max_length=200):
    """截断文本"""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."


class RAGTester:
    """RAG系统测试器"""

    def __init__(self):
        """初始化测试器"""
        self.rag = None
        self.kg = None
        self.init_systems()

    def init_systems(self):
        """初始化RAG和知识图谱系统"""
        print_colored("正在初始化系统...", BLUE)

        # 初始化RAG - 使用新的向量数据库
        try:
            # 直接使用新创建的向量数据库
            from langchain_community.vectorstores import Chroma
            from langchain_community.embeddings import HuggingFaceEmbeddings

            # 创建嵌入模型
            embeddings = HuggingFaceEmbeddings(
                model_name='BAAI/bge-base-zh-v1.5',
                model_kwargs={'device': 'cpu'},
                encode_kwargs={'normalize_embeddings': True}
            )

            # 加载新的向量数据库（包含3-6岁指南）
            persist_dir = '/workspace/backend/data/chroma_db_bge'

            # 创建一个简单的RAG包装器
            class SimpleRAG:
                def __init__(self, vectordb):
                    self.vector_store = vectordb
                    self.embeddings = embeddings

                def search(self, query, k=5):
                    docs = self.vector_store.similarity_search(query, k=k)
                    results = []
                    for doc in docs:
                        results.append({
                            'content': doc.page_content,
                            'metadata': doc.metadata
                        })
                    return results

            # 加载向量数据库
            vectordb = Chroma(
                persist_directory=persist_dir,
                embedding_function=embeddings
            )

            self.rag = SimpleRAG(vectordb)
            print_colored("✓ RAG系统初始化成功", GREEN)
            print_colored(f"  使用数据库: {persist_dir}", WHITE)
            print_colored(f"  文档数量: {vectordb._collection.count()}", WHITE)

            # 获取RAG统计信息
            if hasattr(self.rag, 'vector_store') and hasattr(self.rag.vector_store, '_collection'):
                collection = self.rag.vector_store._collection
                doc_count = collection.count()
                print_colored(f"  - 文档数量: {doc_count}", WHITE)

            # 获取向量模型信息
            if hasattr(self.rag, 'embeddings'):
                model_name = self.rag.embeddings.model_name
                print_colored(f"  - 嵌入模型: {model_name}", WHITE)

        except Exception as e:
            print_colored(f"✗ RAG系统初始化失败: {e}", RED)
            self.rag = None

        # 初始化知识图谱
        try:
            from app.core.knowledge_graph import KnowledgeGraph
            self.kg = KnowledgeGraph()
            self.kg.load_from_files()

            stats = self.kg.get_statistics()
            print_colored("✓ 知识图谱加载成功", GREEN)
            print_colored(f"  - 评估项: {stats['assessment_items']}个", WHITE)
            print_colored(f"  - 发展领域: {stats['domains']}个", WHITE)
            print_colored(f"  - DQ等级: {stats['dq_levels']}个", WHITE)

        except Exception as e:
            print_colored(f"✗ 知识图谱加载失败: {e}", RED)
            self.kg = None

    def search_rag(self, query: str, k: int = 5) -> List[Dict]:
        """执行RAG搜索"""
        if not self.rag:
            return []

        print_section("RAG搜索过程", MAGENTA)

        # 记录开始时间
        start_time = time.time()

        try:
            # 显示查询
            print_colored(f"查询: {query}", WHITE)
            print_colored(f"返回数量: {k}", WHITE)

            # 执行搜索
            results = self.rag.search(query, k=k)

            # 计算耗时
            elapsed_time = (time.time() - start_time) * 1000
            print_colored(f"搜索耗时: {elapsed_time:.2f}ms", YELLOW)

            return results

        except Exception as e:
            print_colored(f"搜索错误: {e}", RED)
            return []

    def search_kg(self, query: str) -> Dict:
        """从知识图谱搜索"""
        if not self.kg:
            return {}

        print_section("知识图谱搜索", CYAN)

        try:
            # 尝试提取年龄信息
            age_months = None
            for age in range(24, 73):  # 2-6岁
                age_year = age // 12
                age_month = age % 12

                if f"{age_year}岁" in query:
                    if f"{age_month}个月" in query or f".{age_month}" in query:
                        age_months = age
                    elif f"{age_year}岁" in query and "个月" not in query:
                        age_months = age_year * 12  # 默认整岁
                    break

            if age_months:
                print_colored(f"识别年龄: {age_months}个月 ({age_months//12}岁{age_months%12}个月)", WHITE)

                # 获取该年龄的评估标准
                standards = self.kg.get_assessment_standards(age_months)
                if standards:
                    return {
                        "age_months": age_months,
                        "standards": standards[:3],  # 返回前3个相关标准
                        "count": len(standards)
                    }

            # 搜索发展领域
            domains = ["健康", "语言", "社会", "科学", "艺术"]
            found_domain = None
            for domain in domains:
                if domain in query:
                    found_domain = domain
                    break

            if found_domain:
                print_colored(f"识别领域: {found_domain}", WHITE)

                # 获取该领域的评估项
                items = []
                for item in self.kg.assessment_items:
                    if item.get("domain") == found_domain:
                        items.append(item)

                if items:
                    return {
                        "domain": found_domain,
                        "items": items[:3],
                        "count": len(items)
                    }

            return {}

        except Exception as e:
            print_colored(f"知识图谱搜索错误: {e}", RED)
            return {}

    def display_results(self, rag_results: List[Dict], kg_results: Dict):
        """显示搜索结果"""

        # 显示RAG结果
        if rag_results:
            print_section(f"RAG搜索结果 ({len(rag_results)}条)", GREEN)

            for i, result in enumerate(rag_results, 1):
                print_colored(f"\n[结果 {i}]", YELLOW)

                # 显示内容
                content = result.get("content", "")
                print_colored("内容:", WHITE)
                print(f"  {truncate_text(content, 300)}")

                # 显示元数据
                metadata = result.get("metadata", {})
                if metadata:
                    print_colored("元数据:", WHITE)
                    if "source" in metadata:
                        print(f"  - 来源: {metadata['source']}")
                    if "page" in metadata:
                        print(f"  - 页码: {metadata['page']}")
                    if "chunk_id" in metadata:
                        print(f"  - 块ID: {metadata['chunk_id']}")

                # 显示相关度（如果有）
                if "relevance" in result:
                    relevance = result["relevance"]
                    color = GREEN if relevance > 0.7 else YELLOW if relevance > 0.5 else RED
                    print_colored(f"相关度: {relevance:.3f}", color)
        else:
            print_colored("\n没有找到RAG搜索结果", YELLOW)

        # 显示知识图谱结果
        if kg_results:
            print_section("知识图谱结果", GREEN)

            if "standards" in kg_results:
                age = kg_results["age_months"]
                print_colored(f"年龄段: {age//12}岁{age%12}个月 (共{kg_results['count']}个标准)", WHITE)

                for i, standard in enumerate(kg_results["standards"], 1):
                    print_colored(f"\n[标准 {i}]", YELLOW)
                    print(f"  领域: {standard.get('domain', '未知')}")
                    print(f"  子领域: {standard.get('subdomain', '未知')}")
                    print(f"  目标: {standard.get('goal', '未知')}")
                    if "typical_behavior" in standard:
                        print(f"  典型表现: {truncate_text(standard['typical_behavior'], 150)}")

            elif "items" in kg_results:
                domain = kg_results["domain"]
                print_colored(f"发展领域: {domain} (共{kg_results['count']}个评估项)", WHITE)

                for i, item in enumerate(kg_results["items"], 1):
                    print_colored(f"\n[评估项 {i}]", YELLOW)
                    print(f"  名称: {item.get('name', '未知')}")
                    print(f"  年龄: {item.get('age_range', '未知')}")
                    if "description" in item:
                        print(f"  描述: {truncate_text(item['description'], 150)}")
        else:
            print_colored("\n没有找到知识图谱结果", YELLOW)

    def analyze_query(self, query: str):
        """分析查询意图"""
        print_section("查询分析", BLUE)

        # 关键词提取
        keywords = []

        # 年龄关键词
        age_keywords = ["岁", "月龄", "个月", "年龄"]
        for kw in age_keywords:
            if kw in query:
                keywords.append(f"年龄相关({kw})")

        # 领域关键词
        domain_keywords = {
            "语言": ["语言", "说话", "表达", "词汇", "交流"],
            "健康": ["健康", "身体", "运动", "体育", "生长"],
            "社会": ["社会", "社交", "情绪", "人际", "适应"],
            "科学": ["科学", "认知", "思维", "数学", "逻辑"],
            "艺术": ["艺术", "音乐", "美术", "创造", "表现"]
        }

        for domain, kws in domain_keywords.items():
            for kw in kws:
                if kw in query:
                    keywords.append(f"{domain}领域({kw})")

        # 行为关键词
        behavior_keywords = ["发展", "标准", "评估", "能力", "表现", "特点"]
        for kw in behavior_keywords:
            if kw in query:
                keywords.append(f"行为({kw})")

        if keywords:
            print_colored(f"识别关键词: {', '.join(keywords)}", WHITE)
        else:
            print_colored("未识别特定关键词", YELLOW)

        # 查询类型判断
        query_type = "一般查询"
        if "标准" in query or "指标" in query:
            query_type = "标准查询"
        elif "如何" in query or "怎么" in query:
            query_type = "方法查询"
        elif "什么" in query or "是否" in query:
            query_type = "知识查询"

        print_colored(f"查询类型: {query_type}", WHITE)

    def run_interactive(self):
        """运行交互式测试"""
        print_header("RAG系统交互式测试工具")

        print_colored("使用说明:", WHITE)
        print("  - 输入查询内容进行搜索")
        print("  - 输入 'k=数字' 设置返回结果数量 (默认5)")
        print("  - 输入 'clear' 清屏")
        print("  - 输入 'stats' 查看系统统计")
        print("  - 输入 'help' 显示帮助")
        print("  - 输入 'exit' 或 'quit' 退出")

        k = 5  # 默认返回数量

        while True:
            try:
                # 获取用户输入
                print(f"\n{BOLD}{GREEN}请输入查询 (k={k}):{RESET} ", end="")
                query = input().strip()

                # 处理特殊命令
                if query.lower() in ['exit', 'quit', 'q']:
                    print_colored("\n再见！", CYAN)
                    break

                elif query.lower() == 'clear':
                    os.system('clear' if os.name == 'posix' else 'cls')
                    print_header("RAG系统交互式测试工具")
                    continue

                elif query.lower() == 'help':
                    print_colored("\n示例查询:", WHITE)
                    print("  - 3-4岁幼儿语言发展标准")
                    print("  - 如何培养孩子的社交能力")
                    print("  - 5岁儿童健康发展指标")
                    print("  - 幼儿认知发展的关键期")
                    continue

                elif query.lower() == 'stats':
                    self.show_statistics()
                    continue

                elif query.startswith('k='):
                    try:
                        k = int(query[2:])
                        print_colored(f"返回数量设置为: {k}", GREEN)
                    except:
                        print_colored("无效的数量设置", RED)
                    continue

                elif not query:
                    continue

                # 记录开始时间
                total_start = time.time()

                print(f"\n{BOLD}{'='*80}{RESET}")
                print_colored(f"处理查询: {query}", CYAN, bold=True)
                print(f"{BOLD}{'='*80}{RESET}")

                # 分析查询
                self.analyze_query(query)

                # 执行RAG搜索
                rag_results = self.search_rag(query, k)

                # 执行知识图谱搜索
                kg_results = self.search_kg(query)

                # 显示结果
                self.display_results(rag_results, kg_results)

                # 显示总耗时
                total_time = (time.time() - total_start) * 1000
                print_colored(f"\n总耗时: {total_time:.2f}ms", YELLOW, bold=True)

            except KeyboardInterrupt:
                print_colored("\n\n中断！", YELLOW)
                break
            except Exception as e:
                print_colored(f"\n错误: {e}", RED)

    def show_statistics(self):
        """显示系统统计信息"""
        print_section("系统统计信息", CYAN)

        if self.rag:
            print_colored("RAG系统:", WHITE)
            try:
                if hasattr(self.rag, 'vector_store') and hasattr(self.rag.vector_store, '_collection'):
                    collection = self.rag.vector_store._collection
                    doc_count = collection.count()
                    print(f"  - 文档总数: {doc_count}")

                if hasattr(self.rag, 'embeddings'):
                    print(f"  - 嵌入模型: {self.rag.embeddings.model_name}")
                    print(f"  - 向量维度: 768")
            except Exception as e:
                print_colored(f"  获取统计失败: {e}", RED)

        if self.kg:
            print_colored("\n知识图谱:", WHITE)
            stats = self.kg.get_statistics()
            print(f"  - 评估项: {stats['assessment_items']}个")
            print(f"  - 发展领域: {stats['domains']}个")
            print(f"  - 年龄段: {stats['age_ranges']}个")
            print(f"  - DQ等级: {stats['dq_levels']}个")
            print(f"  - 评分规则: {stats['scoring_rules']}条")


def main():
    """主函数"""
    tester = RAGTester()

    # 检查是否有命令行参数
    if len(sys.argv) > 1:
        # 直接执行单次查询
        query = ' '.join(sys.argv[1:])
        print_header("RAG系统测试")

        # 分析查询
        tester.analyze_query(query)

        # 执行搜索
        rag_results = tester.search_rag(query, 5)
        kg_results = tester.search_kg(query)

        # 显示结果
        tester.display_results(rag_results, kg_results)
    else:
        # 交互式模式
        tester.run_interactive()


if __name__ == "__main__":
    main()