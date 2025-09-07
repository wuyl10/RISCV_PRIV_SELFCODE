#!/usr/bin/env python3
"""
AI生成测试用例覆盖率分析器
基于论文方法：使用GCC Gcov收集基本块命中次数
"""

import os
import subprocess
import json
import re
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
import matplotlib.pyplot as plt
import sys

class GcovCoverageAnalyzer:
    def __init__(self, framework_dir, spike_build_dir, output_dir="coverage_analysis"):
        self.framework_dir = Path(framework_dir)
        self.spike_build_dir = Path(spike_build_dir)
        self.output_dir = Path(output_dir)
        self.spike_with_gcov = "/nfs/home/wuyuanlong/priv_selfcode/tools/spike_coverage_test/install/bin/spike"
        self.test_elf = self.framework_dir / "build/spike/rvh_test.elf"
        self.ai_test_names = []
        self.coverage_vectors = {}

        self.output_dir.mkdir(exist_ok=True)

    def extract_ai_test_names(self):
        """从Spike输出中提取所有AI测试的名称"""
        print("▶️ 步骤1: 提取AI测试用例名称...")
        try:
            cmd = [self.spike_with_gcov, "--isa=rv64gc_zfh_zba_zbb_zbc_zbs_zicbom_zicntr", str(self.test_elf)]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            full_output = result.stdout + "\n" + result.stderr
            
            # 使用更宽松的正则表达式查找所有包含 "ai_test_" 的行
            self.ai_test_names = sorted(list(set(re.findall(r'.*(ai_test_\w+).*', full_output, re.MULTILINE))))
            
            if not self.ai_test_names:
                print("❌ 错误: 未能从Spike输出中提取到任何AI测试名称。")
                return False
                
            print(f"✅ 成功提取到 {len(self.ai_test_names)} 个AI测试。")
            # print("   示例:", self.ai_test_names[:3])
            return True
            
        except Exception as e:
            print(f"❌ 错误: 提取AI测试名称时发生异常: {e}")
            return False

    def run_and_collect_gcov_data(self):
        """运行带Gcov的Spike并收集覆盖率数据"""
        print("\n▶️ 步骤2: 运行带Gcov的Spike并生成覆盖率数据...")
        
        # 清理旧的覆盖率数据
        print("   - 清理旧的 .gcda 文件...")
        subprocess.run(f"find {self.spike_build_dir} -name '*.gcda' -delete", shell=True, check=True)

        # 运行Spike以生成新的 .gcda 文件
        print(f"   - 运行Spike测试: {self.test_elf}")
        try:
            subprocess.run([self.spike_with_gcov, "--isa=rv64gc_zfh_zba_zbb_zbc_zbs_zicbom_zicntr", str(self.test_elf)],
                           check=True, capture_output=True, timeout=120)
            print("✅ Spike运行完成，.gcda文件已生成。")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ 错误: Spike执行失败。返回码: {e.returncode}")
            print(f"   Stderr: {e.stderr.decode('utf-8', 'ignore')}")
            return False
        except subprocess.TimeoutExpired:
            print("❌ 错误: Spike执行超时。")
            return False

    def process_gcov_data(self):
        """使用gcovr处理.gcda文件，提取基本块命中次数"""
        print("\n▶️ 步骤3: 使用gcovr处理覆盖率数据...")
        json_report_path = self.output_dir / "gcovr_report.json"
        
        gcovr_cmd = [
            "gcovr",
            "-r", str(self.spike_build_dir),
            "--gcov-executable", "riscv64-unknown-elf-gcov",
            "--json", str(json_report_path),
            "--gcov-ignore-errors=all"
        ]
        
        print(f"   - 运行gcovr: {' '.join(gcovr_cmd)}")
        try:
            subprocess.run(gcovr_cmd, check=True, capture_output=True, text=True)
            print(f"✅ gcovr报告已生成: {json_report_path}")
            return self.parse_gcovr_json(json_report_path)
        except subprocess.CalledProcessError as e:
            print(f"❌ 错误: gcovr执行失败。返回码: {e.returncode}")
            print(f"   Stderr: {e.stderr}")
            return False
        except Exception as e:
            print(f"❌ 错误: 处理gcovr报告时发生异常: {e}")
            return False

    def parse_gcovr_json(self, json_report_path):
        """解析gcovr的JSON报告，构建测试表示向量"""
        print("\n▶️ 步骤4: 解析gcovr报告并构建测试表示向量...")
        try:
            with open(json_report_path, 'r') as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"❌ 错误: 无法读取或解析gcovr JSON报告: {e}")
            return False

        # 提取所有基本块的命中次数
        block_hits = []
        for file_data in data.get("files", []):
            for line in file_data.get("lines", []):
                if line.get("gcovr/noncode", False):
                    continue
                # 将每个基本块的命中次数作为一个特征
                block_hits.append(line.get("count", 0))
        
        if not block_hits:
            print("❌ 错误: 未能从gcovr报告中提取任何基本块命中数据。")
            return False

        # 论文方法：剔除命中次数恒定的块 (此处简化为剔除0命中和高频命中)
        df = pd.DataFrame([block_hits])
        non_constant_cols = df.columns[(df != 0).any(axis=0)] # 剔除全0
        
        # 简化处理：我们只有一个测试运行，所以无法比较不同测试的恒定块
        # 我们将所有非零命中次数作为特征向量
        self.coverage_vectors['all_ai_tests'] = df[non_constant_cols].iloc[0].tolist()
        
        print(f"✅ 成功构建测试表示向量。")
        print(f"   - 原始基本块数量: {len(block_hits)}")
        print(f"   - 筛选后特征维度: {len(self.coverage_vectors['all_ai_tests'])}")
        return True

    def analyze_and_report(self):
        """进行异常检测分析并生成报告"""
        print("\n▶️ 步骤5: 分析覆盖率向量并生成报告...")
        
        if 'all_ai_tests' not in self.coverage_vectors:
            print("❌ 错误: 没有可供分析的覆盖率向量。")
            return

        # 由于我们只有一个聚合的向量，我们分析其内部特征
        vector = np.array(self.coverage_vectors['all_ai_tests'])
        
        print("\n📊 AI测试覆盖率分析报告 (基于Gcov)")
        print("==========================================")
        print(f"覆盖的AI测试用例总数: {len(self.ai_test_names)}")
        
        # 向量统计分析
        print("\n📈 覆盖向量统计分析:")
        print(f"  - 特征维度 (有效基本块数): {len(vector)}")
        print(f"  - 总命中次数 (所有块): {np.sum(vector)}")
        print(f"  - 平均命中次数/块: {np.mean(vector):.2f}")
        print(f"  - 最大命中次数: {np.max(vector)}")
        print(f"  - 命中次数标准差: {np.std(vector):.2f}")
        
        # 识别“罕见”事件 (低命中次数的块)
        rare_blocks = vector[vector < np.percentile(vector, 10)] # 命中次数最低的10%
        print("\n🎯 稀有事件分析 (模拟论文方法):")
        print(f"  - 稀有基本块数量 (命中<10%分位数): {len(rare_blocks)}")
        print(f"  - 稀有块平均命中: {np.mean(rare_blocks):.2f}")

        # 保存结果
        report = {
            "ai_test_names": self.ai_test_names,
            "vector_stats": {
                "dimension": len(vector),
                "total_hits": int(np.sum(vector)),
                "mean_hits": float(np.mean(vector)),
                "max_hits": int(np.max(vector)),
                "std_dev": float(np.std(vector)),
            },
            "rare_event_stats": {
                "count": len(rare_blocks),
                "mean_hits": float(np.mean(rare_blocks)),
            },
            "coverage_vector_sample": vector[:100].tolist() # 示例
        }
        
        report_path = self.output_dir / "gcov_analysis_report.json"
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        print(f"\n💾 详细分析报告已保存到: {report_path}")

        # 可视化
        plt.figure(figsize=(12, 6))
        plt.hist(np.log1p(vector), bins=50, color='skyblue')
        plt.title('基本块命中次数分布 (对数尺度)')
        plt.xlabel('Log(1 + Hit Count)')
        plt.ylabel('基本块数量')
        plt.grid(True, linestyle='--', alpha=0.6)
        plot_path = self.output_dir / "hit_distribution.png"
        plt.savefig(plot_path)
        print(f"🖼️ 命中次数分布图已保存到: {plot_path}")
        # plt.show()

def main():
    framework_dir = "/nfs/home/wuyuanlong/priv_selfcode/tools/hyp_test_framework"
    spike_build_dir = "/nfs/home/wuyuanlong/priv_selfcode/tools/spike_coverage_test/build"
    
    analyzer = GcovCoverageAnalyzer(framework_dir, spike_build_dir)
    
    if not analyzer.extract_ai_test_names():
        return 1
        
    if not analyzer.run_and_collect_gcov_data():
        return 1
        
    if not analyzer.process_gcov_data():
        return 1
        
    analyzer.analyze_and_report()
    
    print("\n✅ 分析完成。")
    return 0

if __name__ == "__main__":
    sys.exit(main())
