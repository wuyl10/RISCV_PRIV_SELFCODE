#!/usr/bin/env python3
"""
未覆盖场景分析报告
基于覆盖率数据识别测试盲点和改进方向
"""

import os
import re
from pathlib import Path
from collections import defaultdict

class UncoveredAnalyzer:
    def __init__(self, gcov_dir):
        self.gcov_dir = Path(gcov_dir)
        self.uncovered_scenarios = defaultdict(list)
        self.uncovered_functions = []
        self.uncovered_by_category = defaultdict(int)
        
    def analyze_uncovered_code(self):
        """分析未覆盖的代码场景"""
        print("=== 未覆盖场景深度分析 ===\n")
        
        gcov_files = list(self.gcov_dir.glob("*.gcov"))
        
        for gcov_file in gcov_files:
            self.analyze_single_file(gcov_file)
        
        self.generate_uncovered_report()
    
    def analyze_single_file(self, gcov_file):
        """分析单个gcov文件的未覆盖代码"""
        try:
            with open(gcov_file, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            filename = gcov_file.name.replace('.gcov', '')
            current_function = None
            
            for line in lines:
                line = line.strip()
                
                # 检测未执行的代码行
                if line.startswith('#####:'):
                    match = re.match(r'^\s*#####:\s*(\d+):\s*(.*)$', line)
                    if match:
                        line_num, source_code = match.groups()
                        source_code = source_code.strip()
                        
                        # 跳过空行和注释
                        if not source_code or source_code.startswith('//') or source_code.startswith('/*'):
                            continue
                        
                        # 分类未覆盖的代码
                        category = self.categorize_uncovered_code(source_code, filename)
                        self.uncovered_scenarios[category].append({
                            'file': filename,
                            'line': line_num,
                            'code': source_code,
                            'function': current_function
                        })
                        self.uncovered_by_category[category] += 1
                
                # 检测函数定义
                elif re.search(r':\s*\d+:\s*(static\s+)?\w+.*\(.*\)\s*{?', line):
                    match = re.search(r':\s*\d+:\s*(.+)', line)
                    if match:
                        current_function = match.group(1).strip()
                        
        except Exception as e:
            print(f"分析 {gcov_file} 时出错: {e}")
    
    def categorize_uncovered_code(self, code, filename):
        """对未覆盖的代码进行分类"""
        
        # 错误处理相关
        if any(keyword in code.lower() for keyword in ['error', 'fail', 'exception', 'abort', 'exit', 'assert']):
            return "错误处理和异常情况"
        
        # 帮助和使用说明
        if any(keyword in code.lower() for keyword in ['help', 'usage', 'fprintf(stderr']):
            return "帮助信息和用法说明"
        
        # 文件操作
        if any(keyword in code.lower() for keyword in ['file', 'fopen', 'read', 'write', 'ifstream']):
            return "文件操作和I/O"
        
        # 内存管理
        if any(keyword in code.lower() for keyword in ['malloc', 'free', 'new', 'delete', 'alloc', 'memory']):
            return "内存管理"
        
        # 调试功能
        if any(keyword in code.lower() for keyword in ['debug', 'trace', 'log', 'print']):
            return "调试和日志功能"
        
        # 配置和初始化
        if any(keyword in code.lower() for keyword in ['config', 'init', 'setup', 'parse']):
            return "配置解析和初始化"
        
        # C++标准库
        if filename.endswith('.h') or 'std::' in code or 'template' in code:
            return "C++标准库模板"
        
        # 平台特定
        if any(keyword in code.lower() for keyword in ['dlopen', 'plugin', 'extension']):
            return "插件和扩展系统"
        
        # 网络和通信
        if any(keyword in code.lower() for keyword in ['socket', 'network', 'remote', 'bitbang']):
            return "网络和远程调试"
        
        # 系统调用
        if any(keyword in code.lower() for keyword in ['syscall', 'kernel', 'system']):
            return "系统调用和内核接口"
        
        return "其他功能"
    
    def generate_uncovered_report(self):
        """生成未覆盖场景报告"""
        
        print("【未覆盖场景统计】")
        total_uncovered = sum(self.uncovered_by_category.values())
        print(f"总计未覆盖代码行: {total_uncovered}")
        print()
        
        # 按类别排序
        sorted_categories = sorted(self.uncovered_by_category.items(), 
                                 key=lambda x: x[1], reverse=True)
        
        for category, count in sorted_categories:
            percentage = (count / total_uncovered) * 100
            print(f"{category}: {count} 行 ({percentage:.1f}%)")
        print()
        
        print("【主要未覆盖场景详解】")
        
        # 详细分析前几个主要类别
        for category, count in sorted_categories[:5]:
            print(f"\n--- {category} ---")
            examples = self.uncovered_scenarios[category][:5]  # 显示前5个例子
            
            for i, example in enumerate(examples, 1):
                print(f"  {i}. {example['file']}:{example['line']}")
                print(f"     代码: {example['code']}")
                if example['function']:
                    print(f"     函数: {example['function']}")
        
        print("\n【测试盲点分析】")
        self.analyze_test_gaps()
        
        print("\n【改进建议】")
        self.generate_improvement_suggestions()
    
    def analyze_test_gaps(self):
        """分析测试盲点"""
        
        gap_analysis = {
            "错误处理覆盖率": "低 - 大量错误处理代码未被触发",
            "边界条件测试": "低 - 缺少异常输入和边界情况测试", 
            "配置多样性": "低 - 只测试了默认配置路径",
            "文件操作测试": "无 - 文件加载和I/O功能未测试",
            "调试功能验证": "无 - 调试接口和日志功能未验证",
            "插件系统测试": "无 - 扩展和插件加载未测试"
        }
        
        for gap, description in gap_analysis.items():
            print(f"• {gap}: {description}")
    
    def generate_improvement_suggestions(self):
        """生成改进建议"""
        
        suggestions = [
            "1. 【错误场景测试】",
            "   • 添加无效输入测试用例",
            "   • 测试文件不存在、权限错误等场景", 
            "   • 验证内存不足、资源耗尽情况",
            "",
            "2. 【配置多样性测试】",
            "   • 测试非默认内存配置",
            "   • 验证多核心配置",
            "   • 测试各种ISA扩展组合",
            "",
            "3. 【文件操作测试】", 
            "   • 添加kernel和initrd文件加载测试",
            "   • 验证大文件处理能力",
            "   • 测试文件格式错误处理",
            "",
            "4. 【调试功能测试】",
            "   • 启用调试模式运行测试",
            "   • 验证远程调试接口",
            "   • 测试日志和跟踪功能",
            "",
            "5. 【插件系统测试】",
            "   • 创建测试插件",
            "   • 验证动态加载功能", 
            "   • 测试插件错误处理",
            "",
            "6. 【AI测试生成策略】",
            "   • 基于未覆盖代码生成针对性测试",
            "   • 增加错误注入和边界测试",
            "   • 提高配置多样性覆盖"
        ]
        
        for suggestion in suggestions:
            print(suggestion)

def main():
    analyzer = UncoveredAnalyzer(".")
    analyzer.analyze_uncovered_code()

if __name__ == "__main__":
    main()
