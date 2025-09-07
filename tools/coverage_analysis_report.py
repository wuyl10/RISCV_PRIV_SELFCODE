#!/usr/bin/env python3
"""
Spike覆盖率分析报告生成器

生成详细的覆盖率分析报告，展示真实的覆盖率收集结果
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Set
from datetime import datetime

def analyze_coverage_data(json_file: str) -> Dict:
    """分析覆盖率数据文件"""
    
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    analysis = {
        "summary": {},
        "detailed_analysis": {},
        "recommendations": []
    }
    
    methods = data.get('collection_methods', {})
    
    # 分析指令轨迹数据
    if 'instruction_trace' in methods:
        trace_data = methods['instruction_trace']
        
        executed_instructions = trace_data.get('executed_instructions', [])
        executed_addresses = trace_data.get('executed_addresses', [])
        instruction_counts = trace_data.get('instruction_counts', {})
        
        analysis["summary"]["instruction_trace"] = {
            "unique_instructions": len(executed_instructions),
            "unique_addresses": len(executed_addresses),
            "total_instruction_executions": sum(instruction_counts.values()),
            "address_range": {
                "min": hex(min(executed_addresses)) if executed_addresses else "N/A",
                "max": hex(max(executed_addresses)) if executed_addresses else "N/A"
            }
        }
        
        # 分析指令类型分布
        instruction_categories = {
            "arithmetic": ["ADD", "SUB", "ADDI", "ADDW", "SUBW", "ADDIW"],
            "logical": ["AND", "OR", "XOR", "ANDI", "ORI", "XORI"],
            "memory": ["LW", "SW", "LD", "SD", "LB", "SB", "LH", "SH", "LBU", "LHU"],
            "branch": ["BEQ", "BNE", "BLT", "BGE", "BLTU", "BGEU", "J", "JAL", "JALR"],
            "csr": ["CSRR", "CSRW", "CSRR", "CSRC", "CSRS", "CSRWI", "CSRCI", "CSRSI"],
            "privilege": ["MRET", "SRET", "ECALL", "EBREAK", "WFI", "SFENCE"],
            "shift": ["SLL", "SRL", "SRA", "SLLI", "SRLI", "SRAI", "SLLIW", "SRLIW", "SRAIW"]
        }
        
        category_coverage = {}
        for category, instructions in instruction_categories.items():
            covered = sum(1 for instr in instructions if instr in executed_instructions)
            total = len(instructions)
            category_coverage[category] = {
                "covered": covered,
                "total": total,
                "percentage": (covered / total * 100) if total > 0 else 0
            }
        
        analysis["detailed_analysis"]["instruction_categories"] = category_coverage
    
    # 分析静态分析数据
    if 'static_analysis' in methods:
        static_data = methods['static_analysis']
        
        instructions_in_binary = static_data.get('instructions_in_binary', [])
        function_names = static_data.get('function_names', [])
        csr_instructions = static_data.get('csr_instructions', [])
        privilege_instructions = static_data.get('privilege_instructions', [])
        
        analysis["summary"]["static_analysis"] = {
            "total_instruction_types": len(instructions_in_binary),
            "total_functions": len(function_names),
            "csr_instruction_count": len(csr_instructions),
            "privilege_instruction_count": len(privilege_instructions)
        }
        
        # 分析函数类型
        function_categories = {
            "test": [f for f in function_names if 'test' in f.lower()],
            "setup": [f for f in function_names if any(word in f.lower() for word in ['setup', 'init', 'start'])],
            "handler": [f for f in function_names if any(word in f.lower() for word in ['handler', 'trap', 'interrupt'])],
            "utility": [f for f in function_names if any(word in f.lower() for word in ['util', 'helper', 'common'])]
        }
        
        analysis["detailed_analysis"]["function_categories"] = {
            category: len(functions) for category, functions in function_categories.items()
        }
    
    # 生成建议
    if 'instruction_trace' in methods and 'static_analysis' in methods:
        trace_instructions = set(methods['instruction_trace'].get('executed_instructions', []))
        static_instructions = set(methods['static_analysis'].get('instructions_in_binary', []))
        
        coverage_ratio = len(trace_instructions & static_instructions) / len(static_instructions) if static_instructions else 0
        
        analysis["summary"]["instruction_coverage_ratio"] = coverage_ratio
        
        if coverage_ratio < 0.5:
            analysis["recommendations"].append("指令覆盖率较低，建议增加更多测试用例")
        if len(trace_instructions) < 50:
            analysis["recommendations"].append("执行的指令类型较少，建议增加更复杂的测试场景")
        if coverage_ratio > 0.8:
            analysis["recommendations"].append("指令覆盖率良好，可以关注特定功能的深度测试")
    
    return analysis

def generate_html_report(analysis: Dict, output_file: str):
    """生成HTML格式的分析报告"""
    
    html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Spike覆盖率分析报告</title>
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
        h1, h2, h3 {{
            color: #333;
        }}
        .summary-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        .summary-card {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
        }}
        .summary-card h3 {{
            margin: 0 0 10px 0;
            color: white;
        }}
        .summary-card .number {{
            font-size: 2em;
            font-weight: bold;
            margin: 10px 0;
        }}
        .chart-container {{
            margin: 30px 0;
            height: 400px;
        }}
        .recommendations {{
            background-color: #e8f5e8;
            border-left: 4px solid #4caf50;
            padding: 15px;
            margin: 20px 0;
        }}
        .recommendations h3 {{
            color: #2e7d32;
            margin-top: 0;
        }}
        .recommendations ul {{
            margin: 0;
            padding-left: 20px;
        }}
        .data-table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        .data-table th, .data-table td {{
            border: 1px solid #ddd;
            padding: 12px;
            text-align: left;
        }}
        .data-table th {{
            background-color: #f2f2f2;
            font-weight: bold;
        }}
        .progress-bar {{
            width: 100%;
            height: 20px;
            background-color: #f0f0f0;
            border-radius: 10px;
            overflow: hidden;
        }}
        .progress-fill {{
            height: 100%;
            background: linear-gradient(90deg, #4caf50, #8bc34a);
            transition: width 0.3s ease;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🔍 Spike覆盖率分析报告</h1>
        <p><strong>生成时间:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        
        <h2>📊 总体摘要</h2>
        <div class="summary-grid">
"""
    
    # 添加摘要卡片
    summary = analysis.get('summary', {})
    
    if 'instruction_trace' in summary:
        trace_summary = summary['instruction_trace']
        html_content += f"""
            <div class="summary-card">
                <h3>指令执行轨迹</h3>
                <div class="number">{trace_summary.get('unique_instructions', 0)}</div>
                <p>不同指令类型</p>
                <small>{trace_summary.get('total_instruction_executions', 0)} 总执行次数</small>
            </div>
        """
    
    if 'static_analysis' in summary:
        static_summary = summary['static_analysis']
        html_content += f"""
            <div class="summary-card">
                <h3>静态分析</h3>
                <div class="number">{static_summary.get('total_functions', 0)}</div>
                <p>函数数量</p>
                <small>{static_summary.get('total_instruction_types', 0)} 指令类型</small>
            </div>
        """
    
    if 'instruction_coverage_ratio' in summary:
        coverage_ratio = summary['instruction_coverage_ratio']
        html_content += f"""
            <div class="summary-card">
                <h3>指令覆盖率</h3>
                <div class="number">{coverage_ratio:.1%}</div>
                <p>动态/静态比率</p>
                <small>执行覆盖程度</small>
            </div>
        """
    
    html_content += """
        </div>
        
        <h2>📈 指令类别覆盖率</h2>
        <div class="chart-container">
            <canvas id="categoryChart"></canvas>
        </div>
    """
    
    # 添加详细分析表格
    detailed = analysis.get('detailed_analysis', {})
    if 'instruction_categories' in detailed:
        html_content += """
        <h2>📋 指令类别详情</h2>
        <table class="data-table">
            <thead>
                <tr>
                    <th>指令类别</th>
                    <th>覆盖数量</th>
                    <th>总数量</th>
                    <th>覆盖率</th>
                    <th>进度条</th>
                </tr>
            </thead>
            <tbody>
        """
        
        for category, info in detailed['instruction_categories'].items():
            percentage = info['percentage']
            html_content += f"""
                <tr>
                    <td><strong>{category}</strong></td>
                    <td>{info['covered']}</td>
                    <td>{info['total']}</td>
                    <td>{percentage:.1f}%</td>
                    <td>
                        <div class="progress-bar">
                            <div class="progress-fill" style="width: {percentage}%"></div>
                        </div>
                    </td>
                </tr>
            """
        
        html_content += """
            </tbody>
        </table>
        """
    
    # 添加建议
    recommendations = analysis.get('recommendations', [])
    if recommendations:
        html_content += """
        <div class="recommendations">
            <h3>💡 优化建议</h3>
            <ul>
        """
        for rec in recommendations:
            html_content += f"<li>{rec}</li>"
        
        html_content += """
            </ul>
        </div>
        """
    
    # 添加图表脚本
    if 'instruction_categories' in detailed:
        categories = list(detailed['instruction_categories'].keys())
        percentages = [detailed['instruction_categories'][cat]['percentage'] for cat in categories]
        
        html_content += f"""
        <script>
            const ctx = document.getElementById('categoryChart').getContext('2d');
            const chart = new Chart(ctx, {{
                type: 'bar',
                data: {{
                    labels: {categories},
                    datasets: [{{
                        label: '覆盖率 (%)',
                        data: {percentages},
                        backgroundColor: [
                            '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0',
                            '#9966FF', '#FF9F40', '#C9CBCF', '#4BC0C0'
                        ],
                        borderColor: '#fff',
                        borderWidth: 2
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {{
                        y: {{
                            beginAtZero: true,
                            max: 100,
                            ticks: {{
                                callback: function(value) {{
                                    return value + '%';
                                }}
                            }}
                        }}
                    }},
                    plugins: {{
                        title: {{
                            display: true,
                            text: 'RISC-V指令类别覆盖率分布'
                        }},
                        legend: {{
                            display: false
                        }}
                    }}
                }}
            }});
        </script>
        """
    
    html_content += """
    </div>
</body>
</html>
    """
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_content)

def main():
    """主函数"""
    
    # 设置日志
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    
    # 分析覆盖率数据
    json_file = "spike_coverage_analysis.json"
    
    if not Path(json_file).exists():
        print(f"❌ 覆盖率数据文件不存在: {json_file}")
        print("请先运行: python3 practical_spike_coverage.py")
        return
    
    print("🔍 分析覆盖率数据...")
    analysis = analyze_coverage_data(json_file)
    
    # 生成HTML报告
    html_report = "spike_coverage_report.html"
    generate_html_report(analysis, html_report)
    
    print(f"📊 HTML报告已生成: {html_report}")
    
    # 生成文本摘要
    print("\n" + "="*60)
    print("📈 覆盖率分析摘要")
    print("="*60)
    
    summary = analysis.get('summary', {})
    
    if 'instruction_trace' in summary:
        trace = summary['instruction_trace']
        print(f"🎯 指令执行轨迹:")
        print(f"   不同指令类型: {trace.get('unique_instructions', 0)}")
        print(f"   执行地址数量: {trace.get('unique_addresses', 0)}")
        print(f"   总执行次数: {trace.get('total_instruction_executions', 0)}")
        print(f"   地址范围: {trace.get('address_range', {}).get('min', 'N/A')} ~ {trace.get('address_range', {}).get('max', 'N/A')}")
    
    if 'static_analysis' in summary:
        static = summary['static_analysis']
        print(f"\n🔬 静态分析:")
        print(f"   指令类型总数: {static.get('total_instruction_types', 0)}")
        print(f"   函数数量: {static.get('total_functions', 0)}")
        print(f"   CSR指令: {static.get('csr_instruction_count', 0)}")
        print(f"   特权指令: {static.get('privilege_instruction_count', 0)}")
    
    if 'instruction_coverage_ratio' in summary:
        ratio = summary['instruction_coverage_ratio']
        print(f"\n📊 指令覆盖率: {ratio:.1%}")
    
    # 显示类别覆盖率
    detailed = analysis.get('detailed_analysis', {})
    if 'instruction_categories' in detailed:
        print(f"\n📋 指令类别覆盖率:")
        for category, info in detailed['instruction_categories'].items():
            percentage = info['percentage']
            bar_length = int(percentage / 5)  # 20个字符为100%
            bar = "█" * bar_length + "░" * (20 - bar_length)
            print(f"   {category:12} [{bar}] {percentage:5.1f}% ({info['covered']}/{info['total']})")
    
    # 显示建议
    recommendations = analysis.get('recommendations', [])
    if recommendations:
        print(f"\n💡 优化建议:")
        for i, rec in enumerate(recommendations, 1):
            print(f"   {i}. {rec}")
    
    print(f"\n✅ 完整报告请查看: {html_report}")

if __name__ == "__main__":
    main()
