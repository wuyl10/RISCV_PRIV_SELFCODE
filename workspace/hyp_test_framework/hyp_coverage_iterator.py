#!/usr/bin/env python3
"""
HYP测试框架覆盖率迭代优化脚本
基于spike覆盖率分析结果，为AI测试用例生成具体的改进建议
"""

import os
import json

class HypTestCoverageIterator:
    def __init__(self):
        self.hyp_test_dir = "/nfs/home/wuyuanlong/priv_selfcode/tools/hyp_test_framework"
        self.spike_coverage_dir = "/nfs/home/wuyuanlong/priv_selfcode/tools/spike_coverage_test"
        self.optimization_plan = None
        
    def load_optimization_plan(self):
        """加载覆盖率优化计划"""
        plan_file = os.path.join(self.spike_coverage_dir, "ai_test_optimization_plan.json")
        try:
            with open(plan_file, 'r', encoding='utf-8') as f:
                self.optimization_plan = json.load(f)
            print(f"✅ 优化计划加载成功")
            return True
        except Exception as e:
            print(f"❌ 加载优化计划失败: {e}")
            return False
    
    def analyze_current_ai_tests(self):
        """分析当前AI测试文件的覆盖情况"""
        print("🔍 分析当前AI测试文件...")
        
        ai_test_files = [
            "ai_generated_tests.c",
            "ai_privileged_instruction_tests.c", 
            "ai_privileged_combinations.c",
            "ai_advanced_privilege_tests.c",
            "ai_error_condition_tests.c"
        ]
        
        current_analysis = {}
        
        for ai_file in ai_test_files:
            file_path = os.path.join(self.hyp_test_dir, ai_file)
            if os.path.exists(file_path):
                # 分析文件内容
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                line_count = len(content.split('\n'))
                function_count = content.count('void ai_test_')
                
                current_analysis[ai_file] = {
                    'lines': line_count,
                    'functions': function_count,
                    'exists': True
                }
                
                print(f"  📄 {ai_file}: {line_count} 行, {function_count} 个测试函数")
            else:
                current_analysis[ai_file] = {'exists': False}
                print(f"  ❌ {ai_file}: 文件不存在")
        
        return current_analysis
    
    def generate_iteration_plan(self):
        """生成迭代改进计划"""
        if not self.optimization_plan:
            return None
        
        print("\n🎯 生成HYP测试迭代改进计划...")
        
        current_status = self.optimization_plan["current_status"]
        
        # 当前覆盖率只有0.10%，需要大幅提升
        iteration_plan = {
            'iteration_1': {
                'goal': '基础覆盖率提升 (目标: 1-2%)',
                'duration': '1周',
                'priority': 'CRITICAL',
                'focus_areas': [
                    '扩展浮点运算测试覆盖',
                    '增加条件分支测试',
                    '覆盖基础指令异常路径',
                    '测试错误处理代码路径'
                ],
                'specific_actions': [
                    '在ai_advanced_privilege_tests.c中添加128位浮点边界测试',
                    '在ai_error_condition_tests.c中添加设备树(FDT)错误处理测试',
                    '在ai_privileged_instruction_tests.c中添加trap处理路径测试',
                    '新增内存分配器边界条件测试'
                ]
            },
            'iteration_2': {
                'goal': '深度覆盖率提升 (目标: 3-5%)',
                'duration': '1-2周',
                'priority': 'HIGH', 
                'focus_areas': [
                    '复杂指令组合测试',
                    '系统调用路径覆盖',
                    '中断和异常嵌套',
                    '内存管理深度测试'
                ],
                'specific_actions': [
                    '添加多级页表遍历测试',
                    '实现中断优先级和嵌套测试',
                    '测试CSR字段复杂交互',
                    '添加向量指令边界条件'
                ]
            },
            'iteration_3': {
                'goal': '全面覆盖率优化 (目标: 8-12%)',
                'duration': '2-3周',
                'priority': 'MEDIUM',
                'focus_areas': [
                    '性能计数器全覆盖',
                    '虚拟化扩展深度测试',
                    '调试接口完整测试',
                    '边界条件穷尽测试'
                ],
                'specific_actions': [
                    '实现完整的hypervisor扩展测试',
                    '添加调试模式状态机测试',
                    '测试所有CSR读写权限组合',
                    '实现压力测试和竞态条件测试'
                ]
            }
        }
        
        return iteration_plan
    
    def create_specific_test_templates(self):
        """创建具体的测试模板"""
        print("\n📝 创建具体测试模板...")
        
        # 基于覆盖率分析，创建针对性的测试模板
        templates = {
            'float128_boundary_tests': '''
// 128位浮点边界条件测试 - 基于s_subMagsF128.c.gcov未覆盖分析
void ai_test_float128_boundary_conditions() {
    TEST_START();
    
    // 测试指数差异的边界条件 (覆盖expDiff分支)
    // 对应未覆盖行: if ( 0 < expDiff ) goto expABigger;
    
    // 测试特殊指数值 (覆盖expA == 0x7FFF分支)
    // 对应未覆盖行: if ( expA == 0x7FFF ) {
    
    // 测试NaN传播路径
    // 对应未覆盖行: if ( sigA.v64 | sigA.v0 | sigB.v64 | sigB.v0 ) goto propagateNaN;
    
    TEST_END();
}
''',
            'fdt_error_handling_tests': '''
// 设备树错误处理测试 - 基于fdt_wip.c.gcov未覆盖分析  
void ai_test_fdt_error_conditions() {
    TEST_START();
    
    // 测试空指针检查 (覆盖propval检查)
    // 对应未覆盖行: if (!propval)
    
    // 测试长度边界检查 (覆盖proplen验证)
    // 对应未覆盖行: if (proplen < (len + idx))
    
    // 测试返回值路径
    // 对应未覆盖行: return proplen;
    
    TEST_END();
}
''',
            'trap_handling_tests': '''
// 陷阱处理虚函数测试 - 基于trap.h.gcov未覆盖分析
void ai_test_trap_virtual_functions() {
    TEST_START();
    
    // 测试has_gva()默认实现
    // 对应未覆盖行: virtual bool has_gva() { return false; }
    
    // 测试has_tval()默认实现  
    // 对应未覆盖行: virtual bool has_tval() { return false; }
    
    // 测试get_tval()默认实现
    // 对应未覆盖行: virtual reg_t get_tval() { return 0; }
    
    TEST_END();
}
''',
            'memory_allocator_tests': '''
// 内存分配器边界测试 - 基于new_allocator.h.gcov未覆盖分析
void ai_test_memory_allocator_boundaries() {
    TEST_START();
    
    // 测试分配大小检查 (覆盖__n > _M_max_size()分支)
    // 对应未覆盖行: if (__builtin_expect(__n > this->_M_max_size(), false))
    
    // 测试溢出检查 (覆盖大小溢出检测)
    // 对应未覆盖行: if (__n > (std::size_t(-1) / sizeof(_Tp)))
    
    // 测试实际分配路径
    // 对应未覆盖行: return static_cast<_Tp*>(::operator new(__n * sizeof(_Tp)));
    
    TEST_END();
}
'''
        }
        
        return templates
    
    def generate_iteration_script(self):
        """生成迭代执行脚本"""
        script_content = '''#!/bin/bash
# HYP测试覆盖率迭代优化脚本

echo "🚀 HYP测试覆盖率迭代优化"
echo "=========================="

HYPS_DIR="/nfs/home/wuyuanlong/priv_selfcode/tools/hyp_test_framework"
TOOLS_DIR="/nfs/home/wuyuanlong/priv_selfcode/tools"

cd $HYPS_DIR

# 第一轮迭代 - 基础覆盖率提升
echo "📈 第一轮迭代: 基础覆盖率提升"
echo "目标: 将覆盖率从0.10%提升到1-2%"
echo

# 1. 编译当前AI测试
echo "🔧 编译当前AI测试..."
make clean PLAT=spike
make PLAT=spike

if [ $? -eq 0 ]; then
    echo "✅ 编译成功"
else
    echo "❌ 编译失败"
    exit 1
fi

# 2. 运行测试并生成覆盖率基线
echo "📊 运行测试并建立覆盖率基线..."
spike build/spike/rvh_test.elf

# 3. 分析覆盖率
echo "🔍 分析覆盖率数据..."
cd /nfs/home/wuyuanlong/priv_selfcode/tools/spike_coverage_test
python3 ../line_coverage_bug_detector.py --snapshot "iteration_1_baseline"

# 4. 显示当前状态
echo "📋 当前覆盖率状态:"
python3 ai_test_coverage_optimizer.py | grep "整体覆盖率\|高风险未覆盖"

echo
echo "💡 下一步行动建议:"
echo "1. 在ai_advanced_privilege_tests.c中添加128位浮点测试"
echo "2. 在ai_error_condition_tests.c中添加设备树错误处理" 
echo "3. 在ai_privileged_instruction_tests.c中添加陷阱处理测试"
echo "4. 添加内存分配器边界条件测试"
echo
echo "📝 执行命令:"
echo "   # 添加新测试后重新编译运行"
echo "   make clean PLAT=spike && make PLAT=spike"
echo "   spike build/spike/rvh_test.elf"
echo "   python3 ../line_coverage_bug_detector.py --incremental 'iteration_1_enhanced'"
'''
        
        with open(os.path.join(self.hyp_test_dir, "coverage_iteration.sh"), 'w') as f:
            f.write(script_content)
        
        os.chmod(os.path.join(self.hyp_test_dir, "coverage_iteration.sh"), 0o755)
        
        print("✅ 迭代脚本已创建: coverage_iteration.sh")
    
    def print_iteration_summary(self, iteration_plan):
        """打印迭代计划摘要"""
        print("\n" + "="*70)
        print("🎯 HYP测试覆盖率迭代优化摘要")
        print("="*70)
        
        current_status = self.optimization_plan["current_status"]
        print(f"\n📊 当前状态:")
        print(f"   Spike覆盖率: {current_status['coverage_percentage']}%")
        print(f"   高风险未覆盖: {current_status['high_risk_uncovered']:,} 行")
        
        print(f"\n🚀 迭代计划:")
        for iteration_name, iteration_info in iteration_plan.items():
            iteration_display = iteration_name.replace('_', ' ').title()
            print(f"\n   📅 {iteration_display}:")
            print(f"      目标: {iteration_info['goal']}")
            print(f"      时间: {iteration_info['duration']}")
            print(f"      优先级: {iteration_info['priority']}")
            
            print(f"      关键行动:")
            for action in iteration_info['specific_actions'][:2]:
                print(f"        🎯 {action}")
        
        print(f"\n💡 立即执行步骤:")
        print(f"   1. cd /nfs/home/wuyuanlong/priv_selfcode/tools/hyp_test_framework")
        print(f"   2. ./coverage_iteration.sh")
        print(f"   3. 基于分析结果添加新测试用例")
        print(f"   4. 重新运行测试并比较覆盖率改善")
    
    def run_iteration_analysis(self):
        """运行完整的迭代分析"""
        print("🚀 启动HYP测试覆盖率迭代分析")
        print("="*70)
        
        # 1. 加载优化计划
        if not self.load_optimization_plan():
            return None
        
        # 2. 分析当前AI测试
        current_analysis = self.analyze_current_ai_tests()
        
        # 3. 生成迭代计划
        iteration_plan = self.generate_iteration_plan()
        
        # 4. 创建测试模板
        templates = self.create_specific_test_templates()
        
        # 5. 生成迭代脚本
        self.generate_iteration_script()
        
        # 6. 打印摘要
        self.print_iteration_summary(iteration_plan)
        
        return {
            'current_analysis': current_analysis,
            'iteration_plan': iteration_plan,
            'templates': templates
        }

if __name__ == "__main__":
    iterator = HypTestCoverageIterator()
    iterator.run_iteration_analysis()
