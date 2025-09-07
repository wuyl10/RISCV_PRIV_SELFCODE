#!/usr/bin/env python3
"""
Spike源码覆盖率详细分析报告

分析特定核心模块的覆盖率情况
"""

import subprocess
import json
from pathlib import Path
from collections import defaultdict

def analyze_spike_coverage():
    """分析Spike覆盖率"""
    
    work_dir = Path("spike_coverage_test").absolute()
    coverage_dir = work_dir / "coverage_output"
    build_dir = work_dir / "build"
    
    print("🔍 Spike源码覆盖率详细分析")
    print("=" * 60)
    
    # 关键模块列表
    key_modules = [
        "execute", "processor", "mmu", "decode", "sim", "isa_parser", 
        "rocc", "trap", "devices", "debug_module", "extension"
    ]
    
    coverage_summary = {
        "key_modules": {},
        "instruction_coverage": {},
        "total_stats": {
            "analyzed_files": 0,
            "total_lines": 0,
            "covered_lines": 0
        }
    }
    
    # 查找所有.gcno文件和对应的.gcda文件
    gcno_files = list(build_dir.glob("*.gcno"))
    print(f"📁 总共找到{len(gcno_files)}个编译单元")
    
    # 按模块分类
    module_files = defaultdict(list)
    instruction_files = []
    
    for gcno_file in gcno_files:
        filename = gcno_file.stem
        
        # 检查是否是关键模块
        is_key_module = False
        for module in key_modules:
            if module in filename.lower():
                module_files[module].append(gcno_file)
                is_key_module = True
                break
        
        # 如果不是关键模块，可能是指令实现
        if not is_key_module:
            instruction_files.append(gcno_file)
    
    print(f"\n📊 模块分类:")
    print(f"  关键模块文件: {sum(len(files) for files in module_files.values())}")
    print(f"  指令实现文件: {len(instruction_files)}")
    
    # 分析关键模块覆盖率
    print(f"\n🎯 关键模块覆盖率分析:")
    
    for module_name, files in module_files.items():
        print(f"\n  📋 {module_name}模块 ({len(files)}个文件):")
        
        module_stats = {
            "files": len(files),
            "total_lines": 0,
            "covered_lines": 0,
            "coverage_percent": 0.0,
            "details": []
        }
        
        for gcno_file in files:
            coverage_info = get_file_coverage(gcno_file, coverage_dir)
            if coverage_info:
                module_stats["total_lines"] += coverage_info["total_lines"]
                module_stats["covered_lines"] += coverage_info["covered_lines"]
                module_stats["details"].append(coverage_info)
                
                print(f"    {gcno_file.name}: {coverage_info['coverage_percent']:.1f}% ({coverage_info['covered_lines']}/{coverage_info['total_lines']})")
        
        if module_stats["total_lines"] > 0:
            module_stats["coverage_percent"] = module_stats["covered_lines"] / module_stats["total_lines"] * 100
            print(f"    总计: {module_stats['coverage_percent']:.1f}% ({module_stats['covered_lines']}/{module_stats['total_lines']})")
        
        coverage_summary["key_modules"][module_name] = module_stats
    
    # 分析指令覆盖率（抽样）
    print(f"\n🔧 指令实现覆盖率分析 (前20个样本):")
    
    instruction_stats = {
        "sampled_files": 0,
        "total_lines": 0,
        "covered_lines": 0,
        "coverage_percent": 0.0
    }
    
    for i, gcno_file in enumerate(instruction_files[:20]):
        coverage_info = get_file_coverage(gcno_file, coverage_dir)
        if coverage_info:
            instruction_stats["sampled_files"] += 1
            instruction_stats["total_lines"] += coverage_info["total_lines"]
            instruction_stats["covered_lines"] += coverage_info["covered_lines"]
            
            if i < 5:  # 只显示前5个
                print(f"  {gcno_file.name}: {coverage_info['coverage_percent']:.1f}%")
    
    if instruction_stats["total_lines"] > 0:
        instruction_stats["coverage_percent"] = instruction_stats["covered_lines"] / instruction_stats["total_lines"] * 100
    
    coverage_summary["instruction_coverage"] = instruction_stats
    
    # 计算总体统计
    total_analyzed = sum(stats["files"] for stats in coverage_summary["key_modules"].values()) + instruction_stats["sampled_files"]
    total_lines = sum(stats["total_lines"] for stats in coverage_summary["key_modules"].values()) + instruction_stats["total_lines"]
    total_covered = sum(stats["covered_lines"] for stats in coverage_summary["key_modules"].values()) + instruction_stats["covered_lines"]
    
    coverage_summary["total_stats"] = {
        "analyzed_files": total_analyzed,
        "total_lines": total_lines,
        "covered_lines": total_covered,
        "overall_coverage": (total_covered / total_lines * 100) if total_lines > 0 else 0
    }
    
    # 显示总结
    print(f"\n" + "=" * 60)
    print(f"📊 Spike源码覆盖率总结")
    print(f"=" * 60)
    
    stats = coverage_summary["total_stats"]
    print(f"分析文件数: {stats['analyzed_files']}")
    print(f"总代码行数: {stats['total_lines']}")
    print(f"覆盖行数: {stats['covered_lines']}")
    print(f"总体覆盖率: {stats['overall_coverage']:.2f}%")
    
    print(f"\n🎯 关键模块覆盖率排名:")
    sorted_modules = sorted(
        coverage_summary["key_modules"].items(),
        key=lambda x: x[1]["coverage_percent"],
        reverse=True
    )
    
    for i, (module_name, stats) in enumerate(sorted_modules[:5], 1):
        if stats["total_lines"] > 0:
            print(f"  {i}. {module_name}: {stats['coverage_percent']:.1f}% ({stats['files']}个文件)")
    
    print(f"\n🔧 指令实现覆盖率: {instruction_stats['coverage_percent']:.1f}% (样本)")
    
    # 保存详细报告
    report_file = work_dir / "spike_coverage_analysis.json"
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(coverage_summary, f, indent=2, ensure_ascii=False, default=str)
    
    print(f"\n📄 详细报告已保存: {report_file}")
    
    return coverage_summary

def get_file_coverage(gcno_file: Path, coverage_dir: Path):
    """获取单个文件的覆盖率信息"""
    try:
        cmd = ["gcov", "-b", "-c", str(gcno_file)]
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=coverage_dir,
            timeout=30
        )
        
        if result.returncode == 0:
            # 解析gcov输出
            lines = result.stdout.strip().split('\n')
            for line in lines:
                if 'Lines executed:' in line:
                    # 例如: "Lines executed:85.71% of 7"
                    parts = line.split()
                    if len(parts) >= 4:
                        try:
                            percentage = float(parts[1].replace('%', ''))
                            total = int(parts[3])
                            covered = int(total * percentage / 100)
                            
                            return {
                                "file": gcno_file.name,
                                "coverage_percent": percentage,
                                "total_lines": total,
                                "covered_lines": covered
                            }
                        except (ValueError, IndexError):
                            pass
        
        return None
        
    except Exception as e:
        return None

def generate_html_report(coverage_summary):
    """生成HTML覆盖率报告"""
    
    work_dir = Path("spike_coverage_test").absolute()
    html_file = work_dir / "spike_coverage_analysis.html"
    
    html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Spike源码覆盖率分析报告</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background-color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1, h2, h3 {{ color: #333; }}
        .summary-card {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            margin: 20px 0;
        }}
        .summary-card .number {{
            font-size: 2em;
            font-weight: bold;
            margin: 10px 0;
        }}
        .module-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        .module-card {{
            border: 1px solid #ddd;
            border-radius: 8px;
            padding: 15px;
            background-color: #f9f9f9;
        }}
        .progress-bar {{
            width: 100%;
            height: 20px;
            background-color: #f0f0f0;
            border-radius: 10px;
            overflow: hidden;
            margin: 10px 0;
        }}
        .progress-fill {{
            height: 100%;
            background: linear-gradient(90deg, #4caf50, #8bc34a);
            transition: width 0.3s ease;
        }}
        .chart-container {{
            margin: 30px 0;
            height: 400px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🔍 Spike源码覆盖率分析报告</h1>
        
        <div class="summary-card">
            <h3>总体覆盖率</h3>
            <div class="number">{coverage_summary['total_stats']['overall_coverage']:.1f}%</div>
            <p>{coverage_summary['total_stats']['covered_lines']}/{coverage_summary['total_stats']['total_lines']} 行被覆盖</p>
        </div>
        
        <h2>📊 关键模块覆盖率</h2>
        <div class="module-grid">
    """
    
    # 添加模块卡片
    for module_name, stats in coverage_summary["key_modules"].items():
        if stats["total_lines"] > 0:
            html_content += f"""
            <div class="module-card">
                <h3>{module_name}</h3>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: {stats['coverage_percent']}%"></div>
                </div>
                <p><strong>{stats['coverage_percent']:.1f}%</strong> ({stats['covered_lines']}/{stats['total_lines']} 行)</p>
                <small>{stats['files']} 个文件</small>
            </div>
            """
    
    html_content += """
        </div>
        
        <h2>📈 模块覆盖率分布</h2>
        <div class="chart-container">
            <canvas id="moduleChart"></canvas>
        </div>
    """
    
    # 添加图表脚本
    module_names = []
    module_coverages = []
    for module_name, stats in coverage_summary["key_modules"].items():
        if stats["total_lines"] > 0:
            module_names.append(module_name)
            module_coverages.append(stats["coverage_percent"])
    
    html_content += f"""
        <script>
            const ctx = document.getElementById('moduleChart').getContext('2d');
            const chart = new Chart(ctx, {{
                type: 'bar',
                data: {{
                    labels: {module_names},
                    datasets: [{{
                        label: '覆盖率 (%)',
                        data: {module_coverages},
                        backgroundColor: '#4CAF50',
                        borderColor: '#45a049',
                        borderWidth: 1
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {{
                        y: {{
                            beginAtZero: true,
                            max: 100
                        }}
                    }},
                    plugins: {{
                        title: {{
                            display: true,
                            text: 'Spike关键模块覆盖率分布'
                        }}
                    }}
                }}
            }});
        </script>
    </div>
</body>
</html>
    """
    
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"📊 HTML报告已生成: {html_file}")
    return html_file

if __name__ == "__main__":
    coverage_summary = analyze_spike_coverage()
    generate_html_report(coverage_summary)
