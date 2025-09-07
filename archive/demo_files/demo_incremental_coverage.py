#!/usr/bin/env python3
"""
增量覆盖率分析演示
创建模拟的覆盖率数据来展示增量分析功能
"""

import json
import os
from datetime import datetime
from line_coverage_bug_detector import LineCoverageBugDetector

def create_mock_coverage_data():
    """创建模拟的覆盖率数据用于演示"""
    
    # 模拟第一轮测试的覆盖率数据
    mock_baseline = {
        'timestamp': '20250907_120000',
        'test_name': 'baseline_tests',
        'coverage_data': {
            'src/test_file1.c.gcov': {
                'total_lines': 100,
                'covered_lines': 60,
                'uncovered_lines': [],
                'execution_counts': {str(i): 1 for i in range(1, 61)},  # 前60行已覆盖
                'critical_uncovered': []
            },
            'src/test_file2.c.gcov': {
                'total_lines': 80,
                'covered_lines': 40,
                'uncovered_lines': [],
                'execution_counts': {str(i): 2 for i in range(1, 41)},  # 前40行已覆盖
                'critical_uncovered': []
            },
            'src/test_file3.c.gcov': {
                'total_lines': 120,
                'covered_lines': 30,
                'uncovered_lines': [],
                'execution_counts': {str(i): 1 for i in range(1, 31)},  # 前30行已覆盖
                'critical_uncovered': []
            }
        },
        'total_lines': 300,
        'covered_lines': 130,
        'summary': {
            'files_analyzed': 3,
            'coverage_percentage': 43.33
        }
    }
    
    # 保存基线数据
    with open('coverage_baseline.json', 'w', encoding='utf-8') as f:
        json.dump(mock_baseline, f, ensure_ascii=False, indent=2)
    
    # 模拟当前测试的覆盖率数据 (增加了一些覆盖率)
    detector = LineCoverageBugDetector()
    
    # 加载基线数据
    detector.baseline_coverage = mock_baseline
    
    detector.coverage_data = {
        'src/test_file1.c.gcov': {
            'total_lines': 100,
            'covered_lines': 75,  # 增加了15行覆盖
            'uncovered_lines': [],
            'execution_counts': {str(i): 1 for i in range(1, 76)},  # 前75行已覆盖
            'critical_uncovered': []
        },
        'src/test_file2.c.gcov': {
            'total_lines': 80,
            'covered_lines': 55,  # 增加了15行覆盖
            'uncovered_lines': [],
            'execution_counts': {str(i): 2 for i in range(1, 56)},  # 前55行已覆盖
            'critical_uncovered': []
        },
        'src/test_file3.c.gcov': {
            'total_lines': 120,
            'covered_lines': 50,  # 增加了20行覆盖
            'uncovered_lines': [],
            'execution_counts': {str(i): 1 for i in range(1, 51)},  # 前50行已覆盖
            'critical_uncovered': []
        }
    }
    
    detector.total_lines = 300
    detector.covered_lines = 180  # 总共增加了50行覆盖
    
    return detector

def demo_incremental_analysis():
    """演示增量覆盖率分析"""
    print("🚀 增量覆盖率分析演示")
    print("="*60)
    
    # 1. 创建模拟数据
    print("📝 创建模拟覆盖率数据...")
    detector = create_mock_coverage_data()
    
    # 2. 进行增量分析
    print("\n🔄 执行增量分析...")
    comparison = detector.compare_with_baseline()
    
    if comparison:
        detector.print_incremental_analysis(comparison)
        
        # 3. 保存详细报告
        incremental_report = {
            'test_name': 'demo_enhanced_tests',
            'timestamp': datetime.now().isoformat(),
            'comparison_results': comparison,
            'current_coverage_data': {
                'total_lines': detector.total_lines,
                'covered_lines': detector.covered_lines,
                'coverage_percentage': (detector.covered_lines / detector.total_lines * 100)
            }
        }
        
        with open('demo_incremental_analysis.json', 'w', encoding='utf-8') as f:
            json.dump(incremental_report, f, ensure_ascii=False, indent=2)
        
        print(f"\n✅ 演示报告已保存: demo_incremental_analysis.json")
        
        # 4. 显示具体的改善详情
        print("\n📊 详细改善信息:")
        for file_path, improvement in comparison['coverage_improvement'].items():
            file_name = os.path.basename(file_path)
            print(f"   📁 {file_name}:")
            print(f"      基线覆盖率: {improvement['baseline_coverage']:.1f}%")
            print(f"      当前覆盖率: {improvement['current_coverage']:.1f}%") 
            print(f"      改善程度: {improvement['improvement']:+.1f}%")
            print()
        
        # 5. 模拟更多测试轮次
        print("🔄 模拟第三轮测试...")
        demo_third_round(detector)
    
    else:
        print("❌ 增量分析失败")

def demo_third_round(detector):
    """模拟第三轮测试的增量分析"""
    
    # 将当前数据保存为新基线
    new_baseline = {
        'timestamp': '20250907_140000',
        'test_name': 'enhanced_tests',
        'coverage_data': detector.coverage_data,
        'total_lines': detector.total_lines,
        'covered_lines': detector.covered_lines,
        'summary': {
            'files_analyzed': len(detector.coverage_data),
            'coverage_percentage': (detector.covered_lines / detector.total_lines * 100)
        }
    }
    
    with open('coverage_baseline.json', 'w', encoding='utf-8') as f:
        json.dump(new_baseline, f, ensure_ascii=False, indent=2)
    
    # 模拟第三轮测试数据 (再次增加覆盖率)
    detector.coverage_data = {
        'src/test_file1.c.gcov': {
            'total_lines': 100,
            'covered_lines': 85,  # 再增加10行覆盖
            'uncovered_lines': [],
            'execution_counts': {str(i): 1 for i in range(1, 86)},
            'critical_uncovered': []
        },
        'src/test_file2.c.gcov': {
            'total_lines': 80,
            'covered_lines': 70,  # 再增加15行覆盖
            'uncovered_lines': [],
            'execution_counts': {str(i): 2 for i in range(1, 71)},
            'critical_uncovered': []
        },
        'src/test_file3.c.gcov': {
            'total_lines': 120,
            'covered_lines': 65,  # 再增加15行覆盖
            'uncovered_lines': [],
            'execution_counts': {str(i): 1 for i in range(1, 66)},
            'critical_uncovered': []
        }
    }
    
    detector.total_lines = 300
    detector.covered_lines = 220  # 总共再增加了40行覆盖
    
    # 进行第三轮增量分析
    comparison = detector.compare_with_baseline()
    
    if comparison:
        print("\n📈 第三轮增量分析结果:")
        detector.print_incremental_analysis(comparison)
        
        # 保存第三轮报告
        third_round_report = {
            'test_name': 'comprehensive_tests',
            'timestamp': datetime.now().isoformat(),
            'comparison_results': comparison,
            'current_coverage_data': {
                'total_lines': detector.total_lines,
                'covered_lines': detector.covered_lines,
                'coverage_percentage': (detector.covered_lines / detector.total_lines * 100)
            }
        }
        
        with open('demo_third_round_analysis.json', 'w', encoding='utf-8') as f:
            json.dump(third_round_report, f, ensure_ascii=False, indent=2)
        
        print(f"\n✅ 第三轮分析报告已保存: demo_third_round_analysis.json")

def show_coverage_progression():
    """显示覆盖率增长趋势"""
    print("\n📈 覆盖率增长趋势总结:")
    print("="*50)
    
    progression = [
        {"round": "基线测试", "coverage": 43.33, "lines": 130},
        {"round": "增强测试", "coverage": 60.00, "lines": 180},
        {"round": "全面测试", "coverage": 73.33, "lines": 220}
    ]
    
    for i, data in enumerate(progression):
        improvement = data['coverage'] - progression[0]['coverage'] if i > 0 else 0
        new_lines = data['lines'] - progression[0]['lines'] if i > 0 else 0
        
        print(f"  {data['round']}: {data['coverage']:.1f}% "
              f"({data['lines']}/300 行)")
        if i > 0:
            print(f"    ↗️ 改善: +{improvement:.1f}% (+{new_lines} 行)")
        print()

if __name__ == "__main__":
    demo_incremental_analysis()
    show_coverage_progression()
    
    print("\n🎯 增量分析的优势:")
    print("   ✅ 跟踪覆盖率增长趋势")
    print("   ✅ 识别新增覆盖的代码")
    print("   ✅ 发现仍需测试的代码")
    print("   ✅ 量化测试改善效果")
    print("   ✅ 指导测试优先级")
    
    print(f"\n📄 生成的文件:")
    print(f"   - demo_incremental_analysis.json")
    print(f"   - demo_third_round_analysis.json")
    print(f"   - coverage_baseline.json")
