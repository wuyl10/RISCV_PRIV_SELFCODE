#!/usr/bin/env python3
"""
简化版AI测试覆盖率分析器 - 调试版本
"""

import re
import json
import numpy as np
from pathlib import Path

def analyze_ai_tests():
    """分析AI测试覆盖率"""
    print("🎯 AI测试用例覆盖率分析")
    print("="*60)
    
    framework_dir = Path("/nfs/home/wuyuanlong/priv_selfcode/tools/hyp_test_framework")
    log_file = framework_dir / "test_output.log"
    
    if not log_file.exists():
        print(f"❌ 日志文件不存在: {log_file}")
        return
    
    print(f"📁 读取日志文件: {log_file}")
    
    # AI测试列表
    ai_tests = [
        "ai_generated_tests",
        "ai_privileged_instruction_tests", 
        "ai_privileged_combinations",
        "ai_advanced_privilege_tests",
        "ai_error_condition_tests"
    ]
    
    # 读取日志
    with open(log_file, 'r') as f:
        content = f.read()
    
    print(f"📊 日志文件大小: {len(content)} 字符")
    
    results = {}
    
    # 分析每个AI测试
    for test_name in ai_tests:
        print(f"\n🔍 分析 {test_name}...")
        
        # 查找测试相关内容
        patterns = [
            f"Running {test_name}",
            f"{test_name} test",
            f"Starting {test_name}",
            test_name
        ]
        
        found_content = []
        for pattern in patterns:
            matches = re.findall(f".*{pattern}.*", content, re.IGNORECASE)
            found_content.extend(matches)
        
        if found_content:
            print(f"  ✅ 找到 {len(found_content)} 个相关行")
            
            # 统计覆盖特征
            all_text = " ".join(found_content)
            features = {
                'total_lines': len(found_content),
                'privilege_keywords': len(re.findall(r'privilege|mret|sret|wfi', all_text, re.IGNORECASE)),
                'csr_keywords': len(re.findall(r'csr|mstatus|sstatus', all_text, re.IGNORECASE)),
                'exception_keywords': len(re.findall(r'exception|trap|fault', all_text, re.IGNORECASE)),
                'memory_keywords': len(re.findall(r'memory|load|store|page', all_text, re.IGNORECASE)),
                'test_keywords': len(re.findall(r'test|check|verify', all_text, re.IGNORECASE)),
            }
            
            results[test_name] = features
            
            print(f"    📊 特征统计:")
            for key, value in features.items():
                print(f"      {key}: {value}")
        else:
            print(f"  ❌ 未找到相关内容")
    
    # 简单的异常检测模拟
    if len(results) >= 2:
        print(f"\n🌲 简单异常检测分析:")
        
        # 计算每个测试的总分
        test_scores = {}
        for test_name, features in results.items():
            score = sum(features.values())
            test_scores[test_name] = score
        
        # 找出异常值
        scores = list(test_scores.values())
        mean_score = np.mean(scores)
        std_score = np.std(scores)
        
        print(f"  📈 平均分数: {mean_score:.1f}")
        print(f"  📊 标准差: {std_score:.1f}")
        
        high_value_tests = []
        for test_name, score in test_scores.items():
            if score > mean_score + 0.5 * std_score:
                high_value_tests.append(test_name)
                print(f"  🎯 高价值测试: {test_name} (分数: {score})")
            else:
                print(f"  📝 常规测试: {test_name} (分数: {score})")
        
        print(f"\n💡 总结:")
        print(f"  📊 分析成功: {len(results)}/{len(ai_tests)} 个测试")
        print(f"  🎯 高价值测试: {len(high_value_tests)} 个")
        if high_value_tests:
            print(f"  🏆 推荐优先使用: {', '.join(high_value_tests)}")
    
    # 保存结果
    output_file = framework_dir / "ai_test_simple_analysis.json"
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n💾 结果已保存到: {output_file}")

if __name__ == "__main__":
    analyze_ai_tests()
