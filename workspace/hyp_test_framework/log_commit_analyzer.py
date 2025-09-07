#!/usr/bin/env python3
"""
AI测试用例覆盖率分析器 (基于Spike --log-commits)
该方法直接实现了论文的核心思想：统计基本块（由指令PC代表）的命中次数，
并构建测试表示向量，同时避免了Gcov的工具链版本问题。
"""

import sys
import subprocess
import re
from collections import Counter
import json
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

class LogCommitAnalyzer:
    def __init__(self, framework_dir, output_dir="coverage_analysis_log_commit"):
        self.framework_dir = Path(framework_dir)
        self.output_dir = Path(output_dir)
        self.spike_path = "/nfs/share/opt/riscv-isa-sim/bin/spike"
        self.test_elf = self.framework_dir / "build/spike/rvh_test.elf"
        self.commit_log_path = self.output_dir / "spike_commit.log"
        self.ai_test_names = []
        self.coverage_vectors = {}

        self.output_dir.mkdir(exist_ok=True)

    def run_spike_and_log_commits(self):
        """运行Spike并使用 --log-commits 收集指令执行轨迹"""
        print("▶️ 步骤1: 运行Spike并收集指令执行日志 (--log-commits)...")
        
        # Spike命令
        cmd = [
            self.spike_path,
            "--log-commits",
            "--isa=rv64gc_zfh_zba_zbb_zbc_zbs_zicbom_zicntr",
            str(self.test_elf)
        ]
        
        try:
            # Spike的--log-commits输出到stderr，所以我们需要捕获它
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=180  # 增加超时时间
            )
            
            # 将日志写入文件以便后续分析
            with open(self.commit_log_path, 'w') as f:
                f.write(result.stderr)
            
            print(f"✅ 指令执行日志已成功保存到: {self.commit_log_path}")
            return True
            
        except subprocess.TimeoutExpired:
            print("❌ 错误: Spike执行超时。")
            return False
        except Exception as e:
            print(f"❌ 错误: Spike执行时发生异常: {e}")
            return False

    def parse_commit_log(self):
        """解析commit日志，提取PC地址作为基本块，并统计命中次数"""
        print("\n▶️ 步骤2: 解析日志，构建基本块命中次数向量...")
        
        if not self.commit_log_path.exists():
            print(f"❌ 错误: 未找到日志文件 {self.commit_log_path}")
            return False

        # 正则表达式匹配 "core   0: 0x..." 行并提取PC地址
        pc_regex = re.compile(r'core\s+\d+:\s0x([0-9a-fA-F]+)')
        
        pc_hits = Counter()
        with open(self.commit_log_path, 'r') as f:
            for line in f:
                match = pc_regex.match(line)
                if match:
                    pc = match.group(1)
                    pc_hits[pc] += 1
        
        if not pc_hits:
            print("❌ 错误: 未能从日志中解析出任何PC地址。")
            return False
        
        # 论文方法：剔除恒定命中次数的块。
        # 在我们的场景（单次运行），我们简化为剔除命中次数极高或极低的块，保留有区分度的部分。
        counts = pd.Series(pc_hits)
        # 保留命中次数在5%到95%分位数之间的块，认为这些是有意义的特征
        lower_bound = counts.quantile(0.05)
        upper_bound = counts.quantile(0.95)
        
        filtered_hits = counts[(counts > lower_bound) & (counts < upper_bound)]
        
        self.coverage_vectors['all_ai_tests'] = filtered_hits.to_dict()
        
        print(f"✅ 成功构建覆盖向量。")
        print(f"   - 原始基本块数量 (唯一PC): {len(pc_hits)}")
        print(f"   - 筛选后特征维度: {len(filtered_hits)}")
        return True

    def analyze_and_report(self):
        """分析覆盖向量并生成报告"""
        print("\n▶️ 步骤3: 分析覆盖向量并生成报告...")
        
        if 'all_ai_tests' not in self.coverage_vectors:
            print("❌ 错误: 没有可供分析的覆盖率向量。")
            return

        vector_dict = self.coverage_vectors['all_ai_tests']
        vector = np.array(list(vector_dict.values()))
        
        print("\n📊 AI测试覆盖率分析报告 (基于 --log-commits)")
        print("===================================================")
        
        # 向量统计分析
        print("\n📈 覆盖向量统计分析 (基本块命中次数):")
        print(f"  - 特征维度 (有区分度的基本块数): {len(vector)}")
        print(f"  - 总命中次数 (筛选后): {np.sum(vector)}")
        print(f"  - 平均命中次数/块: {np.mean(vector):.2f}")
        print(f"  - 中位数命中次数: {np.median(vector):.2f}")
        print(f"  - 最大命中次数: {np.max(vector)}")
        print(f"  - 命中次数标准差: {np.std(vector):.2f}")
        
        # 识别“罕见”事件 (低命中次数的块)
        rare_blocks = vector[vector < np.percentile(vector, 10)] # 命中次数最低的10%
        hot_blocks = vector[vector > np.percentile(vector, 90)] # 命中次数最高的10%
        
        print("\n🎯 稀有/热点事件分析 (模拟论文方法):")
        print(f"  - 稀有基本块数量 (命中<10%分位数): {len(rare_blocks)}")
        if len(rare_blocks) > 0:
            print(f"  - 稀有块平均命中: {np.mean(rare_blocks):.2f}")
        
        print(f"  - 热点基本块数量 (命中>90%分位数): {len(hot_blocks)}")
        if len(hot_blocks) > 0:
            print(f"  - 热点块平均命中: {np.mean(hot_blocks):.2f}")

        # 保存结果
        report = {
            "vector_stats": {
                "dimension": len(vector),
                "total_hits": int(np.sum(vector)),
                "mean_hits": float(np.mean(vector)),
                "max_hits": int(np.max(vector)),
                "std_dev": float(np.std(vector)),
            },
            "rare_event_stats": {
                "count": len(rare_blocks),
                "mean_hits": float(np.mean(rare_blocks)) if len(rare_blocks) > 0 else 0,
            },
            "hot_event_stats": {
                "count": len(hot_blocks),
                "mean_hits": float(np.mean(hot_blocks)) if len(hot_blocks) > 0 else 0,
            },
            "coverage_vector_sample": dict(list(vector_dict.items())[:100]) # 示例
        }
        
        report_path = self.output_dir / "log_commit_analysis_report.json"
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        print(f"\n💾 详细分析报告已保存到: {report_path}")

        # 可视化
        plt.style.use('seaborn-v0_8-whitegrid')
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.hist(np.log10(vector), bins=50, color='darkcyan', alpha=0.8)
        ax.set_title('基本块命中次数分布 (Log10 尺度)', fontsize=16, fontweight='bold')
        ax.set_xlabel('Log10(Hit Count)', fontsize=12)
        ax.set_ylabel('基本块数量', fontsize=12)
        
        plot_path = self.output_dir / "hit_distribution_log_commit.png"
        plt.savefig(plot_path, dpi=300, bbox_inches='tight')
        print(f"🖼️ 命中次数分布图已保存到: {plot_path}")
        # plt.show()

def main():
    # 确保在正确的目录下运行
    framework_dir = Path.cwd()
    if framework_dir.name != "hyp_test_framework":
        print(f"❌ 错误: 请在 'hyp_test_framework' 目录下运行此脚本。当前目录: {framework_dir}")
        # 尝试切换目录
        target_dir = Path("/nfs/home/wuyuanlong/priv_selfcode/tools/hyp_test_framework")
        if target_dir.exists():
            print(f"   -> 自动切换到: {target_dir}")
            os.chdir(target_dir)
            framework_dir = target_dir
        else:
            return 1

    analyzer = LogCommitAnalyzer(framework_dir)
    
    if not analyzer.run_spike_and_log_commits():
        return 1
        
    if not analyzer.parse_commit_log():
        return 1
        
    analyzer.analyze_and_report()
    
    print("\n✅ 分析完成。")
    return 0

if __name__ == "__main__":
    # 添加一些必要的导入
    from pathlib import Path
    import os
    sys.exit(main())
