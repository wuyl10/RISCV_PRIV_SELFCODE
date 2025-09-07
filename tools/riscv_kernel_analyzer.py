#!/usr/bin/env python3
"""
RISC-V内核核心组件覆盖率分析
专门分析RISC-V处理器核心子系统的覆盖情况
"""

import os
import re
import json
from pathlib import Path
from collections import defaultdict, Counter

class RISCVKernelAnalyzer:
    def __init__(self, gcov_dir):
        self.gcov_dir = Path(gcov_dir)
        self.kernel_components = {
            'processor': ['processor.gcda'],
            'mmu': ['mmu.gcda'],
            'csr': ['csr_init.gcda', 'csrs.gcda', 'csrrw.gcda', 'csrrc.gcda', 'csrrs.gcda', 'csrrci.gcda', 'csrrsi.gcda', 'csrrwi.gcda'],
            'interrupt': ['clint.gcda', 'plic.gcda'],
            'memory': ['mmu.gcda', 'devices.gcda', 'memif.gcda'],
            'debug': ['debug_module.gcda', 'triggers.gcda'],
            'hypervisor': ['hlv_b.gcda', 'hlv_bu.gcda', 'hlv_d.gcda', 'hlv_h.gcda', 'hlv_hu.gcda', 'hlv_w.gcda', 'hlv_wu.gcda', 'hlvx_hu.gcda', 'hlvx_wu.gcda', 'hsv_b.gcda', 'hsv_d.gcda', 'hsv_h.gcda', 'hsv_w.gcda'],
            'vector': ['vector_unit.gcda'],
            'float': ['f32_add.gcda', 'f64_add.gcda', 'fadd_s.gcda', 'fadd_d.gcda'],
            'atomic': ['lr_w.gcda', 'lr_d.gcda', 'sc_w.gcda', 'sc_d.gcda'],
            'system': ['syscall.gcda', 'ecall.gcda', 'ebreak.gcda', 'mret.gcda', 'sret.gcda'],
            'simulation': ['sim.gcda', 'spike.gcda', 'execute.gcda']
        }
        
        self.instruction_categories = {
            'RV32I_base': ['add', 'sub', 'sll', 'slt', 'sltu', 'xor', 'srl', 'sra', 'or', 'and'],
            'RV64I': ['addw', 'subw', 'sllw', 'srlw', 'sraw'],
            'RVM_multiply': ['mul', 'mulh', 'mulhsu', 'mulhu', 'div', 'divu', 'rem', 'remu'],
            'RVA_atomic': ['lr_w', 'sc_w', 'lr_d', 'sc_d', 'ssamoswap_w', 'ssamoswap_d'],
            'RVF_float': ['fadd_s', 'fsub_s', 'fmul_s', 'fdiv_s', 'fsqrt_s'],
            'RVD_double': ['fadd_d', 'fsub_d', 'fmul_d', 'fdiv_d', 'fsqrt_d'],
            'RVV_vector': ['vadd_vv', 'vsub_vv', 'vmul_vv', 'vdiv_vv'],
            'RVC_compressed': ['c_add', 'c_sub', 'c_mv', 'c_li', 'c_lui'],
            'Zicsr': ['csrrw', 'csrrs', 'csrrc', 'csrrwi', 'csrrsi', 'csrrci'],
            'Hypervisor': ['hlv_b', 'hlv_h', 'hlv_w', 'hlv_d', 'hsv_b', 'hsv_h', 'hsv_w', 'hsv_d']
        }
        
        self.coverage_data = {}
        self.instruction_stats = defaultdict(dict)
        
    def analyze_kernel_coverage(self):
        """分析RISC-V内核核心组件覆盖率"""
        print("=== RISC-V内核核心组件覆盖率分析 ===\n")
        
        # 1. 分析核心子系统覆盖率
        self.analyze_core_subsystems()
        
        # 2. 分析指令集覆盖率
        self.analyze_instruction_sets()
        
        # 3. 分析内存子系统
        self.analyze_memory_subsystem()
        
        # 4. 分析特权级支持
        self.analyze_privilege_levels()
        
        # 5. 生成内核覆盖率报告
        self.generate_kernel_report()
    
    def analyze_core_subsystems(self):
        """分析核心子系统覆盖率"""
        print("【RISC-V核心子系统覆盖率】")
        
        for subsystem, files in self.kernel_components.items():
            total_hits = 0
            covered_files = 0
            
            for file in files:
                gcda_path = self.gcov_dir / file
                if gcda_path.exists():
                    covered_files += 1
                    # 通过文件大小估算执行次数（简化方法）
                    file_size = gcda_path.stat().st_size
                    total_hits += file_size
            
            coverage_rate = covered_files / len(files) if files else 0
            
            print(f"  {subsystem:12}: {coverage_rate:6.1%} "
                  f"({covered_files}/{len(files)} 组件) "
                  f"执行数据: {total_hits:,} bytes")
            
            self.coverage_data[subsystem] = {
                'coverage': coverage_rate,
                'covered_files': covered_files,
                'total_files': len(files),
                'execution_data': total_hits
            }
    
    def analyze_instruction_sets(self):
        """分析指令集覆盖率"""
        print("\n【RISC-V指令集扩展覆盖率】")
        
        for isa_ext, instructions in self.instruction_categories.items():
            covered_count = 0
            total_hits = 0
            
            for instr in instructions:
                gcda_files = list(self.gcov_dir.glob(f"{instr}.gcda"))
                if gcda_files:
                    covered_count += 1
                    for file in gcda_files:
                        total_hits += file.stat().st_size
            
            coverage_rate = covered_count / len(instructions) if instructions else 0
            
            status = "✓ 完全支持" if coverage_rate == 1.0 else \
                    "⚠ 部分支持" if coverage_rate > 0.5 else \
                    "❌ 支持不足" if coverage_rate > 0 else \
                    "⭕ 未测试"
            
            print(f"  {isa_ext:12}: {coverage_rate:6.1%} "
                  f"({covered_count:2}/{len(instructions):2} 指令) "
                  f"{status}")
            
            self.instruction_stats[isa_ext] = {
                'coverage': coverage_rate,
                'covered': covered_count,
                'total': len(instructions),
                'execution_data': total_hits,
                'status': status
            }
    
    def analyze_memory_subsystem(self):
        """分析内存子系统覆盖率"""
        print("\n【内存管理子系统分析】")
        
        memory_components = {
            'MMU地址转换': ['mmu.gcda'],
            'TLB管理': ['sfence_vma.gcda', 'sfence_w_inval.gcda', 'sfence_inval_ir.gcda'],
            '内存访问': ['lb.gcda', 'lh.gcda', 'lw.gcda', 'ld.gcda', 'sb.gcda', 'sh.gcda', 'sw.gcda', 'sd.gcda'],
            '原子操作': ['lr_w.gcda', 'sc_w.gcda', 'lr_d.gcda', 'sc_d.gcda'],
            '虚拟化内存': ['hlv_b.gcda', 'hlv_h.gcda', 'hlv_w.gcda', 'hlv_d.gcda', 'hsv_b.gcda', 'hsv_h.gcda', 'hsv_w.gcda', 'hsv_d.gcda']
        }
        
        for component, files in memory_components.items():
            covered = sum(1 for f in files if (self.gcov_dir / f).exists())
            total = len(files)
            coverage = covered / total if total > 0 else 0
            
            total_activity = sum((self.gcov_dir / f).stat().st_size 
                               for f in files if (self.gcov_dir / f).exists())
            
            print(f"  {component:12}: {coverage:6.1%} ({covered}/{total}) "
                  f"活动度: {total_activity:,}")
    
    def analyze_privilege_levels(self):
        """分析特权级支持覆盖率"""
        print("\n【特权级架构覆盖率】")
        
        privilege_features = {
            'Machine模式': ['mret.gcda', 'mnret.gcda', 'wfi.gcda'],
            'Supervisor模式': ['sret.gcda', 'sfence_vma.gcda'],
            'User模式': ['ecall.gcda', 'ebreak.gcda'],
            'Hypervisor扩展': ['hlv_b.gcda', 'hsv_b.gcda', 'hfence_vvma.gcda', 'hfence_gvma.gcda'],
            'CSR访问': ['csrrw.gcda', 'csrrs.gcda', 'csrrc.gcda'],
            '中断处理': ['clint.gcda', 'plic.gcda'],
            '调试支持': ['debug_module.gcda', 'triggers.gcda', 'dret.gcda']
        }
        
        for privilege, files in privilege_features.items():
            covered = sum(1 for f in files if (self.gcov_dir / f).exists())
            total = len(files)
            coverage = covered / total if total > 0 else 0
            
            execution_intensity = sum((self.gcov_dir / f).stat().st_size 
                                    for f in files if (self.gcov_dir / f).exists())
            
            intensity_level = "高" if execution_intensity > 50000 else \
                            "中" if execution_intensity > 10000 else \
                            "低" if execution_intensity > 0 else "无"
            
            print(f"  {privilege:12}: {coverage:6.1%} ({covered}/{total}) "
                  f"执行强度: {intensity_level} ({execution_intensity:,})")
    
    def generate_kernel_report(self):
        """生成内核覆盖率总结报告"""
        print("\n【RISC-V内核覆盖率总结】")
        
        # 计算整体覆盖率
        total_subsystems = len(self.kernel_components)
        fully_covered = sum(1 for data in self.coverage_data.values() 
                          if data['coverage'] >= 0.8)
        
        total_instructions = sum(stats['total'] for stats in self.instruction_stats.values())
        covered_instructions = sum(stats['covered'] for stats in self.instruction_stats.values())
        
        overall_coverage = covered_instructions / total_instructions if total_instructions > 0 else 0
        
        print(f"整体指令覆盖率: {overall_coverage:.1%}")
        print(f"完全覆盖的子系统: {fully_covered}/{total_subsystems}")
        print(f"支持的ISA扩展: {len([s for s in self.instruction_stats.values() if s['coverage'] > 0])}/{len(self.instruction_stats)}")
        
        print("\n【关键发现】")
        
        # 识别最活跃的组件
        most_active = max(self.coverage_data.items(), 
                         key=lambda x: x[1]['execution_data'])
        print(f"最活跃子系统: {most_active[0]} (执行数据: {most_active[1]['execution_data']:,})")
        
        # 识别完全支持的ISA扩展
        fully_supported = [ext for ext, stats in self.instruction_stats.items() 
                          if stats['coverage'] == 1.0]
        print(f"完全支持的ISA扩展: {', '.join(fully_supported) if fully_supported else '无'}")
        
        # 识别缺失的功能
        missing_features = [ext for ext, stats in self.instruction_stats.items() 
                           if stats['coverage'] == 0]
        if missing_features:
            print(f"未测试的ISA扩展: {', '.join(missing_features)}")
        
        print("\n【测试质量评估】")
        if overall_coverage >= 0.9:
            print("✅ 优秀 - RISC-V内核功能测试非常全面")
        elif overall_coverage >= 0.7:
            print("✅ 良好 - RISC-V内核主要功能已测试")
        elif overall_coverage >= 0.5:
            print("⚠️  中等 - RISC-V内核测试覆盖需要改进")
        else:
            print("❌ 不足 - RISC-V内核测试覆盖严重不足")

def main():
    analyzer = RISCVKernelAnalyzer(".")
    analyzer.analyze_kernel_coverage()

if __name__ == "__main__":
    main()
