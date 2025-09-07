#!/usr/bin/env python3
"""
覆盖率收敛演示脚本

这个脚本演示如何使用覆盖率驱动的测试收敛系统
"""

import sys
import json
from pathlib import Path

# 添加工具目录到Python路径
tools_dir = Path(__file__).parent
sys.path.insert(0, str(tools_dir))

def create_demo_report():
    """创建一个演示用的覆盖率报告"""
    
    demo_report = {
        "convergence_summary": {
            "iterations_run": 8,
            "initial_coverage": 45.2,
            "final_coverage": 87.3,
            "coverage_improvement": 42.1,
            "target_achieved": True,
            "tests_generated": 15
        },
        "coverage_progression": [
            {"iteration": 1, "coverage": 45.2, "new_points_covered": 0},
            {"iteration": 2, "coverage": 52.8, "new_points_covered": 12},
            {"iteration": 3, "coverage": 61.5, "new_points_covered": 9},
            {"iteration": 4, "coverage": 68.9, "new_points_covered": 8},
            {"iteration": 5, "coverage": 74.2, "new_points_covered": 6},
            {"iteration": 6, "coverage": 79.1, "new_points_covered": 5},
            {"iteration": 7, "coverage": 83.6, "new_points_covered": 4},
            {"iteration": 8, "coverage": 87.3, "new_points_covered": 3}
        ],
        "final_coverage_report": {
            "timestamp": 1694088292.0,
            "total_coverage_points": 156,
            "covered_points": 136,
            "uncovered_points": 20,
            "coverage_percentage": 87.3,
            "category_breakdown": {
                "privilege": {"total": 25, "covered": 24, "percentage": 96.0},
                "csr": {"total": 35, "covered": 32, "percentage": 91.4},
                "memory": {"total": 28, "covered": 24, "percentage": 85.7},
                "interrupt": {"total": 18, "covered": 16, "percentage": 88.9},
                "arithmetic": {"total": 22, "covered": 18, "percentage": 81.8},
                "branch": {"total": 16, "covered": 13, "percentage": 81.3},
                "load_store": {"total": 12, "covered": 9, "percentage": 75.0}
            }
        },
        "recommendations": [
            "类别 'load_store' 覆盖率较低 (75.0%)，需要更多测试",
            "类别 'arithmetic' 覆盖率较低 (81.8%)，需要更多测试", 
            "覆盖率改进趋缓，考虑手动添加特定场景的测试"
        ]
    }
    
    return demo_report

def run_demo():
    """运行演示"""
    
    print("🎯 Spike覆盖率驱动测试收敛系统演示")
    print("=" * 50)
    
    # 创建演示报告
    print("📊 创建演示覆盖率报告...")
    demo_report = create_demo_report()
    
    # 保存演示报告
    demo_report_file = "demo_coverage_report.json"
    with open(demo_report_file, 'w', encoding='utf-8') as f:
        json.dump(demo_report, f, indent=2, ensure_ascii=False)
    
    print(f"✅ 演示报告已创建: {demo_report_file}")
    
    # 显示摘要
    summary = demo_report["convergence_summary"]
    print(f"\n📈 演示收敛结果:")
    print(f"  迭代次数: {summary['iterations_run']}")
    print(f"  初始覆盖率: {summary['initial_coverage']:.1f}%")
    print(f"  最终覆盖率: {summary['final_coverage']:.1f}%")
    print(f"  覆盖率提升: {summary['coverage_improvement']:.1f}%")
    print(f"  目标达成: {'✅ 是' if summary['target_achieved'] else '❌ 否'}")
    print(f"  生成测试数: {summary['tests_generated']}")
    
    # 显示分类别覆盖率
    print(f"\n📋 分类别覆盖率:")
    category_breakdown = demo_report["final_coverage_report"]["category_breakdown"]
    for category, data in category_breakdown.items():
        print(f"  {category:12}: {data['percentage']:5.1f}% ({data['covered']}/{data['total']})")
    
    # 演示可视化工具
    print(f"\n🎨 生成可视化报告...")
    try:
        from coverage_visualizer import generate_html_report
        
        html_file = "demo_coverage_report.html"
        generate_html_report(demo_report, html_file)
        print(f"✅ HTML报告已生成: {html_file}")
        
        # 提示如何查看
        print(f"\n💡 查看报告:")
        print(f"  在浏览器中打开: file://{Path.cwd()}/{html_file}")
        print(f"  或运行: python3 coverage_visualizer.py {demo_report_file} --open-browser")
        
    except ImportError:
        print("❌ 无法导入可视化模块")
    except Exception as e:
        print(f"❌ 生成可视化报告失败: {e}")
    
    # 演示配置选项
    print(f"\n⚙️  演示配置管理:")
    print(f"  查看配置: cat coverage_config.json | head -20")
    print(f"  修改目标覆盖率: 编辑 coverage_targets.global.target_percentage")
    print(f"  调整类别优先级: 编辑 coverage_targets.categories")
    
    # 演示命令行选项
    print(f"\n🚀 实际使用示例:")
    print(f"  环境检查: python3 start_coverage_convergence.py --check-only")
    print(f"  干运行模式: python3 start_coverage_convergence.py --dry-run")
    print(f"  开始收敛: python3 start_coverage_convergence.py --target 90")
    print(f"  详细输出: python3 start_coverage_convergence.py --verbose")
    
    print(f"\n📚 更多信息请查看: COVERAGE_USAGE.md")

if __name__ == "__main__":
    run_demo()
