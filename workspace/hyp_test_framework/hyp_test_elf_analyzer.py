#!/usr/bin/env python3
"""
Hyp Test ELF 覆盖率分析器
专门分析 hyp_test 框架生成的 ELF 文件中 AI 测试用例的覆盖情况
"""

import os
import subprocess
import json
import re
from collections import defaultdict
from datetime import datetime

class HypTestElfCoverageAnalyzer:
    def __init__(self, elf_path="build/spike/rvh_test.elf"):
        self.elf_path = elf_path
        self.ai_test_functions = []
        self.elf_symbols = {}
        self.coverage_data = {}
        self.ai_test_coverage = {}
        
    def analyze_elf_symbols(self):
        """分析ELF文件中的符号，特别是AI测试函数"""
        print("🔍 分析ELF文件中的AI测试符号...")
        
        try:
            # 使用readelf分析符号表
            result = subprocess.run([
                'readelf', '-s', self.elf_path
            ], capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"❌ readelf 执行失败: {result.stderr}")
                return False
            
            # 解析符号表输出
            symbols = result.stdout.split('\n')
            ai_functions = []
            
            for line in symbols:
                # 查找AI测试函数符号
                if 'ai_test' in line and 'FUNC' in line:
                    parts = line.split()
                    if len(parts) >= 8:
                        # 提取函数名
                        func_name = parts[-1]
                        # 提取地址和大小
                        addr = parts[1] if len(parts) > 1 else "0"
                        size = parts[2] if len(parts) > 2 else "0"
                        
                        ai_functions.append({
                            'name': func_name,
                            'address': addr,
                            'size': size,
                            'line': line.strip()
                        })
            
            self.ai_test_functions = ai_functions
            print(f"✅ 发现 {len(ai_functions)} 个AI测试函数")
            
            # 显示发现的AI测试函数
            for func in ai_functions:
                print(f"   📋 {func['name']} (地址: 0x{func['address']}, 大小: {func['size']})")
            
            return True
            
        except Exception as e:
            print(f"❌ 分析ELF符号失败: {e}")
            return False
    
    def analyze_elf_disassembly(self):
        """分析ELF文件的反汇编，查看AI测试函数的实现"""
        print("\n🔍 分析AI测试函数的反汇编代码...")
        
        try:
            # 使用objdump进行反汇编
            result = subprocess.run([
                'objdump', '-d', self.elf_path
            ], capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"❌ objdump 执行失败: {result.stderr}")
                return False
            
            disasm = result.stdout
            ai_function_code = {}
            
            # 为每个AI测试函数提取反汇编代码
            for func in self.ai_test_functions:
                func_name = func['name']
                
                # 查找函数的反汇编代码
                pattern = rf'<{re.escape(func_name)}>:'
                match = re.search(pattern, disasm)
                
                if match:
                    start_pos = match.start()
                    # 提取函数代码（到下一个函数或结束）
                    end_match = re.search(r'\n\w+\s+<\w+>:', disasm[start_pos + 50:])
                    if end_match:
                        end_pos = start_pos + 50 + end_match.start()
                    else:
                        end_pos = len(disasm)
                    
                    func_code = disasm[start_pos:end_pos]
                    
                    # 分析指令数量
                    instructions = re.findall(r'^\s*[0-9a-f]+:\s+[0-9a-f\s]+\s+\w+', func_code, re.MULTILINE)
                    
                    ai_function_code[func_name] = {
                        'code': func_code,
                        'instruction_count': len(instructions),
                        'code_size': len(func_code)
                    }
                    
                    print(f"   📋 {func_name}: {len(instructions)} 条指令")
            
            self.ai_function_code = ai_function_code
            return True
            
        except Exception as e:
            print(f"❌ 反汇编分析失败: {e}")
            return False
    
    def analyze_ai_test_source_mapping(self):
        """分析AI测试源代码与ELF的映射关系"""
        print("\n🔍 分析AI测试源代码映射...")
        
        ai_source_files = [
            'ai_generated_tests.c',
            'ai_privileged_instruction_tests.c', 
            'ai_privileged_combinations.c',
            'ai_advanced_privilege_tests.c',
            'ai_error_condition_tests.c'
        ]
        
        source_analysis = {}
        
        for source_file in ai_source_files:
            if os.path.exists(source_file):
                try:
                    with open(source_file, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    # 查找测试函数定义
                    test_functions = re.findall(r'void\s+(ai_test_\w+)\s*\([^)]*\)', content)
                    
                    # 计算代码行数
                    lines = content.split('\n')
                    code_lines = [line for line in lines if line.strip() and not line.strip().startswith('//')]
                    
                    source_analysis[source_file] = {
                        'test_functions': test_functions,
                        'total_lines': len(lines),
                        'code_lines': len(code_lines),
                        'file_size': len(content)
                    }
                    
                    print(f"   📄 {source_file}:")
                    print(f"      测试函数: {len(test_functions)}")
                    print(f"      代码行数: {len(code_lines)}/{len(lines)}")
                    
                except Exception as e:
                    print(f"   ⚠️  读取 {source_file} 失败: {e}")
        
        self.source_analysis = source_analysis
        return True
    
    def check_gcov_data_availability(self):
        """检查是否有可用的gcov覆盖率数据"""
        print("\n🔍 检查gcov覆盖率数据...")
        
        # 查找build目录中的gcov相关文件
        gcno_files = []
        gcda_files = []
        
        try:
            result = subprocess.run(['find', 'build', '-name', '*.gcno'], 
                                  capture_output=True, text=True)
            if result.stdout:
                gcno_files = [f.strip() for f in result.stdout.split('\n') if f.strip()]
            
            result = subprocess.run(['find', 'build', '-name', '*.gcda'], 
                                  capture_output=True, text=True)
            if result.stdout:
                gcda_files = [f.strip() for f in result.stdout.split('\n') if f.strip()]
            
            print(f"   📊 发现 {len(gcno_files)} 个 .gcno 文件")
            print(f"   📊 发现 {len(gcda_files)} 个 .gcda 文件")
            
            if gcno_files:
                print("   ✅ 有gcov编译数据，可以进行覆盖率分析")
                
                # 显示AI相关的gcov文件
                ai_gcno_files = [f for f in gcno_files if 'ai_' in f]
                if ai_gcno_files:
                    print(f"   🎯 AI测试相关gcov文件:")
                    for f in ai_gcno_files:
                        print(f"      {f}")
                
                return True
            else:
                print("   ⚠️  没有发现gcov数据，需要使用覆盖率编译选项重新编译")
                return False
                
        except Exception as e:
            print(f"   ❌ 检查gcov数据失败: {e}")
            return False
    
    def run_coverage_analysis_if_available(self):
        """如果有gcov数据，运行覆盖率分析"""
        if self.check_gcov_data_availability():
            print("\n🚀 运行AI测试覆盖率分析...")
            
            try:
                # 切换到tools目录运行覆盖率分析
                os.chdir('../')
                
                # 运行覆盖率分析，保存AI测试基线
                result = subprocess.run([
                    'python3', 'line_coverage_bug_detector.py', 
                    '--snapshot', 'ai_hyp_test_baseline'
                ], capture_output=True, text=True)
                
                if result.returncode == 0:
                    print("✅ AI测试覆盖率基线保存成功")
                    print(result.stdout)
                else:
                    print(f"⚠️  覆盖率分析有警告: {result.stderr}")
                
                # 切换回hyp_test_framework目录
                os.chdir('hyp_test_framework/')
                
            except Exception as e:
                print(f"❌ 覆盖率分析失败: {e}")
                os.chdir('hyp_test_framework/')
    
    def generate_hyp_test_analysis_report(self):
        """生成Hyp Test专门的分析报告"""
        print("\n📋 生成Hyp Test AI用例分析报告...")
        
        report = {
            'analysis_timestamp': datetime.now().isoformat(),
            'elf_file': self.elf_path,
            'elf_size_bytes': os.path.getsize(self.elf_path) if os.path.exists(self.elf_path) else 0,
            'ai_test_functions': {
                'count': len(self.ai_test_functions),
                'functions': self.ai_test_functions
            },
            'source_files_analysis': getattr(self, 'source_analysis', {}),
            'disassembly_analysis': {
                'functions_found': len(getattr(self, 'ai_function_code', {})),
                'total_instructions': sum(
                    data.get('instruction_count', 0) 
                    for data in getattr(self, 'ai_function_code', {}).values()
                )
            }
        }
        
        # 保存报告
        with open('hyp_test_ai_coverage_analysis.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        return report
    
    def print_summary_report(self, report):
        """打印摘要报告"""
        print("\n" + "="*60)
        print("📊 HYP TEST AI 用例覆盖率分析报告")
        print("="*60)
        
        print(f"\n🎯 ELF文件分析:")
        print(f"   文件路径: {report['elf_file']}")
        print(f"   文件大小: {report['elf_size_bytes']:,} 字节")
        
        print(f"\n🔍 AI测试函数:")
        print(f"   发现函数数量: {report['ai_test_functions']['count']}")
        
        if report['ai_test_functions']['functions']:
            print(f"   函数列表:")
            for func in report['ai_test_functions']['functions']:
                print(f"     • {func['name']}")
        
        print(f"\n📄 源代码分析:")
        total_test_functions = 0
        total_code_lines = 0
        
        for file_name, data in report['source_files_analysis'].items():
            print(f"   📋 {file_name}:")
            print(f"      测试函数: {len(data['test_functions'])}")
            print(f"      代码行数: {data['code_lines']}")
            total_test_functions += len(data['test_functions'])
            total_code_lines += data['code_lines']
        
        print(f"\n📊 总计:")
        print(f"   AI测试函数总数: {total_test_functions}")
        print(f"   AI测试代码行数: {total_code_lines}")
        
        disasm_data = report['disassembly_analysis']
        print(f"   反汇编函数数: {disasm_data['functions_found']}")
        print(f"   总指令数: {disasm_data['total_instructions']}")
        
        # 覆盖率建议
        print(f"\n💡 覆盖率分析建议:")
        if disasm_data['total_instructions'] > 0:
            print(f"   ✅ AI测试已编译到ELF中，可以进行覆盖率分析")
            print(f"   📈 使用 gcov 数据可以获得精确的行级覆盖率")
        else:
            print(f"   ⚠️  建议检查AI测试函数是否正确编译")
        
        print(f"\n📄 详细报告已保存: hyp_test_ai_coverage_analysis.json")
    
    def run_analysis(self):
        """运行完整的Hyp Test AI用例分析"""
        print("🚀 启动 Hyp Test AI 用例覆盖率分析")
        print("="*60)
        
        # 检查ELF文件
        if not os.path.exists(self.elf_path):
            print(f"❌ ELF文件不存在: {self.elf_path}")
            return None
        
        # 1. 分析ELF符号
        if not self.analyze_elf_symbols():
            print("❌ ELF符号分析失败")
            return None
        
        # 2. 分析反汇编
        self.analyze_elf_disassembly()
        
        # 3. 分析源代码映射
        self.analyze_ai_test_source_mapping()
        
        # 4. 检查并运行覆盖率分析
        self.run_coverage_analysis_if_available()
        
        # 5. 生成报告
        report = self.generate_hyp_test_analysis_report()
        
        # 6. 打印摘要
        self.print_summary_report(report)
        
        return report

if __name__ == "__main__":
    analyzer = HypTestElfCoverageAnalyzer()
    analyzer.run_analysis()
