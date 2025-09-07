#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Spike覆盖率收集器
Enhanced Spike Coverage Collector

基于论文方法论实现：
1. 精确收集Spike执行轨迹
2. 分析指令级覆盖率
3. 识别执行热点和冷点
4. 提供反馈用于测试生成
"""

import os
import re
import json
import time
import logging
import subprocess
from typing import Dict, List, Set, Tuple, Optional
from pathlib import Path
from dataclasses import dataclass, field
from collections import defaultdict, Counter
import numpy as np

logger = logging.getLogger(__name__)

@dataclass
class InstructionTrace:
    """指令执行轨迹"""
    pc: int
    instruction: str
    opcode: str
    operands: List[str] = field(default_factory=list)
    privilege_mode: str = "M"
    cycle: int = 0
    csr_access: Optional[str] = None
    memory_access: Optional[Dict] = None
    exception_info: Optional[Dict] = None

@dataclass
class CoverageMetrics:
    """覆盖率指标"""
    total_instructions: int = 0
    unique_pcs: Set[int] = field(default_factory=set)
    instruction_counts: Dict[str, int] = field(default_factory=Counter)
    opcode_coverage: Dict[str, int] = field(default_factory=Counter)
    csr_accesses: Dict[str, int] = field(default_factory=Counter)
    privilege_transitions: List[Tuple[str, str]] = field(default_factory=list)
    branch_coverage: Dict[int, Dict[str, bool]] = field(default_factory=dict)
    exception_coverage: Dict[str, int] = field(default_factory=Counter)
    memory_regions: Set[int] = field(default_factory=set)

class SpikeCoverageCollector:
    """Spike覆盖率收集器"""
    
    def __init__(self, spike_path: str = "spike", isa: str = "rv64gc"):
        self.spike_path = spike_path
        self.isa = isa
        self.coverage_metrics = CoverageMetrics()
        self.instruction_traces: List[InstructionTrace] = []
        
        # 指令模式匹配
        self.instruction_patterns = {
            'pc_pattern': re.compile(r'C0:\s+(\w+)\s+\(0x(\w+)\)\s+(.+)'),
            'csr_pattern': re.compile(r'csr\s+(\w+)'),
            'exception_pattern': re.compile(r'exception\s+(\w+)|trap\s+(\w+)'),
            'privilege_pattern': re.compile(r'privilege\s+(\w+)'),
            'memory_pattern': re.compile(r'mem\s+(\w+)\s+(\w+)')
        }
        
        # RISC-V指令分类
        self.instruction_categories = {
            'arithmetic': ['add', 'sub', 'mul', 'div', 'rem', 'and', 'or', 'xor'],
            'load_store': ['lb', 'lh', 'lw', 'ld', 'sb', 'sh', 'sw', 'sd', 'lbu', 'lhu', 'lwu'],
            'branch': ['beq', 'bne', 'blt', 'bge', 'bltu', 'bgeu'],
            'jump': ['jal', 'jalr'],
            'csr': ['csrw', 'csrr', 'csrs', 'csrc', 'csrwi', 'csrri', 'csrsi', 'csrci'],
            'privilege': ['ecall', 'ebreak', 'mret', 'sret', 'wfi'],
            'memory': ['fence', 'fence.i', 'sfence.vma'],
            'system': ['nop', 'auipc', 'lui']
        }
    
    def collect_coverage(self, test_elf: str, timeout: int = 60, 
                        collect_traces: bool = True) -> Tuple[bool, CoverageMetrics, List[InstructionTrace]]:
        """收集测试的覆盖率数据"""
        logger.info(f"Collecting coverage for {test_elf}")
        
        # 重置状态
        self.coverage_metrics = CoverageMetrics()
        self.instruction_traces = []
        
        try:
            # 运行Spike并收集详细输出
            success, output = self._run_spike_with_tracing(test_elf, timeout)
            
            if not success:
                logger.error(f"Spike execution failed for {test_elf}")
                return False, self.coverage_metrics, []
            
            # 解析输出并更新覆盖率
            self._parse_spike_output(output, collect_traces)
            
            # 计算衍生指标
            self._calculate_derived_metrics()
            
            logger.info(f"Coverage collection completed: {len(self.coverage_metrics.unique_pcs)} unique PCs")
            return True, self.coverage_metrics, self.instruction_traces
            
        except Exception as e:
            logger.error(f"Error collecting coverage: {e}")
            return False, self.coverage_metrics, []
    
    def _run_spike_with_tracing(self, test_elf: str, timeout: int) -> Tuple[bool, str]:
        """运行Spike并启用详细追踪"""
        
        # 构建Spike命令
        cmd = [
            self.spike_path,
            f"--isa={self.isa}",
            "--log-commits",
            "--log",
            test_elf
        ]
        
        try:
            # 运行Spike
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=os.getcwd()
            )
            
            success = result.returncode == 0
            output = result.stdout + "\n" + result.stderr
            
            if not success:
                logger.warning(f"Spike returned non-zero exit code: {result.returncode}")
                logger.debug(f"Spike stderr: {result.stderr}")
            
            return success, output
            
        except subprocess.TimeoutExpired:
            logger.warning(f"Spike execution timed out after {timeout}s")
            return False, ""
        except Exception as e:
            logger.error(f"Error running Spike: {e}")
            return False, ""
    
    def _parse_spike_output(self, output: str, collect_traces: bool = True):
        """解析Spike输出"""
        lines = output.split('\n')
        current_privilege = "M"
        
        for line_num, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
            
            try:
                # 解析指令执行记录
                if self._parse_instruction_line(line, current_privilege, collect_traces):
                    continue
                
                # 解析特权级变化
                priv_match = self.instruction_patterns['privilege_pattern'].search(line)
                if priv_match:
                    new_privilege = priv_match.group(1).upper()
                    if new_privilege != current_privilege:
                        self.coverage_metrics.privilege_transitions.append(
                            (current_privilege, new_privilege)
                        )
                        current_privilege = new_privilege
                    continue
                
                # 解析异常信息
                exc_match = self.instruction_patterns['exception_pattern'].search(line)
                if exc_match:
                    exception_type = exc_match.group(1) or exc_match.group(2)
                    if exception_type:
                        self.coverage_metrics.exception_coverage[exception_type] += 1
                    continue
                
            except Exception as e:
                logger.debug(f"Error parsing line {line_num}: {line} - {e}")
                continue
    
    def _parse_instruction_line(self, line: str, current_privilege: str, collect_traces: bool) -> bool:
        """解析指令行"""
        # 匹配指令执行模式：C0: 80000000 (0x00000297) auipc t0, 0x0
        pc_match = self.instruction_patterns['pc_pattern'].search(line)
        if not pc_match:
            return False
        
        try:
            pc_str = pc_match.group(1)
            pc = int(pc_str, 16)
            instruction_hex = pc_match.group(2)
            instruction_str = pc_match.group(3).strip()
            
            # 解析指令
            opcode, operands = self._parse_instruction_details(instruction_str)
            
            # 更新覆盖率指标
            self.coverage_metrics.total_instructions += 1
            self.coverage_metrics.unique_pcs.add(pc)
            self.coverage_metrics.instruction_counts[instruction_str] += 1
            self.coverage_metrics.opcode_coverage[opcode] += 1
            
            # 检查CSR访问
            csr_access = None
            if opcode.startswith('csr'):
                csr_match = re.search(r'csr(\w+)', instruction_str)
                if csr_match:
                    csr_access = csr_match.group(1)
                    self.coverage_metrics.csr_accesses[csr_access] += 1
            
            # 检查内存访问
            memory_access = None
            if opcode in ['lb', 'lh', 'lw', 'ld', 'sb', 'sh', 'sw', 'sd', 'lbu', 'lhu', 'lwu']:
                # 简化的内存访问检测
                memory_access = {'type': 'load' if opcode.startswith('l') else 'store'}
                # 可以扩展为更详细的地址分析
                self.coverage_metrics.memory_regions.add(pc & 0xFFFFF000)  # 页级别
            
            # 分支覆盖率分析
            if opcode in ['beq', 'bne', 'blt', 'bge', 'bltu', 'bgeu', 'jal', 'jalr']:
                if pc not in self.coverage_metrics.branch_coverage:
                    self.coverage_metrics.branch_coverage[pc] = {'taken': False, 'not_taken': False}
                # 这里需要更复杂的逻辑来确定分支是否被采用
                self.coverage_metrics.branch_coverage[pc]['taken'] = True
            
            # 收集详细轨迹
            if collect_traces:
                trace = InstructionTrace(
                    pc=pc,
                    instruction=instruction_str,
                    opcode=opcode,
                    operands=operands,
                    privilege_mode=current_privilege,
                    cycle=self.coverage_metrics.total_instructions,
                    csr_access=csr_access,
                    memory_access=memory_access
                )
                self.instruction_traces.append(trace)
            
            return True
            
        except Exception as e:
            logger.debug(f"Error parsing instruction line: {line} - {e}")
            return False
    
    def _parse_instruction_details(self, instruction_str: str) -> Tuple[str, List[str]]:
        """解析指令详情"""
        parts = instruction_str.split()
        if not parts:
            return "unknown", []
        
        opcode = parts[0].lower()
        operands = parts[1:] if len(parts) > 1 else []
        
        # 清理操作数
        cleaned_operands = []
        for operand in operands:
            # 移除逗号和其他标点
            cleaned = re.sub(r'[,\(\)]', '', operand)
            if cleaned:
                cleaned_operands.append(cleaned)
        
        return opcode, cleaned_operands
    
    def _calculate_derived_metrics(self):
        """计算衍生指标"""
        # 可以在这里计算更复杂的覆盖率指标
        # 例如：指令类别覆盖率、热点分析等
        pass
    
    def get_coverage_summary(self) -> Dict:
        """获取覆盖率摘要"""
        # 按类别统计指令覆盖率
        category_coverage = defaultdict(int)
        total_by_category = defaultdict(int)
        
        for opcode, count in self.coverage_metrics.opcode_coverage.items():
            category = self._get_instruction_category(opcode)
            category_coverage[category] += count
            total_by_category[category] += 1
        
        # 计算覆盖率百分比
        category_percentages = {}
        for category in category_coverage:
            if category in self.instruction_categories:
                available_instructions = len(self.instruction_categories[category])
                covered_instructions = total_by_category[category]
                coverage_rate = (covered_instructions / available_instructions) * 100 if available_instructions > 0 else 0
                category_percentages[category] = {
                    'covered': covered_instructions,
                    'total': available_instructions,
                    'percentage': coverage_rate,
                    'execution_count': category_coverage[category]
                }
        
        return {
            'overall': {
                'total_instructions_executed': self.coverage_metrics.total_instructions,
                'unique_pcs': len(self.coverage_metrics.unique_pcs),
                'unique_opcodes': len(self.coverage_metrics.opcode_coverage),
                'privilege_transitions': len(self.coverage_metrics.privilege_transitions),
                'csr_accesses': len(self.coverage_metrics.csr_accesses),
                'exceptions': len(self.coverage_metrics.exception_coverage),
                'memory_regions': len(self.coverage_metrics.memory_regions)
            },
            'categories': category_percentages,
            'top_instructions': dict(self.coverage_metrics.opcode_coverage.most_common(10)),
            'csr_usage': dict(self.coverage_metrics.csr_accesses),
            'exception_types': dict(self.coverage_metrics.exception_coverage)
        }
    
    def _get_instruction_category(self, opcode: str) -> str:
        """获取指令类别"""
        for category, instructions in self.instruction_categories.items():
            if opcode in instructions:
                return category
        return 'other'
    
    def export_coverage_data(self, output_file: str):
        """导出覆盖率数据"""
        coverage_data = {
            'timestamp': time.time(),
            'summary': self.get_coverage_summary(),
            'detailed_metrics': {
                'instruction_counts': dict(self.coverage_metrics.instruction_counts),
                'opcode_coverage': dict(self.coverage_metrics.opcode_coverage),
                'unique_pcs': list(self.coverage_metrics.unique_pcs),
                'privilege_transitions': self.coverage_metrics.privilege_transitions,
                'branch_coverage': {
                    str(pc): branches for pc, branches in self.coverage_metrics.branch_coverage.items()
                }
            }
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(coverage_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Coverage data exported to {output_file}")
    
    def identify_coverage_gaps(self, reference_instructions: Optional[Set[str]] = None) -> Dict:
        """识别覆盖率空白"""
        gaps = {}
        
        for category, instructions in self.instruction_categories.items():
            covered_in_category = set()
            for opcode in self.coverage_metrics.opcode_coverage.keys():
                if opcode in instructions:
                    covered_in_category.add(opcode)
            
            uncovered = set(instructions) - covered_in_category
            if uncovered:
                gaps[category] = {
                    'uncovered_instructions': list(uncovered),
                    'coverage_rate': len(covered_in_category) / len(instructions),
                    'priority': self._calculate_category_priority(category)
                }
        
        return gaps
    
    def _calculate_category_priority(self, category: str) -> int:
        """计算类别优先级"""
        priority_map = {
            'privilege': 10,
            'csr': 9,
            'memory': 8,
            'branch': 7,
            'jump': 7,
            'load_store': 6,
            'arithmetic': 5,
            'system': 4
        }
        return priority_map.get(category, 3)
    
    def generate_heatmap_data(self) -> Dict:
        """生成热力图数据"""
        # PC热力图
        pc_heatmap = {}
        for trace in self.instruction_traces:
            pc_region = trace.pc & 0xFFFF0000  # 64KB区域
            if pc_region not in pc_heatmap:
                pc_heatmap[pc_region] = 0
            pc_heatmap[pc_region] += 1
        
        # 指令热力图
        instruction_heatmap = dict(self.coverage_metrics.opcode_coverage.most_common(20))
        
        return {
            'pc_regions': pc_heatmap,
            'instruction_frequency': instruction_heatmap,
            'execution_timeline': [
                {'cycle': i, 'pc': trace.pc, 'opcode': trace.opcode}
                for i, trace in enumerate(self.instruction_traces[-100:])  # 最后100条指令
            ]
        }

def main():
    """测试覆盖率收集器"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Spike Coverage Collector')
    parser.add_argument('test_elf', help='Test ELF file')
    parser.add_argument('--output', '-o', help='Output coverage file')
    parser.add_argument('--timeout', type=int, default=60, help='Execution timeout')
    parser.add_argument('--no-traces', action='store_true', help='Disable trace collection')
    
    args = parser.parse_args()
    
    # 创建收集器
    collector = SpikeCoverageCollector()
    
    # 收集覆盖率
    success, metrics, traces = collector.collect_coverage(
        args.test_elf,
        timeout=args.timeout,
        collect_traces=not args.no_traces
    )
    
    if success:
        # 打印摘要
        summary = collector.get_coverage_summary()
        print("Coverage Summary:")
        print(f"  Total Instructions: {summary['overall']['total_instructions_executed']}")
        print(f"  Unique PCs: {summary['overall']['unique_pcs']}")
        print(f"  Unique Opcodes: {summary['overall']['unique_opcodes']}")
        
        # 导出数据
        if args.output:
            collector.export_coverage_data(args.output)
        
        # 识别空白
        gaps = collector.identify_coverage_gaps()
        if gaps:
            print("\nCoverage Gaps:")
            for category, gap_info in gaps.items():
                print(f"  {category}: {len(gap_info['uncovered_instructions'])} uncovered")
        
        return 0
    else:
        print("Coverage collection failed")
        return 1

if __name__ == "__main__":
    import sys
    sys.exit(main())
