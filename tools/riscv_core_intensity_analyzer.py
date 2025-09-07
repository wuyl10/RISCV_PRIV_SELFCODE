#!/usr/bin/env python3
"""
RISC-V内核核心组件执行强度可视化分析器
分析各个核心组件的执行强度和重要程度
"""

import json
import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict
import os
import subprocess

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False

class RISCVCoreIntensityAnalyzer:
    def __init__(self):
        self.component_data = {}
        self.core_components = {
            'CSR控制状态寄存器': ['csr_init', 'csrs', 'csrrw', 'csrrs', 'csrrc'],
            '处理器核心': ['processor', 'cpu', 'core'],
            '内存管理单元': ['mmu', 'tlb', 'memory'],
            '中断系统': ['interrupt', 'clint', 'plic'],
            '调试系统': ['debug', 'dtm'],
            '虚拟化扩展': ['hypervisor', 'h_ext'],
            '向量处理': ['vector', 'rvv'],
            '浮点单元': ['fpu', 'float'],
            '原子操作': ['atomic', 'amo'],
            '系统控制': ['system', 'control']
        }
        
    def collect_file_sizes(self):
        """收集.gcda文件大小信息"""
        print("🔍 收集RISC-V核心组件执行数据...")
        
        try:
            # 获取所有.gcda文件及其大小
            result = subprocess.run(['find', '.', '-name', '*.gcda', '-exec', 'ls', '-l', '{}', '+'], 
                                 capture_output=True, text=True)
            
            file_sizes = {}
            total_size = 0
            
            for line in result.stdout.strip().split('\n'):
                if line and '.gcda' in line:
                    parts = line.split()
                    if len(parts) >= 9:
                        size = int(parts[4])
                        filename = os.path.basename(parts[-1]).replace('.gcda', '')
                        file_sizes[filename] = size
                        total_size += size
            
            self.component_data = file_sizes
            self.total_size = total_size
            
            print(f"✅ 收集到 {len(file_sizes)} 个组件的执行数据")
            print(f"📊 总执行数据量: {total_size:,} bytes")
            
        except Exception as e:
            print(f"❌ 收集数据失败: {e}")
            
    def categorize_components(self):
        """将组件按功能分类"""
        categorized = defaultdict(int)
        uncategorized = {}
        
        for filename, size in self.component_data.items():
            found_category = False
            
            for category, keywords in self.core_components.items():
                if any(keyword in filename.lower() for keyword in keywords):
                    categorized[category] += size
                    found_category = True
                    break
            
            if not found_category:
                uncategorized[filename] = size
                
        return dict(categorized), uncategorized
        
    def analyze_intensity(self):
        """分析执行强度"""
        categorized, uncategorized = self.categorize_components()
        
        print("\n🔥 RISC-V核心组件执行强度分析:")
        print("=" * 60)
        
        # 按执行强度排序
        sorted_components = sorted(categorized.items(), key=lambda x: x[1], reverse=True)
        
        for i, (category, size) in enumerate(sorted_components, 1):
            percentage = (size / self.total_size) * 100
            intensity = "🔥🔥🔥" if percentage > 30 else "🔥🔥" if percentage > 10 else "🔥"
            
            print(f"{i:2d}. {category:15} | {size:8,} bytes | {percentage:5.1f}% {intensity}")
            
        # 显示未分类组件
        if uncategorized:
            print(f"\n📋 其他组件 ({len(uncategorized)}个):")
            other_total = sum(uncategorized.values())
            other_percentage = (other_total / self.total_size) * 100
            print(f"    总计: {other_total:,} bytes ({other_percentage:.1f}%)")
            
        return categorized, uncategorized
        
    def create_intensity_visualization(self, categorized, uncategorized):
        """创建执行强度可视化图表"""
        print("\n📊 生成RISC-V核心组件执行强度可视化...")
        
        # 创建大图表
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('RISC-V内核核心组件执行强度分析', fontsize=16, fontweight='bold')
        
        # 1. 饼图 - 组件执行强度分布
        sizes = list(categorized.values())
        labels = list(categorized.keys())
        colors = plt.cm.Set3(np.linspace(0, 1, len(labels)))
        
        wedges, texts, autotexts = ax1.pie(sizes, labels=labels, autopct='%1.1f%%', 
                                          colors=colors, startangle=90)
        ax1.set_title('核心组件执行强度分布', fontweight='bold')
        
        # 2. 柱状图 - 组件大小对比
        sorted_items = sorted(categorized.items(), key=lambda x: x[1], reverse=True)
        categories = [item[0] for item in sorted_items]
        values = [item[1] for item in sorted_items]
        
        bars = ax2.bar(range(len(categories)), values, color=colors[:len(categories)])
        ax2.set_title('组件执行数据量对比', fontweight='bold')
        ax2.set_xlabel('组件类别')
        ax2.set_ylabel('执行数据量 (bytes)')
        ax2.set_xticks(range(len(categories)))
        ax2.set_xticklabels(categories, rotation=45, ha='right')
        
        # 添加数值标签
        for bar, value in zip(bars, values):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'{value:,}', ha='center', va='bottom', fontsize=8)
        
        # 3. CSR子系统详细分析
        csr_components = {}
        for filename, size in self.component_data.items():
            if any(keyword in filename.lower() for keyword in ['csr', 'control']):
                csr_components[filename] = size
                
        if csr_components:
            csr_names = list(csr_components.keys())
            csr_sizes = list(csr_components.values())
            
            bars3 = ax3.bar(csr_names, csr_sizes, color='orange', alpha=0.7)
            ax3.set_title('CSR子系统详细分析 (最活跃组件)', fontweight='bold')
            ax3.set_xlabel('CSR组件')
            ax3.set_ylabel('执行数据量 (bytes)')
            ax3.tick_params(axis='x', rotation=45)
            
            # 添加数值标签
            for bar, value in zip(bars3, csr_sizes):
                height = bar.get_height()
                ax3.text(bar.get_x() + bar.get_width()/2., height,
                        f'{value:,}', ha='center', va='bottom', fontsize=8)
        
        # 4. 执行强度分级
        intensity_levels = {
            '超高强度 (>30%)': [],
            '高强度 (10-30%)': [],
            '中等强度 (5-10%)': [],
            '低强度 (<5%)': []
        }
        
        for category, size in categorized.items():
            percentage = (size / self.total_size) * 100
            if percentage > 30:
                intensity_levels['超高强度 (>30%)'].append((category, percentage))
            elif percentage > 10:
                intensity_levels['高强度 (10-30%)'].append((category, percentage))
            elif percentage > 5:
                intensity_levels['中等强度 (5-10%)'].append((category, percentage))
            else:
                intensity_levels['低强度 (<5%)'].append((category, percentage))
        
        # 绘制强度分级
        y_pos = 0
        level_colors = ['red', 'orange', 'yellow', 'lightblue']
        
        for i, (level, components) in enumerate(intensity_levels.items()):
            if components:
                for component, percentage in components:
                    ax4.barh(y_pos, percentage, color=level_colors[i], alpha=0.7, 
                            label=level if component == components[0][0] else "")
                    ax4.text(percentage + 1, y_pos, f'{component} ({percentage:.1f}%)', 
                            va='center', fontsize=8)
                    y_pos += 1
                    
        ax4.set_title('组件执行强度分级', fontweight='bold')
        ax4.set_xlabel('执行强度百分比 (%)')
        ax4.set_yticks([])
        ax4.legend()
        
        plt.tight_layout()
        plt.savefig('riscv_core_intensity_analysis.png', dpi=300, bbox_inches='tight')
        print("✅ 可视化图表已保存: riscv_core_intensity_analysis.png")
        
    def generate_summary_report(self, categorized, uncategorized):
        """生成执行强度摘要报告"""
        report = {
            "analysis_type": "RISC-V核心组件执行强度分析",
            "total_execution_data": self.total_size,
            "total_components": len(self.component_data),
            "categorized_components": len(categorized),
            "component_intensity": {},
            "intensity_ranking": [],
            "core_findings": []
        }
        
        # 计算每个组件的强度指标
        for category, size in categorized.items():
            percentage = (size / self.total_size) * 100
            intensity_level = "超高" if percentage > 30 else "高" if percentage > 10 else "中等" if percentage > 5 else "低"
            
            report["component_intensity"][category] = {
                "execution_data_bytes": size,
                "percentage": round(percentage, 2),
                "intensity_level": intensity_level
            }
            
        # 强度排名
        sorted_components = sorted(categorized.items(), key=lambda x: x[1], reverse=True)
        for i, (category, size) in enumerate(sorted_components, 1):
            percentage = (size / self.total_size) * 100
            report["intensity_ranking"].append({
                "rank": i,
                "component": category,
                "execution_data": size,
                "percentage": round(percentage, 2)
            })
            
        # 核心发现
        if sorted_components:
            top_component = sorted_components[0]
            top_percentage = (top_component[1] / self.total_size) * 100
            
            report["core_findings"] = [
                f"最活跃组件: {top_component[0]} ({top_percentage:.1f}%)",
                f"总执行数据量: {self.total_size:,} bytes",
                f"分析组件数量: {len(categorized)} 个核心组件",
                f"覆盖度评估: {'优秀' if len(categorized) >= 8 else '良好' if len(categorized) >= 5 else '一般'}"
            ]
            
        # 保存报告
        with open('riscv_core_intensity_report.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
            
        print("\n✅ 执行强度分析报告已生成: riscv_core_intensity_report.json")
        return report
        
    def run_analysis(self):
        """执行完整的强度分析"""
        print("🚀 启动RISC-V内核核心组件执行强度分析")
        print("=" * 60)
        
        # 1. 收集数据
        self.collect_file_sizes()
        
        # 2. 分析强度
        categorized, uncategorized = self.analyze_intensity()
        
        # 3. 创建可视化
        self.create_intensity_visualization(categorized, uncategorized)
        
        # 4. 生成报告
        report = self.generate_summary_report(categorized, uncategorized)
        
        print("\n🎯 分析完成!")
        print("📊 检查以下文件:")
        print("   - riscv_core_intensity_analysis.png (可视化图表)")
        print("   - riscv_core_intensity_report.json (详细报告)")
        
        return report

if __name__ == "__main__":
    analyzer = RISCVCoreIntensityAnalyzer()
    analyzer.run_analysis()
