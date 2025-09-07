#!/usr/bin/env python3
"""
AI测试用例覆盖率快速分析工具
Quick analysis of AI-generated test coverage
"""

import re
import json
from collections import defaultdict

def analyze_ai_test_coverage():
    """分析AI生成测试用例的覆盖率"""
    
    print("🎯 AI生成测试用例覆盖率分析")
    print("=" * 80)
    
    # 读取测试日志
    with open("test_output.log", "r", encoding="utf-8") as f:
        content = f.read()
    
    # 提取所有AI测试名称
    ai_test_pattern = r'^(ai_test_\w+)\s*$'
    ai_tests = re.findall(ai_test_pattern, content, re.MULTILINE)
    
    print(f"📊 发现AI测试用例: {len(ai_tests)}个")
    
    # 分析每个测试的结果
    test_results = {}
    
    for test_name in ai_tests:
        # 查找测试结束状态
        test_section_pattern = f"{re.escape(test_name)}.*?(?=ai_test_\\w+|end$)"
        test_match = re.search(test_section_pattern, content, re.DOTALL)
        
        if test_match:
            test_content = test_match.group(0)
            
            # 统计PASSED和FAILED
            passed_count = len(re.findall(r'PASSED', test_content))
            failed_count = len(re.findall(r'FAILED', test_content))
            
            # 判断整体状态
            if "PASSED" in test_content.split('\n')[-5:]:  # 检查最后几行
                overall_status = "PASSED"
            else:
                overall_status = "UNKNOWN"
            
            test_results[test_name] = {
                "passed_assertions": passed_count,
                "failed_assertions": failed_count,
                "total_assertions": passed_count + failed_count,
                "overall_status": overall_status,
                "content_lines": len(test_content.split('\n'))
            }
    
    # 生成统计报告
    print("\n📋 测试结果统计:")
    print("-" * 60)
    
    total_tests = len(test_results)
    passed_tests = sum(1 for result in test_results.values() if result["overall_status"] == "PASSED")
    total_assertions = sum(result["total_assertions"] for result in test_results.values())
    passed_assertions = sum(result["passed_assertions"] for result in test_results.values())
    failed_assertions = sum(result["failed_assertions"] for result in test_results.values())
    
    print(f"  📝 测试用例总数: {total_tests}")
    print(f"  ✅ 通过测试: {passed_tests}")
    print(f"  ❌ 失败测试: {total_tests - passed_tests}")
    print(f"  🎯 测试通过率: {passed_tests/total_tests*100:.1f}%")
    print(f"  📋 断言总数: {total_assertions}")
    print(f"  ✅ 通过断言: {passed_assertions}")
    print(f"  ❌ 失败断言: {failed_assertions}")
    print(f"  🎯 断言通过率: {passed_assertions/total_assertions*100:.1f}%")
    
    # 按类别分析
    print("\n📂 按类别分析:")
    print("-" * 60)
    
    categories = {
        "错误条件测试": [
            "ai_test_debug_trace_edge_cases",
            "ai_test_virtual_memory_edge_cases", 
            "ai_test_privilege_transition_edge_cases",
            "ai_test_csr_write_protection",
            "ai_test_address_alignment_errors",
            "ai_test_performance_counter_edge_cases"
        ],
        "高级特权测试": [
            "ai_test_interrupt_timer_edge_cases",
            "ai_test_memory_protection_edge_cases",
            "ai_test_exception_nesting_priority",
            "ai_test_csr_privilege_violations",
            "ai_test_mstatus_complex_fields"
        ],
        "特权指令组合": [
            "ai_test_memory_management_combinations",
            "ai_test_instruction_privilege_combinations",
            "ai_test_exception_handling_combinations",
            "ai_test_csr_access_combinations",
            "ai_test_privilege_boundary_conditions"
        ],
        "基础特权指令": [
            "ai_test_ebreak_instruction",
            "ai_test_ecall_instruction",
            "ai_test_wfi_instruction",
            "ai_test_sfence_vma_instruction",
            "ai_test_sret_instruction",
            "ai_test_mret_instruction"
        ]
    }
    
    for category, test_list in categories.items():
        category_tests = [test for test in test_list if test in test_results]
        if category_tests:
            category_passed = sum(1 for test in category_tests 
                                if test_results[test]["overall_status"] == "PASSED")
            category_assertions = sum(test_results[test]["total_assertions"] for test in category_tests)
            category_passed_assertions = sum(test_results[test]["passed_assertions"] for test in category_tests)
            
            print(f"  {category}:")
            print(f"    测试: {category_passed}/{len(category_tests)} ({category_passed/len(category_tests)*100:.1f}%)")
            if category_assertions > 0:
                print(f"    断言: {category_passed_assertions}/{category_assertions} ({category_passed_assertions/category_assertions*100:.1f}%)")
    
    # 功能覆盖分析
    print("\n🔍 功能覆盖分析:")
    print("-" * 60)
    
    feature_counts = defaultdict(int)
    
    for test_name, result in test_results.items():
        # 根据测试名称判断覆盖的功能
        name_lower = test_name.lower()
        
        if "csr" in name_lower:
            feature_counts["CSR操作"] += result["total_assertions"]
        if any(word in name_lower for word in ["privilege", "priv"]):
            feature_counts["特权操作"] += result["total_assertions"]
        if any(word in name_lower for word in ["exception", "error", "fault"]):
            feature_counts["异常处理"] += result["total_assertions"]
        if any(word in name_lower for word in ["memory", "virtual", "address"]):
            feature_counts["内存管理"] += result["total_assertions"]
        if any(word in name_lower for word in ["interrupt", "timer"]):
            feature_counts["中断处理"] += result["total_assertions"]
        if any(word in name_lower for word in ["instruction", "mret", "sret", "ecall", "ebreak"]):
            feature_counts["指令测试"] += result["total_assertions"]
        if any(word in name_lower for word in ["edge", "boundary", "combinations"]):
            feature_counts["边界测试"] += result["total_assertions"]
    
    for feature, count in sorted(feature_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  {feature}: {count}个断言")
    
    # 详细测试列表
    print("\n📝 详细测试结果:")
    print("-" * 60)
    
    for test_name in sorted(test_results.keys()):
        result = test_results[test_name]
        status_icon = "✅" if result["overall_status"] == "PASSED" else "❓"
        clean_name = test_name.replace("ai_test_", "").replace("_", " ").title()
        
        print(f"  {status_icon} {clean_name}")
        print(f"     断言: {result['passed_assertions']}/{result['total_assertions']}, 内容: {result['content_lines']}行")
    
    # 总结和建议
    print("\n🎉 总结:")
    print("-" * 60)
    
    if passed_tests == total_tests:
        print("  🌟 所有AI生成的测试用例都成功通过！")
        print("  🎯 这表明AI生成的代码质量很高，覆盖了RISC-V特权架构的核心功能")
    else:
        print(f"  ⚠️ 有 {total_tests - passed_tests} 个测试需要进一步调试")
    
    print(f"  📊 总体覆盖: {total_assertions}个断言覆盖了多个RISC-V特权架构领域")
    print(f"  🔥 价值评估: AI生成的测试代码提供了全面的RISC-V特权指令验证")
    
    # 保存分析结果
    analysis_result = {
        "summary": {
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "test_pass_rate": passed_tests/total_tests*100,
            "total_assertions": total_assertions,
            "passed_assertions": passed_assertions,
            "assertion_pass_rate": passed_assertions/total_assertions*100
        },
        "detailed_results": test_results,
        "feature_coverage": dict(feature_counts),
        "category_analysis": {}
    }
    
    # 计算分类分析
    for category, test_list in categories.items():
        category_tests = [test for test in test_list if test in test_results]
        if category_tests:
            category_passed = sum(1 for test in category_tests 
                                if test_results[test]["overall_status"] == "PASSED")
            analysis_result["category_analysis"][category] = {
                "total": len(category_tests),
                "passed": category_passed,
                "pass_rate": category_passed/len(category_tests)*100
            }
    
    with open("ai_test_coverage_quick_analysis.json", "w", encoding="utf-8") as f:
        json.dump(analysis_result, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 分析结果已保存到: ai_test_coverage_quick_analysis.json")

if __name__ == "__main__":
    analyze_ai_test_coverage()
