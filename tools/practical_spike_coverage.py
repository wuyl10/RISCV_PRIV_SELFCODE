#!/usr/bin/env python3
"""
实用的Spike覆盖率收集方法

本文件详细说明了如何从Spike模拟器收集覆盖率数据的几种可行方法
"""

import subprocess
import re
import json
import logging
from pathlib import Path
from typing import Dict, List, Set, Tuple

logger = logging.getLogger(__name__)

class PracticalSpikeCoverageCollector:
    """实用的Spike覆盖率收集器"""
    
    def __init__(self, spike_path: str = "spike"):
        self.spike_path = spike_path
    
    def method1_instruction_trace(self, test_elf: str, isa_string: str = "rv64gc") -> Dict:
        """方法1: 使用Spike的调试模式收集指令执行轨迹"""
        
        logger.info("方法1: 使用Spike调试模式收集指令轨迹")
        
        try:
            # 使用-d选项启用调试模式，--log选项输出执行轨迹
            cmd = [
                self.spike_path,
                f"--isa={isa_string}",
                "-d",  # 调试模式
                "--log-commits",  # 记录提交的指令
                test_elf
            ]
            
            logger.info(f"执行命令: {' '.join(cmd)}")
            
            # 运行并捕获输出
            result = subprocess.run(
                cmd,
                input="r\nq\n",  # 发送调试命令: run, quit
                text=True,
                capture_output=True,
                timeout=60
            )
            
            # 解析执行轨迹
            coverage_data = self._parse_instruction_trace(result.stdout, result.stderr)
            
            return coverage_data
            
        except subprocess.TimeoutExpired:
            logger.error("执行超时")
            return {}
        except Exception as e:
            logger.error(f"执行失败: {e}")
            return {}
    
    def method2_functional_coverage(self, test_elf: str) -> Dict:
        """方法2: 基于测试结果的功能覆盖率"""
        
        logger.info("方法2: 基于测试结果分析功能覆盖率")
        
        try:
            # 正常运行测试
            cmd = [self.spike_path, test_elf]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # 分析测试输出，提取执行的功能
            coverage_data = self._analyze_test_output(result.stdout, result.stderr)
            
            return coverage_data
            
        except Exception as e:
            logger.error(f"功能覆盖率分析失败: {e}")
            return {}
    
    def method3_static_analysis(self, test_elf: str) -> Dict:
        """方法3: 静态分析测试代码覆盖的功能点"""
        
        logger.info("方法3: 静态分析测试代码")
        
        try:
            # 使用objdump分析二进制文件
            objdump_cmd = ["riscv64-unknown-elf-objdump", "-d", test_elf]
            
            result = subprocess.run(
                objdump_cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                coverage_data = self._analyze_disassembly(result.stdout)
                return coverage_data
            else:
                logger.error("objdump分析失败")
                return {}
                
        except Exception as e:
            logger.error(f"静态分析失败: {e}")
            return {}
    
    def method4_spike_plugins(self, test_elf: str) -> Dict:
        """方法4: 使用Spike插件机制（如果可用）"""
        
        logger.info("方法4: 尝试使用Spike插件")
        
        # 检查是否有可用的覆盖率插件
        try:
            # 列出可用插件
            plugin_cmd = [self.spike_path, "--help"]
            result = subprocess.run(plugin_cmd, capture_output=True, text=True)
            
            if "plugin" in result.stdout.lower():
                logger.info("Spike支持插件机制")
                # 这里可以实现具体的插件调用
                return {"plugin_available": True}
            else:
                logger.info("Spike不支持插件或无覆盖率插件")
                return {"plugin_available": False}
                
        except Exception as e:
            logger.error(f"插件检查失败: {e}")
            return {}
    
    def _parse_instruction_trace(self, stdout: str, stderr: str) -> Dict:
        """解析指令执行轨迹"""
        
        coverage_data = {
            "method": "instruction_trace",
            "executed_instructions": set(),
            "executed_addresses": set(),
            "instruction_counts": {},
            "coverage_points": {}
        }
        
        # Spike调试模式的指令格式示例：
        # core   0: 0x0000000080000000 (0x00000297) auipc   t0, 0x0
        # core   0: 0x0000000080000004 (0x02828613) addi    a2, t0, 40
        
        instruction_pattern = r'core\s+\d+:\s+0x([0-9a-fA-F]+)\s+\(0x([0-9a-fA-F]+)\)\s+(\w+)'
        
        all_output = stdout + stderr
        for line in all_output.split('\n'):
            match = re.search(instruction_pattern, line)
            if match:
                pc, opcode, instruction = match.groups()
                
                coverage_data["executed_addresses"].add(int(pc, 16))
                coverage_data["executed_instructions"].add(instruction.upper())
                
                # 统计指令执行次数
                if instruction in coverage_data["instruction_counts"]:
                    coverage_data["instruction_counts"][instruction] += 1
                else:
                    coverage_data["instruction_counts"][instruction] = 1
        
        # 转换set为list用于JSON序列化
        coverage_data["executed_instructions"] = list(coverage_data["executed_instructions"])
        coverage_data["executed_addresses"] = list(coverage_data["executed_addresses"])
        
        return coverage_data
    
    def _analyze_test_output(self, stdout: str, stderr: str) -> Dict:
        """分析测试输出，提取功能覆盖率"""
        
        coverage_data = {
            "method": "functional_coverage",
            "test_results": [],
            "coverage_categories": {},
            "passed_tests": 0,
            "failed_tests": 0
        }
        
        # 分析测试框架的输出格式
        # 例如: "ai_test_mstatus_complex_fields                        PASSED"
        test_pattern = r'(\w+)\s+(PASSED|FAILED)'
        
        all_output = stdout + stderr
        for line in all_output.split('\n'):
            match = re.search(test_pattern, line)
            if match:
                test_name, result = match.groups()
                
                coverage_data["test_results"].append({
                    "name": test_name,
                    "result": result
                })
                
                if result == "PASSED":
                    coverage_data["passed_tests"] += 1
                else:
                    coverage_data["failed_tests"] += 1
                
                # 根据测试名称推断覆盖的功能类别
                category = self._categorize_test(test_name)
                if category in coverage_data["coverage_categories"]:
                    coverage_data["coverage_categories"][category] += 1
                else:
                    coverage_data["coverage_categories"][category] = 1
        
        return coverage_data
    
    def _analyze_disassembly(self, disasm_output: str) -> Dict:
        """分析反汇编输出，提取静态覆盖率"""
        
        coverage_data = {
            "method": "static_analysis",
            "instructions_in_binary": set(),
            "function_names": set(),
            "csr_instructions": [],
            "privilege_instructions": []
        }
        
        # 分析反汇编输出
        # 例如: "80000000 <_start>:"
        #       "80000000:	00000297          	auipc	t0,0x0"
        
        function_pattern = r'^([0-9a-fA-F]+)\s+<(.+)>:'
        instruction_pattern = r'^\s*[0-9a-fA-F]+:\s+[0-9a-fA-F]+\s+(\w+)'
        
        for line in disasm_output.split('\n'):
            # 检查函数名
            func_match = re.match(function_pattern, line)
            if func_match:
                addr, func_name = func_match.groups()
                coverage_data["function_names"].add(func_name)
                continue
            
            # 检查指令
            instr_match = re.match(instruction_pattern, line)
            if instr_match:
                instruction = instr_match.group(1).upper()
                coverage_data["instructions_in_binary"].add(instruction)
                
                # 特殊指令分类
                if instruction.startswith('CSR'):
                    coverage_data["csr_instructions"].append(instruction)
                elif instruction in ['ECALL', 'EBREAK', 'MRET', 'SRET', 'WFI']:
                    coverage_data["privilege_instructions"].append(instruction)
        
        # 转换set为list
        coverage_data["instructions_in_binary"] = list(coverage_data["instructions_in_binary"])
        coverage_data["function_names"] = list(coverage_data["function_names"])
        
        return coverage_data
    
    def _categorize_test(self, test_name: str) -> str:
        """根据测试名称推断测试类别"""
        
        test_name_lower = test_name.lower()
        
        if 'csr' in test_name_lower:
            return 'csr'
        elif any(word in test_name_lower for word in ['privilege', 'priv', 'mstatus']):
            return 'privilege'
        elif any(word in test_name_lower for word in ['memory', 'mem', 'satp', 'sfence']):
            return 'memory'
        elif any(word in test_name_lower for word in ['interrupt', 'exception', 'timer']):
            return 'interrupt'
        elif any(word in test_name_lower for word in ['debug', 'trace', 'ebreak']):
            return 'debug'
        else:
            return 'other'
    
    def collect_all_methods(self, test_elf: str) -> Dict:
        """使用所有可用方法收集覆盖率"""
        
        logger.info("使用多种方法收集覆盖率数据")
        
        all_coverage = {
            "test_file": test_elf,
            "collection_methods": {}
        }
        
        # 方法1: 指令轨迹
        try:
            trace_data = self.method1_instruction_trace(test_elf)
            if trace_data:
                all_coverage["collection_methods"]["instruction_trace"] = trace_data
                logger.info("✅ 指令轨迹收集成功")
            else:
                logger.warning("❌ 指令轨迹收集失败")
        except Exception as e:
            logger.error(f"指令轨迹收集异常: {e}")
        
        # 方法2: 功能覆盖率
        try:
            func_data = self.method2_functional_coverage(test_elf)
            if func_data:
                all_coverage["collection_methods"]["functional_coverage"] = func_data
                logger.info("✅ 功能覆盖率收集成功")
            else:
                logger.warning("❌ 功能覆盖率收集失败")
        except Exception as e:
            logger.error(f"功能覆盖率收集异常: {e}")
        
        # 方法3: 静态分析
        try:
            static_data = self.method3_static_analysis(test_elf)
            if static_data:
                all_coverage["collection_methods"]["static_analysis"] = static_data
                logger.info("✅ 静态分析成功")
            else:
                logger.warning("❌ 静态分析失败")
        except Exception as e:
            logger.error(f"静态分析异常: {e}")
        
        # 方法4: 插件机制
        try:
            plugin_data = self.method4_spike_plugins(test_elf)
            if plugin_data:
                all_coverage["collection_methods"]["spike_plugins"] = plugin_data
                logger.info("✅ 插件检查完成")
        except Exception as e:
            logger.error(f"插件检查异常: {e}")
        
        return all_coverage


def demo_coverage_collection():
    """演示覆盖率收集功能"""
    
    print("🔍 Spike覆盖率收集方法演示")
    print("=" * 50)
    
    # 设置日志
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    
    collector = PracticalSpikeCoverageCollector()
    
    # 使用已有的测试文件
    test_elf = "/nfs/home/wuyuanlong/priv_selfcode/tools/hyp_test_framework/build/spike/rvh_test.elf"
    
    if not Path(test_elf).exists():
        print(f"❌ 测试文件不存在: {test_elf}")
        print("请先编译测试:")
        print("cd /nfs/home/wuyuanlong/priv_selfcode/tools/hyp_test_framework")
        print("make PLAT=spike CROSS_COMPILE=riscv64-unknown-elf- -j")
        return
    
    print(f"📁 使用测试文件: {test_elf}")
    
    # 收集覆盖率数据
    coverage_data = collector.collect_all_methods(test_elf)
    
    # 保存结果
    output_file = "spike_coverage_analysis.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(coverage_data, f, indent=2, ensure_ascii=False, default=str)
    
    print(f"\n📊 覆盖率数据已保存到: {output_file}")
    
    # 显示摘要
    print("\n📈 收集结果摘要:")
    for method_name, method_data in coverage_data.get("collection_methods", {}).items():
        print(f"  {method_name}:")
        
        if method_name == "functional_coverage":
            print(f"    通过测试: {method_data.get('passed_tests', 0)}")
            print(f"    失败测试: {method_data.get('failed_tests', 0)}")
            print(f"    覆盖类别: {len(method_data.get('coverage_categories', {}))}")
        
        elif method_name == "static_analysis":
            print(f"    指令类型: {len(method_data.get('instructions_in_binary', []))}")
            print(f"    函数数量: {len(method_data.get('function_names', []))}")
            print(f"    CSR指令: {len(method_data.get('csr_instructions', []))}")
        
        elif method_name == "instruction_trace":
            print(f"    执行指令: {len(method_data.get('executed_instructions', []))}")
            print(f"    执行地址: {len(method_data.get('executed_addresses', []))}")


if __name__ == "__main__":
    demo_coverage_collection()
