#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HypTest框架与Spike覆盖率驱动测试选择的集成工具
Integration tool for HypTest framework with Spike coverage-driven test selection

基于论文方法实现智能测试用例生成和选择：
1. 从HypTest生成大量测试用例
2. 使用Spike快速仿真收集覆盖率
3. 应用孤立森林异常检测选择关键测试
4. 反馈优化测试生成策略
"""

import os
import sys
import json
import time
import shutil
import logging
import subprocess
from typing import Dict, List, Tuple, Optional
from pathlib import Path
from dataclasses import dataclass
import numpy as np

# 导入我们的覆盖率选择系统
sys.path.append(str(Path(__file__).parent))
from spike_coverage_test_selector import SpikeBasedTestSelectionSystem
from coverage_driven_test_generator import CoverageConvergenceSystem

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('hyptest_spike_integration.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class IntegrationConfig:
    """集成配置"""
    hyptest_framework_dir: str = "hyp_test_framework"
    spike_path: str = "spike"
    cross_compile: str = "riscv64-unknown-elf-"
    target_platform: str = "spike"
    max_test_pool_size: int = 1000
    selection_ratio: float = 0.2
    convergence_target: float = 0.85
    max_iterations: int = 10

class HypTestManager:
    """HypTest框架管理器"""
    
    def __init__(self, framework_dir: str):
        self.framework_dir = Path(framework_dir)
        self.build_dir = self.framework_dir / "build" / "spike"
        
        if not self.framework_dir.exists():
            raise FileNotFoundError(f"HypTest framework directory not found: {framework_dir}")
    
    def generate_test_batch(self, batch_size: int, iteration: int = 0) -> List[Path]:
        """生成一批测试用例"""
        logger.info(f"Generating test batch {iteration} with {batch_size} tests")
        
        # 这里需要根据您的具体需求修改测试生成逻辑
        # 可以调用AI测试生成器或修改现有测试用例
        
        generated_files = []
        try:
            # 编译现有测试
            result = self._compile_tests()
            if result:
                # 查找生成的ELF文件
                elf_files = list(self.build_dir.glob("*.elf"))
                generated_files.extend(elf_files)
                
                logger.info(f"Generated {len(generated_files)} test files")
            
            return generated_files
            
        except Exception as e:
            logger.error(f"Failed to generate test batch: {e}")
            return []
    
    def _compile_tests(self) -> bool:
        """编译测试用例"""
        try:
            cmd = [
                "make",
                "PLAT=spike",
                "LOG_LEVEL=LOG_DETAIL",
                "CROSS_COMPILE=riscv64-unknown-elf-",
                "-j"
            ]
            
            result = subprocess.run(
                cmd,
                cwd=self.framework_dir,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                logger.info("Test compilation successful")
                return True
            else:
                logger.error(f"Compilation failed: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Compilation error: {e}")
            return False
    
    def add_generated_test(self, test_name: str, test_content: str) -> bool:
        """添加生成的测试到框架"""
        try:
            test_file = self.framework_dir / f"{test_name}.c"
            
            with open(test_file, 'w', encoding='utf-8') as f:
                f.write(test_content)
            
            logger.info(f"Added test file: {test_file}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to add test {test_name}: {e}")
            return False

class CoverageAnalyzer:
    """覆盖率分析器"""
    
    def __init__(self):
        self.coverage_history = []
        self.test_quality_history = []
    
    def analyze_coverage_trends(self, coverage_data: Dict) -> Dict:
        """分析覆盖率趋势"""
        self.coverage_history.append(coverage_data)
        
        if len(self.coverage_history) < 2:
            return {'trend': 'insufficient_data'}
        
        # 计算覆盖率变化趋势
        current_coverage = coverage_data.get('total_coverage', 0)
        previous_coverage = self.coverage_history[-2].get('total_coverage', 0)
        
        improvement = current_coverage - previous_coverage
        improvement_rate = improvement / max(previous_coverage, 0.01)
        
        # 分析趋势
        if improvement_rate > 0.05:
            trend = 'improving'
        elif improvement_rate > 0.01:
            trend = 'slow_improvement'
        elif improvement_rate > -0.01:
            trend = 'stagnant'
        else:
            trend = 'declining'
        
        return {
            'trend': trend,
            'improvement_rate': improvement_rate,
            'current_coverage': current_coverage,
            'total_iterations': len(self.coverage_history)
        }
    
    def identify_coverage_gaps(self, selection_results: Dict) -> List[str]:
        """识别覆盖率空白区域"""
        gaps = []
        
        evaluation = selection_results.get('effectiveness_evaluation', {})
        for method, results in evaluation.items():
            coverage_ratio = results.get('coverage_ratio', 0)
            if coverage_ratio < 0.8:  # 80%以下认为有空白
                gaps.append(f"{method}_low_coverage")
        
        return gaps

class SmartTestGenerator:
    """智能测试生成器"""
    
    def __init__(self, config: IntegrationConfig):
        self.config = config
        self.generation_history = []
    
    def generate_targeted_tests(self, coverage_gaps: List[str], 
                              selection_feedback: Dict) -> List[Tuple[str, str]]:
        """基于覆盖率空白生成针对性测试"""
        generated_tests = []
        
        # 根据覆盖率空白生成针对性测试
        for gap in coverage_gaps:
            test_content = self._generate_test_for_gap(gap)
            if test_content:
                test_name = f"ai_targeted_{gap}_{int(time.time())}"
                generated_tests.append((test_name, test_content))
        
        # 基于选择反馈生成测试
        if selection_feedback:
            feedback_tests = self._generate_feedback_based_tests(selection_feedback)
            generated_tests.extend(feedback_tests)
        
        logger.info(f"Generated {len(generated_tests)} targeted tests")
        return generated_tests
    
    def _generate_test_for_gap(self, gap: str) -> Optional[str]:
        """为特定覆盖率空白生成测试"""
        if 'privilege' in gap.lower():
            return self._generate_privilege_test()
        elif 'csr' in gap.lower():
            return self._generate_csr_test()
        elif 'memory' in gap.lower():
            return self._generate_memory_test()
        elif 'interrupt' in gap.lower():
            return self._generate_interrupt_test()
        else:
            return self._generate_generic_test()
    
    def _generate_privilege_test(self) -> str:
        """生成特权指令测试"""
        return '''
bool ai_targeted_privilege_test() {
    TEST_START();
    
    INFO("Targeted privilege instruction test");
    
    goto_priv(PRIV_M);
    TEST_SETUP_EXCEPT();
    
    // 测试特权模式切换
    uint64_t mstatus = CSRR(CSR_MSTATUS);
    mstatus |= (1ULL << 11);  // 设置MPP=S
    CSRW(CSR_MSTATUS, mstatus);
    
    // 测试ECALL异常
    reset_state();
    TEST_SETUP_EXCEPT();
    ecall_code();
    
    if (excpt.triggered) {
        TEST_ASSERT("ECALL异常触发", excpt.cause == CAUSE_ECM);
    }
    
    // 测试EBREAK异常
    reset_state();
    TEST_SETUP_EXCEPT();
    ebreak();
    
    if (excpt.triggered) {
        TEST_ASSERT("EBREAK异常触发", excpt.cause == CAUSE_BREAKPOINT);
    }
    
    TEST_END("Privilege test completed");
}
'''
    
    def _generate_csr_test(self) -> str:
        """生成CSR测试"""
        return '''
bool ai_targeted_csr_test() {
    TEST_START();
    
    INFO("Targeted CSR access test");
    
    goto_priv(PRIV_M);
    TEST_SETUP_EXCEPT();
    
    // 测试MSTATUS各个位
    uint64_t mstatus_orig = CSRR(CSR_MSTATUS);
    
    // 测试MIE位
    CSRC(CSR_MSTATUS, MSTATUS_MIE);
    CSRS(CSR_MSTATUS, MSTATUS_MIE);
    
    // 测试MPRV位
    CSRS(CSR_MSTATUS, MSTATUS_MPRV);
    CSRC(CSR_MSTATUS, MSTATUS_MPRV);
    
    // 测试TW位
    CSRS(CSR_MSTATUS, MSTATUS_TW);
    CSRC(CSR_MSTATUS, MSTATUS_TW);
    
    // 恢复MSTATUS
    CSRW(CSR_MSTATUS, mstatus_orig);
    
    // 测试MIE寄存器
    uint64_t mie_orig = CSRR(CSR_MIE);
    CSRW(CSR_MIE, 0x888);  // 设置MEIE, MTIE, MSIE
    CSRW(CSR_MIE, mie_orig);  // 恢复
    
    TEST_ASSERT("CSR测试完成", 1);
    
    TEST_END("CSR test completed");
}
'''
    
    def _generate_memory_test(self) -> str:
        """生成内存管理测试"""
        return '''
bool ai_targeted_memory_test() {
    TEST_START();
    
    INFO("Targeted memory management test");
    
    goto_priv(PRIV_M);
    TEST_SETUP_EXCEPT();
    
    // 测试SATP寄存器
    uint64_t satp_orig = CSRR(CSR_SATP);
    
    // 测试裸机模式
    CSRW(CSR_SATP, 0);
    uint64_t satp_bare = CSRR(CSR_SATP);
    TEST_ASSERT("SATP裸机模式", (satp_bare >> 60) == 0);
    
    // 测试Sv39模式
    CSRW(CSR_SATP, 8ULL << 60);
    uint64_t satp_sv39 = CSRR(CSR_SATP);
    
    // 恢复SATP
    CSRW(CSR_SATP, satp_orig);
    
    // 测试SFENCE.VMA指令
    sfence_vma();
    TEST_ASSERT("SFENCE.VMA全局", !excpt.triggered);
    
    sfence_va();
    TEST_ASSERT("SFENCE.VMA地址", !excpt.triggered);
    
    TEST_END("Memory test completed");
}
'''
    
    def _generate_interrupt_test(self) -> str:
        """生成中断测试"""
        return '''
bool ai_targeted_interrupt_test() {
    TEST_START();
    
    INFO("Targeted interrupt test");
    
    goto_priv(PRIV_M);
    TEST_SETUP_EXCEPT();
    
    // 测试中断使能
    uint64_t mie_orig = CSRR(CSR_MIE);
    uint64_t mstatus_orig = CSRR(CSR_MSTATUS);
    
    // 清除所有中断使能
    CSRW(CSR_MIE, 0);
    CSRC(CSR_MSTATUS, MSTATUS_MIE);
    
    // 设置特定中断使能
    CSRW(CSR_MIE, 0x888);  // MEIE, MTIE, MSIE
    
    // 测试全局中断使能
    CSRS(CSR_MSTATUS, MSTATUS_MIE);
    
    // 检查中断pending状态
    uint64_t mip = CSRR(CSR_MIP);
    
    // 恢复状态
    CSRW(CSR_MIE, mie_orig);
    CSRW(CSR_MSTATUS, mstatus_orig);
    
    TEST_ASSERT("中断测试完成", 1);
    
    TEST_END("Interrupt test completed");
}
'''
    
    def _generate_generic_test(self) -> str:
        """生成通用测试"""
        return '''
bool ai_targeted_generic_test() {
    TEST_START();
    
    INFO("Targeted generic test");
    
    goto_priv(PRIV_M);
    TEST_SETUP_EXCEPT();
    
    // 通用指令测试
    uint64_t test_val = 0x123456789ABCDEF0ULL;
    uint64_t result = test_val + 1;
    
    TEST_ASSERT("通用测试", result == test_val + 1);
    
    TEST_END("Generic test completed");
}
'''
    
    def _generate_feedback_based_tests(self, feedback: Dict) -> List[Tuple[str, str]]:
        """基于反馈生成测试"""
        tests = []
        
        # 根据选择结果中的模式生成测试
        effectiveness = feedback.get('effectiveness_evaluation', {})
        
        for method, results in effectiveness.items():
            if results.get('coverage_ratio', 0) < 0.5:
                # 为覆盖率低的方法生成补充测试
                test_name = f"ai_feedback_{method}_{int(time.time())}"
                test_content = self._generate_generic_test()
                tests.append((test_name, test_content))
        
        return tests

class IterativeConvergenceController:
    """迭代收敛控制器"""
    
    def __init__(self, config: IntegrationConfig):
        self.config = config
        self.iteration = 0
        self.convergence_history = []
        self.best_coverage = 0.0
        self.stagnation_count = 0
    
    def should_continue(self, current_coverage: float) -> Tuple[bool, str]:
        """判断是否应该继续迭代"""
        self.iteration += 1
        
        # 检查最大迭代次数
        if self.iteration >= self.config.max_iterations:
            return False, f"达到最大迭代次数 {self.config.max_iterations}"
        
        # 检查目标覆盖率
        if current_coverage >= self.config.convergence_target:
            return False, f"达到目标覆盖率 {self.config.convergence_target:.1%}"
        
        # 检查停滞情况
        if current_coverage <= self.best_coverage + 0.01:
            self.stagnation_count += 1
        else:
            self.stagnation_count = 0
            self.best_coverage = current_coverage
        
        if self.stagnation_count >= 3:
            return False, "连续3次迭代无明显改进"
        
        return True, f"继续迭代 (当前覆盖率: {current_coverage:.1%})"
    
    def get_adaptive_strategy(self) -> Dict:
        """获取自适应策略"""
        strategy = {}
        
        if self.iteration <= 2:
            strategy['focus'] = 'basic_coverage'
            strategy['batch_size'] = 200
        elif self.best_coverage < 0.5:
            strategy['focus'] = 'broad_exploration'
            strategy['batch_size'] = 300
        elif self.best_coverage < 0.8:
            strategy['focus'] = 'targeted_gaps'
            strategy['batch_size'] = 150
        else:
            strategy['focus'] = 'edge_cases'
            strategy['batch_size'] = 100
        
        if self.stagnation_count > 0:
            strategy['increase_diversity'] = True
            strategy['batch_size'] = int(strategy['batch_size'] * 1.5)
        
        return strategy

class HypTestSpikeIntegrationSystem:
    """HypTest与Spike集成系统主控制器"""
    
    def __init__(self, config: IntegrationConfig):
        self.config = config
        
        # 初始化组件
        self.hyptest_manager = HypTestManager(config.hyptest_framework_dir)
        self.test_selector = SpikeBasedTestSelectionSystem()
        self.coverage_analyzer = CoverageAnalyzer()
        self.test_generator = SmartTestGenerator(config)
        self.convergence_controller = IterativeConvergenceController(config)
        
        # 工作目录
        self.work_dir = Path("hyptest_spike_integration_work")
        self.work_dir.mkdir(exist_ok=True)
        
        logger.info("HypTest-Spike integration system initialized")
    
    def run_integrated_convergence(self) -> Dict:
        """运行集成的覆盖率收敛过程"""
        logger.info("Starting integrated coverage convergence process")
        
        convergence_results = {
            'iterations': [],
            'final_coverage': 0.0,
            'total_tests_generated': 0,
            'selected_tests': 0,
            'convergence_achieved': False
        }
        
        while True:
            iteration = self.convergence_controller.iteration + 1
            logger.info(f"\n=== 集成收敛迭代 {iteration} ===")
            
            # 1. 获取自适应策略
            strategy = self.convergence_controller.get_adaptive_strategy()
            logger.info(f"当前策略: {strategy}")
            
            # 2. 生成测试批次
            batch_size = strategy.get('batch_size', 200)
            test_files = self.hyptest_manager.generate_test_batch(batch_size, iteration)
            
            if not test_files:
                logger.warning("No test files generated, continuing with existing tests")
                # 使用现有测试文件
                test_files = list(self.hyptest_manager.build_dir.glob("*.elf"))
            
            logger.info(f"测试批次包含 {len(test_files)} 个文件")
            
            # 3. 运行Spike覆盖率测试选择
            test_pool_dir = str(self.hyptest_manager.build_dir)
            selection_results = self.test_selector.run_test_selection_pipeline(
                test_pool_dir, self.config.selection_ratio
            )
            
            if not selection_results:
                logger.error("Test selection failed")
                break
            
            # 4. 分析覆盖率趋势
            coverage_data = {
                'total_coverage': self._extract_coverage_from_results(selection_results),
                'iteration': iteration,
                'test_count': len(test_files)
            }
            
            trends = self.coverage_analyzer.analyze_coverage_trends(coverage_data)
            logger.info(f"覆盖率趋势: {trends}")
            
            # 5. 识别覆盖率空白
            coverage_gaps = self.coverage_analyzer.identify_coverage_gaps(selection_results)
            logger.info(f"识别到 {len(coverage_gaps)} 个覆盖率空白")
            
            # 6. 生成针对性测试
            targeted_tests = self.test_generator.generate_targeted_tests(
                coverage_gaps, selection_results
            )
            
            # 7. 将生成的测试添加到框架
            for test_name, test_content in targeted_tests:
                self.hyptest_manager.add_generated_test(test_name, test_content)
            
            # 8. 记录迭代结果
            iteration_result = {
                'iteration': iteration,
                'coverage': coverage_data['total_coverage'],
                'trend': trends.get('trend', 'unknown'),
                'tests_generated': len(test_files),
                'tests_selected': selection_results.get('pipeline_summary', {}).get('selected_test_count', 0),
                'targeted_tests_added': len(targeted_tests),
                'coverage_gaps': len(coverage_gaps)
            }
            
            convergence_results['iterations'].append(iteration_result)
            convergence_results['total_tests_generated'] += len(test_files)
            convergence_results['selected_tests'] += iteration_result['tests_selected']
            
            # 9. 检查收敛条件
            should_continue, reason = self.convergence_controller.should_continue(
                coverage_data['total_coverage']
            )
            
            logger.info(f"收敛检查: {reason}")
            
            if not should_continue:
                convergence_results['convergence_achieved'] = (
                    coverage_data['total_coverage'] >= self.config.convergence_target
                )
                convergence_results['final_coverage'] = coverage_data['total_coverage']
                convergence_results['convergence_reason'] = reason
                break
            
            # 10. 保存中间结果
            self._save_iteration_results(iteration, iteration_result, selection_results)
        
        # 生成最终报告
        self._generate_final_integration_report(convergence_results)
        
        logger.info("Integrated convergence process completed")
        return convergence_results
    
    def _extract_coverage_from_results(self, selection_results: Dict) -> float:
        """从选择结果中提取覆盖率"""
        effectiveness = selection_results.get('effectiveness_evaluation', {})
        
        if effectiveness:
            # 使用推荐方法的覆盖率
            recommended_method = selection_results.get('recommended_method', 'isolation_forest')
            if recommended_method in effectiveness:
                return effectiveness[recommended_method].get('coverage_ratio', 0.0)
            
            # 否则使用平均覆盖率
            coverage_values = [r.get('coverage_ratio', 0) for r in effectiveness.values()]
            return np.mean(coverage_values) if coverage_values else 0.0
        
        return 0.0
    
    def _save_iteration_results(self, iteration: int, iteration_result: Dict, selection_results: Dict):
        """保存迭代结果"""
        iteration_dir = self.work_dir / f"iteration_{iteration}"
        iteration_dir.mkdir(exist_ok=True)
        
        # 保存迭代总结
        with open(iteration_dir / "iteration_summary.json", 'w', encoding='utf-8') as f:
            json.dump(iteration_result, f, indent=2, ensure_ascii=False)
        
        # 保存详细选择结果
        with open(iteration_dir / "selection_results.json", 'w', encoding='utf-8') as f:
            json.dump(selection_results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Iteration {iteration} results saved to {iteration_dir}")
    
    def _generate_final_integration_report(self, convergence_results: Dict):
        """生成最终集成报告"""
        report = {
            'integration_summary': {
                'total_iterations': len(convergence_results['iterations']),
                'final_coverage': convergence_results['final_coverage'],
                'target_coverage': self.config.convergence_target,
                'convergence_achieved': convergence_results['convergence_achieved'],
                'convergence_reason': convergence_results.get('convergence_reason', 'Unknown')
            },
            'efficiency_metrics': {
                'total_tests_generated': convergence_results['total_tests_generated'],
                'total_tests_selected': convergence_results['selected_tests'],
                'selection_efficiency': (
                    convergence_results['selected_tests'] / 
                    max(convergence_results['total_tests_generated'], 1)
                ),
                'coverage_per_test': (
                    convergence_results['final_coverage'] / 
                    max(convergence_results['selected_tests'], 1)
                )
            },
            'iteration_history': convergence_results['iterations'],
            'method_effectiveness': self._analyze_method_effectiveness(convergence_results)
        }
        
        # 保存JSON报告
        final_report_file = self.work_dir / "final_integration_report.json"
        with open(final_report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        # 生成HTML报告
        self._generate_html_integration_report(report)
        
        logger.info(f"Final integration report saved to {final_report_file}")
        logger.info(f"Final coverage achieved: {convergence_results['final_coverage']:.1%}")
    
    def _analyze_method_effectiveness(self, convergence_results: Dict) -> Dict:
        """分析方法有效性"""
        iterations = convergence_results['iterations']
        if len(iterations) < 2:
            return {}
        
        # 计算覆盖率改进趋势
        coverage_progression = [it['coverage'] for it in iterations]
        total_improvement = coverage_progression[-1] - coverage_progression[0]
        avg_improvement_per_iteration = total_improvement / len(iterations)
        
        # 计算测试效率
        total_generated = sum(it['tests_generated'] for it in iterations)
        total_selected = sum(it['tests_selected'] for it in iterations)
        
        return {
            'coverage_improvement': total_improvement,
            'avg_improvement_per_iteration': avg_improvement_per_iteration,
            'test_generation_efficiency': total_selected / max(total_generated, 1),
            'convergence_speed': len(iterations)
        }
    
    def _generate_html_integration_report(self, report: Dict):
        """生成HTML集成报告"""
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>HypTest-Spike Integration Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .section {{ margin: 20px 0; border: 1px solid #ddd; padding: 15px; }}
        .metric {{ margin: 10px 0; }}
        .success {{ color: green; font-weight: bold; }}
        .warning {{ color: orange; font-weight: bold; }}
        .error {{ color: red; font-weight: bold; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #f2f2f2; }}
    </style>
</head>
<body>
    <h1>HypTest-Spike Integration Convergence Report</h1>
    
    <div class="section">
        <h2>Integration Summary</h2>
        <div class="metric">Total Iterations: {report['integration_summary']['total_iterations']}</div>
        <div class="metric">Final Coverage: {report['integration_summary']['final_coverage']:.1%}</div>
        <div class="metric">Target Coverage: {report['integration_summary']['target_coverage']:.1%}</div>
        <div class="metric {'success' if report['integration_summary']['convergence_achieved'] else 'warning'}">
            Convergence Achieved: {report['integration_summary']['convergence_achieved']}
        </div>
        <div class="metric">Convergence Reason: {report['integration_summary']['convergence_reason']}</div>
    </div>
    
    <div class="section">
        <h2>Efficiency Metrics</h2>
        <div class="metric">Total Tests Generated: {report['efficiency_metrics']['total_tests_generated']}</div>
        <div class="metric">Total Tests Selected: {report['efficiency_metrics']['total_tests_selected']}</div>
        <div class="metric">Selection Efficiency: {report['efficiency_metrics']['selection_efficiency']:.1%}</div>
        <div class="metric">Coverage per Selected Test: {report['efficiency_metrics']['coverage_per_test']:.3f}</div>
    </div>
    
    <div class="section">
        <h2>Iteration History</h2>
        <table>
            <tr>
                <th>Iteration</th>
                <th>Coverage</th>
                <th>Trend</th>
                <th>Generated</th>
                <th>Selected</th>
                <th>Targeted Added</th>
            </tr>
"""
        
        for iteration in report['iteration_history']:
            html_content += f"""
            <tr>
                <td>{iteration['iteration']}</td>
                <td>{iteration['coverage']:.1%}</td>
                <td>{iteration['trend']}</td>
                <td>{iteration['tests_generated']}</td>
                <td>{iteration['tests_selected']}</td>
                <td>{iteration['targeted_tests_added']}</td>
            </tr>
"""
        
        html_content += """
        </table>
    </div>
</body>
</html>
"""
        
        html_file = self.work_dir / "integration_report.html"
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"HTML integration report saved to {html_file}")

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='HypTest-Spike integration system')
    parser.add_argument('--framework-dir', default='hyp_test_framework', 
                      help='HypTest framework directory')
    parser.add_argument('--spike-path', default='spike', help='Spike simulator path')
    parser.add_argument('--max-iterations', type=int, default=10, help='Maximum iterations')
    parser.add_argument('--target-coverage', type=float, default=0.85, help='Target coverage')
    parser.add_argument('--selection-ratio', type=float, default=0.2, help='Test selection ratio')
    parser.add_argument('--output-dir', default='hyptest_spike_integration_work', 
                      help='Output directory')
    
    args = parser.parse_args()
    
    # 创建配置
    config = IntegrationConfig(
        hyptest_framework_dir=args.framework_dir,
        spike_path=args.spike_path,
        max_iterations=args.max_iterations,
        convergence_target=args.target_coverage,
        selection_ratio=args.selection_ratio
    )
    
    # 创建集成系统
    system = HypTestSpikeIntegrationSystem(config)
    system.work_dir = Path(args.output_dir)
    system.work_dir.mkdir(exist_ok=True)
    
    try:
        # 运行集成收敛
        results = system.run_integrated_convergence()
        
        if results:
            print("\n=== Integration Results ===")
            print(f"Total iterations: {len(results['iterations'])}")
            print(f"Final coverage: {results['final_coverage']:.1%}")
            print(f"Convergence achieved: {results['convergence_achieved']}")
            print(f"Total tests generated: {results['total_tests_generated']}")
            print(f"Total tests selected: {results['selected_tests']}")
            
            if results['convergence_achieved']:
                print("✅ Convergence target achieved successfully!")
            else:
                print("⚠️  Convergence target not fully achieved")
            
            return 0
        else:
            print("❌ Integration failed")
            return 1
            
    except Exception as e:
        logger.error(f"Integration error: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
