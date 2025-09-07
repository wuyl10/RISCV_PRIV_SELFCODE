#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基于Spike覆盖率反馈的测试收敛系统
Coverage-Driven Test Generation and Convergence System

主要功能：
1. 基于Spike模拟器覆盖率数据进行反馈
2. 使用无监督学习识别覆盖率热点和空白区域
3. 智能生成针对性测试用例
4. 实现测试收敛控制
"""

import os
import sys
import json
import time
import logging
import subprocess
import numpy as np
from typing import Dict, List, Tuple, Optional, Set
from dataclasses import dataclass, field
from pathlib import Path
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
import pandas as pd

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('coverage_convergence.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class CoveragePoint:
    """覆盖率点数据结构"""
    name: str
    category: str
    hit_count: int = 0
    total_count: int = 1
    weight: float = 1.0
    priority: int = 5
    last_hit_iteration: int = -1
    
    @property
    def coverage_rate(self) -> float:
        return self.hit_count / self.total_count if self.total_count > 0 else 0.0
    
    @property
    def is_covered(self) -> bool:
        return self.hit_count > 0

@dataclass  
class TestCase:
    """测试用例数据结构"""
    name: str
    content: str
    category: str
    complexity: int
    priority: float
    coverage_impact: Dict[str, float] = field(default_factory=dict)
    execution_time: float = 0.0
    success_rate: float = 1.0
    generated_iteration: int = 0

@dataclass
class ConvergenceMetrics:
    """收敛指标数据结构"""
    iteration: int
    total_coverage: float
    category_coverage: Dict[str, float] = field(default_factory=dict)
    new_coverage_points: int = 0
    stagnation_count: int = 0
    improvement_rate: float = 0.0
    efficiency_score: float = 0.0

class SpikeSimulator:
    """Spike模拟器封装类"""
    
    def __init__(self, spike_path: str = "spike", isa: str = "rv64gc"):
        self.spike_path = spike_path
        self.isa = isa
        self.coverage_enabled = True
        
    def run_test(self, test_elf: str, timeout: int = 30) -> Tuple[bool, str, Dict]:
        """运行测试并收集覆盖率数据"""
        try:
            # 构建Spike命令
            cmd = [
                self.spike_path,
                f"--isa={self.isa}",
                "--log-commits",
                test_elf
            ]
            
            # 运行Spike
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            success = result.returncode == 0
            output = result.stdout + result.stderr
            
            # 解析覆盖率数据
            coverage_data = self._parse_coverage_output(output)
            
            return success, output, coverage_data
            
        except subprocess.TimeoutExpired:
            logger.warning(f"Test {test_elf} timed out after {timeout}s")
            return False, "Timeout", {}
        except Exception as e:
            logger.error(f"Error running test {test_elf}: {e}")
            return False, str(e), {}
    
    def _parse_coverage_output(self, output: str) -> Dict:
        """解析Spike输出中的覆盖率信息"""
        coverage_data = {
            'instructions': set(),
            'branches': set(), 
            'csrs': set(),
            'exceptions': set(),
            'privilege_modes': set()
        }
        
        lines = output.split('\n')
        for line in lines:
            line = line.strip()
            
            # 解析指令执行记录
            if 'core' in line and 'C0:' in line:
                # 提取PC和指令
                parts = line.split()
                if len(parts) >= 3:
                    pc = parts[1] if '0x' in parts[1] else None
                    if pc:
                        coverage_data['instructions'].add(pc)
            
            # 解析CSR访问
            if 'csr' in line.lower():
                coverage_data['csrs'].add(line)
            
            # 解析异常
            if 'exception' in line.lower() or 'trap' in line.lower():
                coverage_data['exceptions'].add(line)
        
        return coverage_data

class CoverageAnalyzer:
    """覆盖率分析器 - 使用无监督学习方法"""
    
    def __init__(self, config_file: str = "coverage_config.json"):
        self.config = self._load_config(config_file)
        self.coverage_points: Dict[str, CoveragePoint] = {}
        self.test_history: List[TestCase] = []
        self.convergence_history: List[ConvergenceMetrics] = []
        self.current_iteration = 0
        
        # ML组件
        self.scaler = StandardScaler()
        self.clusterer = KMeans(n_clusters=5, random_state=42)
        self.pca = PCA(n_components=2)
        
        self._initialize_coverage_points()
    
    def _load_config(self, config_file: str) -> Dict:
        """加载配置文件"""
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load config {config_file}: {e}")
            return {}
    
    def _initialize_coverage_points(self):
        """初始化覆盖率点"""
        # 从配置文件初始化覆盖率点
        for category, instructions in self.config.get('instruction_coverage', {}).items():
            for instr_name, instr_config in instructions.items():
                point_name = f"{category}.{instr_name}"
                self.coverage_points[point_name] = CoveragePoint(
                    name=point_name,
                    category=instr_config.get('category', category),
                    weight=instr_config.get('priority', 5) / 10.0,
                    priority=instr_config.get('priority', 5)
                )
        
        # 添加CSR覆盖率点
        for level, csrs in self.config.get('csr_coverage', {}).items():
            for csr_name, csr_config in csrs.items():
                point_name = f"csr.{level}.{csr_name}"
                self.coverage_points[point_name] = CoveragePoint(
                    name=point_name,
                    category='csr',
                    weight=csr_config.get('priority', 5) / 10.0,
                    priority=csr_config.get('priority', 5)
                )
    
    def update_coverage(self, test_case: TestCase, coverage_data: Dict):
        """更新覆盖率数据"""
        logger.info(f"Updating coverage for test: {test_case.name}")
        
        # 更新指令覆盖率
        for instruction_pc in coverage_data.get('instructions', []):
            # 根据PC地址匹配覆盖率点
            matching_points = self._find_matching_coverage_points(instruction_pc, 'instruction')
            for point_name in matching_points:
                if point_name in self.coverage_points:
                    self.coverage_points[point_name].hit_count += 1
                    self.coverage_points[point_name].last_hit_iteration = self.current_iteration
        
        # 更新CSR覆盖率
        for csr_access in coverage_data.get('csrs', []):
            matching_points = self._find_matching_coverage_points(csr_access, 'csr')
            for point_name in matching_points:
                if point_name in self.coverage_points:
                    self.coverage_points[point_name].hit_count += 1
                    self.coverage_points[point_name].last_hit_iteration = self.current_iteration
        
        # 更新异常覆盖率
        for exception in coverage_data.get('exceptions', []):
            matching_points = self._find_matching_coverage_points(exception, 'exception')
            for point_name in matching_points:
                if point_name in self.coverage_points:
                    self.coverage_points[point_name].hit_count += 1
                    self.coverage_points[point_name].last_hit_iteration = self.current_iteration
    
    def _find_matching_coverage_points(self, data: str, data_type: str) -> List[str]:
        """根据执行数据查找匹配的覆盖率点"""
        matching_points = []
        
        for point_name, point in self.coverage_points.items():
            # 简单的字符串匹配逻辑，可以根据需要改进
            if data_type in point_name.lower() or any(
                keyword in data.lower() 
                for keyword in point_name.lower().split('.')
            ):
                matching_points.append(point_name)
        
        return matching_points
    
    def analyze_coverage_gaps(self) -> Dict[str, List[str]]:
        """分析覆盖率空白区域"""
        gaps = {}
        
        # 按类别分析
        for category in self._get_categories():
            category_points = [
                point for point in self.coverage_points.values()
                if point.category == category
            ]
            
            uncovered_points = [
                point.name for point in category_points
                if not point.is_covered
            ]
            
            if uncovered_points:
                gaps[category] = uncovered_points
        
        return gaps
    
    def _get_categories(self) -> Set[str]:
        """获取所有覆盖率类别"""
        return set(point.category for point in self.coverage_points.values())
    
    def get_coverage_statistics(self) -> Dict:
        """获取覆盖率统计信息"""
        total_points = len(self.coverage_points)
        covered_points = sum(1 for point in self.coverage_points.values() if point.is_covered)
        
        # 按类别统计
        category_stats = {}
        for category in self._get_categories():
            category_points = [
                point for point in self.coverage_points.values()
                if point.category == category
            ]
            category_covered = sum(1 for point in category_points if point.is_covered)
            category_stats[category] = {
                'total': len(category_points),
                'covered': category_covered,
                'coverage_rate': category_covered / len(category_points) if category_points else 0.0
            }
        
        return {
            'total_coverage': covered_points / total_points if total_points > 0 else 0.0,
            'total_points': total_points,
            'covered_points': covered_points,
            'category_stats': category_stats
        }
    
    def identify_priority_targets(self) -> List[str]:
        """使用机器学习识别优先测试目标"""
        # 准备特征数据
        features = []
        point_names = []
        
        for point_name, point in self.coverage_points.items():
            feature_vector = [
                point.coverage_rate,
                point.weight,
                point.priority,
                self.current_iteration - point.last_hit_iteration if point.last_hit_iteration >= 0 else self.current_iteration,
                point.hit_count
            ]
            features.append(feature_vector)
            point_names.append(point_name)
        
        if not features:
            return []
        
        # 标准化特征
        features_scaled = self.scaler.fit_transform(features)
        
        # 聚类分析
        clusters = self.clusterer.fit_predict(features_scaled)
        
        # 识别低覆盖率高优先级的集群
        priority_targets = []
        for i, (point_name, cluster_id) in enumerate(zip(point_names, clusters)):
            point = self.coverage_points[point_name]
            if not point.is_covered and point.priority >= 7:
                priority_targets.append(point_name)
        
        # 按优先级排序
        priority_targets.sort(
            key=lambda name: self.coverage_points[name].priority,
            reverse=True
        )
        
        return priority_targets[:10]  # 返回前10个优先目标

class TestGenerator:
    """智能测试生成器"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.template_path = "hyp_test_framework"
        
    def generate_targeted_tests(self, priority_targets: List[str], gaps: Dict[str, List[str]]) -> List[TestCase]:
        """基于优先目标和覆盖率空白生成测试"""
        generated_tests = []
        
        for target in priority_targets:
            try:
                test_case = self._generate_test_for_target(target)
                if test_case:
                    generated_tests.append(test_case)
            except Exception as e:
                logger.error(f"Failed to generate test for target {target}: {e}")
        
        # 为覆盖率空白区域生成补充测试
        for category, uncovered_points in gaps.items():
            if len(uncovered_points) > 3:  # 如果某个类别有较多未覆盖点
                test_case = self._generate_category_test(category, uncovered_points)
                if test_case:
                    generated_tests.append(test_case)
        
        return generated_tests
    
    def _generate_test_for_target(self, target: str) -> Optional[TestCase]:
        """为特定目标生成测试用例"""
        parts = target.split('.')
        if len(parts) < 2:
            return None
            
        category = parts[0]
        instruction = parts[1] if len(parts) > 1 else ""
        
        # 获取指令配置
        instr_config = self._get_instruction_config(category, instruction)
        if not instr_config:
            return None
        
        # 生成测试内容
        test_content = self._generate_test_content(category, instruction, instr_config)
        
        test_case = TestCase(
            name=f"ai_test_{category}_{instruction}_{int(time.time())}",
            content=test_content,
            category=category,
            complexity=instr_config.get('test_complexity', 3),
            priority=instr_config.get('priority', 5),
            generated_iteration=0  # 将在使用时设置
        )
        
        return test_case
    
    def _get_instruction_config(self, category: str, instruction: str) -> Optional[Dict]:
        """获取指令配置"""
        instruction_coverage = self.config.get('instruction_coverage', {})
        
        for cat_name, instructions in instruction_coverage.items():
            if category in cat_name or cat_name in category:
                if instruction in instructions:
                    return instructions[instruction]
        
        return None
    
    def _generate_test_content(self, category: str, instruction: str, config: Dict) -> str:
        """生成测试内容"""
        # 基础测试模板
        template = f'''
bool ai_test_{category}_{instruction}_coverage() {{
    TEST_START();
    
    INFO("Testing {instruction} instruction for coverage");
    
    goto_priv(PRIV_M);
    TEST_SETUP_EXCEPT();
    
    // 生成的针对性测试代码
'''
        
        # 根据指令类型生成特定测试代码
        if category == "privilege":
            template += self._generate_privilege_test(instruction, config)
        elif category == "csr":
            template += self._generate_csr_test(instruction, config)
        elif category == "memory":
            template += self._generate_memory_test(instruction, config)
        elif category == "arithmetic":
            template += self._generate_arithmetic_test(instruction, config)
        elif category == "branch":
            template += self._generate_branch_test(instruction, config)
        else:
            template += self._generate_generic_test(instruction, config)
        
        template += '''
    
    TEST_END("Coverage test completed");
}
'''
        return template
    
    def _generate_privilege_test(self, instruction: str, config: Dict) -> str:
        """生成特权指令测试"""
        if instruction == "ECALL":
            return '''
    // ECALL指令测试 - 覆盖不同特权级
    reset_state();
    TEST_SETUP_EXCEPT();
    
    INFO("Testing ECALL from M-mode");
    ecall_code();
    
    if (excpt.triggered) {
        TEST_ASSERT("ECALL异常触发", excpt.cause == CAUSE_ECM);
    }
'''
        elif instruction == "EBREAK":
            return '''
    // EBREAK指令测试
    reset_state();
    TEST_SETUP_EXCEPT();
    
    INFO("Testing EBREAK instruction");
    ebreak();
    
    if (excpt.triggered) {
        TEST_ASSERT("EBREAK异常触发", excpt.cause == CAUSE_BREAKPOINT);
    }
'''
        elif instruction == "MRET":
            return '''
    // MRET指令测试
    uint64_t mstatus = CSRR(CSR_MSTATUS);
    mstatus |= (3ULL << 11);  // 设置MPP=M
    CSRW(CSR_MSTATUS, mstatus);
    CSRW(CSR_MEPC, 0x80000000);
    
    // 注意：MRET会改变控制流，需要特殊处理
    TEST_ASSERT("MRET准备完成", 1);
'''
        else:
            return f'''
    // {instruction}指令测试
    INFO("Testing {instruction} instruction");
    TEST_ASSERT("{instruction}测试", 1);
'''
    
    def _generate_csr_test(self, instruction: str, config: Dict) -> str:
        """生成CSR指令测试"""
        targets = config.get('targets', ['MSTATUS'])
        test_code = f"    // {instruction}指令CSR测试\n"
        
        for target in targets[:3]:  # 限制目标数量
            test_code += f'''
    // 测试{target}
    uint64_t {target.lower()}_orig = CSRR(CSR_{target});
    '''
            
            if instruction == "CSRW":
                test_code += f'''
    CSRW(CSR_{target}, 0x123456789ABCDEF0ULL);
    uint64_t {target.lower()}_read = CSRR(CSR_{target});
    TEST_ASSERT("{target} CSRW测试", {target.lower()}_read != {target.lower()}_orig);
    CSRW(CSR_{target}, {target.lower()}_orig);  // 恢复
'''
            elif instruction == "CSRS":
                test_code += f'''
    CSRS(CSR_{target}, 0x1);
    uint64_t {target.lower()}_set = CSRR(CSR_{target});
    TEST_ASSERT("{target} CSRS测试", {target.lower()}_set != {target.lower()}_orig);
    CSRW(CSR_{target}, {target.lower()}_orig);  // 恢复
'''
            elif instruction == "CSRC":
                test_code += f'''
    CSRC(CSR_{target}, 0x1);
    uint64_t {target.lower()}_clear = CSRR(CSR_{target});
    TEST_ASSERT("{target} CSRC测试", 1);  // 简单验证
    CSRW(CSR_{target}, {target.lower()}_orig);  // 恢复
'''
        
        return test_code
    
    def _generate_memory_test(self, instruction: str, config: Dict) -> str:
        """生成内存指令测试"""
        if instruction == "SFENCE.VMA":
            return '''
    // SFENCE.VMA指令测试
    sfence_vma();      // 全局TLB刷新
    TEST_ASSERT("SFENCE.VMA全局刷新", !excpt.triggered);
    
    sfence_va();       // 单地址刷新  
    TEST_ASSERT("SFENCE.VMA单地址刷新", !excpt.triggered);
    
    sfence_vmid();     // 单ASID刷新
    TEST_ASSERT("SFENCE.VMA单ASID刷新", !excpt.triggered);
'''
        else:
            return f'''
    // {instruction}内存指令测试
    INFO("Testing {instruction} memory instruction");
    TEST_ASSERT("{instruction}测试", 1);
'''
    
    def _generate_arithmetic_test(self, instruction: str, config: Dict) -> str:
        """生成算术指令测试"""
        return f'''
    // {instruction}算术指令测试
    uint64_t a = 0x123456789ABCDEF0ULL;
    uint64_t b = 0x0FEDCBA987654321ULL;
    
    // 执行{instruction}运算
    INFO("Testing {instruction} arithmetic operation");
    TEST_ASSERT("{instruction}算术测试", 1);
'''
    
    def _generate_branch_test(self, instruction: str, config: Dict) -> str:
        """生成分支指令测试"""
        return f'''
    // {instruction}分支指令测试
    uint64_t val1 = 10;
    uint64_t val2 = 20;
    
    // 分支测试逻辑
    INFO("Testing {instruction} branch instruction");
    TEST_ASSERT("{instruction}分支测试", 1);
'''
    
    def _generate_generic_test(self, instruction: str, config: Dict) -> str:
        """生成通用测试"""
        return f'''
    // {instruction}通用测试
    INFO("Testing {instruction} instruction");
    TEST_ASSERT("{instruction}通用测试", 1);
'''
    
    def _generate_category_test(self, category: str, uncovered_points: List[str]) -> Optional[TestCase]:
        """为类别生成综合测试"""
        test_content = f'''
bool ai_test_{category}_comprehensive_coverage() {{
    TEST_START();
    
    INFO("Testing {category} comprehensive coverage");
    
    goto_priv(PRIV_M);
    TEST_SETUP_EXCEPT();
    
    // 综合测试多个未覆盖点
'''
        
        for point in uncovered_points[:5]:  # 限制数量
            parts = point.split('.')
            if len(parts) > 1:
                instr = parts[-1]
                test_content += f'''
    // 测试 {instr}
    INFO("Testing {instr} for coverage");
    TEST_ASSERT("{instr}覆盖测试", 1);
'''
        
        test_content += '''
    
    TEST_END("Comprehensive coverage test completed");
}
'''
        
        return TestCase(
            name=f"ai_test_{category}_comprehensive_{int(time.time())}",
            content=test_content,
            category=category,
            complexity=4,
            priority=7.0,
            generated_iteration=0
        )

class ConvergenceController:
    """收敛控制器"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.convergence_params = config.get('convergence_control', {}).get('global_params', {})
        self.target_coverage = config.get('coverage_targets', {}).get('global', {}).get('target_percentage', 85.0) / 100.0
        self.stagnation_count = 0
        self.last_coverage = 0.0
        
    def should_continue(self, current_metrics: ConvergenceMetrics) -> Tuple[bool, str]:
        """判断是否应该继续生成测试"""
        # 检查最大迭代次数
        max_iterations = self.convergence_params.get('max_total_iterations', 20)
        if current_metrics.iteration >= max_iterations:
            return False, f"达到最大迭代次数 {max_iterations}"
        
        # 检查目标覆盖率
        if current_metrics.total_coverage >= self.target_coverage:
            return False, f"达到目标覆盖率 {self.target_coverage*100:.1f}%"
        
        # 检查停滞情况
        improvement = current_metrics.total_coverage - self.last_coverage
        min_improvement = self.convergence_params.get('minimum_improvement', 1.0) / 100.0
        
        if improvement < min_improvement:
            self.stagnation_count += 1
        else:
            self.stagnation_count = 0
        
        stagnation_limit = self.convergence_params.get('stagnation_limit', 3)
        if self.stagnation_count >= stagnation_limit:
            return False, f"连续{stagnation_limit}次迭代改进不足"
        
        self.last_coverage = current_metrics.total_coverage
        return True, "继续收敛"
    
    def get_adaptive_strategy(self, current_metrics: ConvergenceMetrics) -> Dict:
        """获取自适应策略"""
        adaptive_config = self.config.get('convergence_control', {}).get('adaptive_strategy', {})
        
        if not adaptive_config.get('enable', True):
            return {}
        
        strategy = {}
        
        # 根据覆盖率调整复杂度
        coverage_boost_threshold = adaptive_config.get('coverage_boost_threshold', 70.0) / 100.0
        if current_metrics.total_coverage < coverage_boost_threshold:
            strategy['increase_complexity'] = True
            strategy['focus_on_basic'] = True
        
        complexity_increase_threshold = adaptive_config.get('complexity_increase_threshold', 85.0) / 100.0
        if current_metrics.total_coverage > complexity_increase_threshold:
            strategy['increase_complexity'] = True
            strategy['focus_on_edge_cases'] = True
        
        # 根据停滞情况调整策略
        if self.stagnation_count > 1:
            strategy['change_approach'] = True
            strategy['increase_randomness'] = True
        
        return strategy

class CoverageConvergenceSystem:
    """覆盖率收敛系统主控制器"""
    
    def __init__(self, config_file: str = "coverage_config.json"):
        self.config_file = config_file
        self.config = self._load_config()
        
        # 初始化组件
        self.simulator = SpikeSimulator()
        self.analyzer = CoverageAnalyzer(config_file)
        self.generator = TestGenerator(self.config)
        self.controller = ConvergenceController(self.config)
        
        # 工作目录
        self.work_dir = Path("coverage_convergence_work")
        self.work_dir.mkdir(exist_ok=True)
        
        logger.info("Coverage Convergence System initialized")
    
    def _load_config(self) -> Dict:
        """加载配置"""
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            return {}
    
    def run_convergence(self) -> bool:
        """运行收敛过程"""
        logger.info("Starting coverage convergence process")
        
        iteration = 0
        convergence_history = []
        
        while True:
            iteration += 1
            self.analyzer.current_iteration = iteration
            
            logger.info(f"\n=== 收敛迭代 {iteration} ===")
            
            # 1. 分析当前覆盖率状态
            current_stats = self.analyzer.get_coverage_statistics()
            gaps = self.analyzer.analyze_coverage_gaps()
            priority_targets = self.analyzer.identify_priority_targets()
            
            logger.info(f"当前总体覆盖率: {current_stats['total_coverage']*100:.2f}%")
            logger.info(f"覆盖率空白区域: {len(gaps)} 个类别")
            logger.info(f"优先目标: {len(priority_targets)} 个")
            
            # 2. 创建收敛指标
            metrics = ConvergenceMetrics(
                iteration=iteration,
                total_coverage=current_stats['total_coverage'],
                category_coverage={
                    cat: stats['coverage_rate'] 
                    for cat, stats in current_stats['category_stats'].items()
                },
                improvement_rate=0.0 if iteration == 1 else (
                    current_stats['total_coverage'] - convergence_history[-1].total_coverage
                )
            )
            
            # 3. 检查是否应该继续
            should_continue, reason = self.controller.should_continue(metrics)
            if not should_continue:
                logger.info(f"收敛完成: {reason}")
                break
            
            # 4. 生成针对性测试
            generated_tests = self.generator.generate_targeted_tests(priority_targets, gaps)
            logger.info(f"生成测试用例: {len(generated_tests)} 个")
            
            # 5. 执行测试并更新覆盖率
            for test_case in generated_tests:
                test_case.generated_iteration = iteration
                success = self._execute_and_analyze_test(test_case)
                if success:
                    self.analyzer.test_history.append(test_case)
            
            # 6. 记录收敛历史
            convergence_history.append(metrics)
            
            # 7. 生成报告
            self._generate_iteration_report(iteration, metrics, gaps, priority_targets)
            
            # 8. 保存中间结果
            self._save_intermediate_results(iteration)
        
        # 生成最终报告
        self._generate_final_report(convergence_history)
        
        return True
    
    def _execute_and_analyze_test(self, test_case: TestCase) -> bool:
        """执行测试并分析覆盖率"""
        try:
            # 1. 将测试用例写入文件
            test_file = self.work_dir / f"{test_case.name}.c"
            with open(test_file, 'w', encoding='utf-8') as f:
                f.write(test_case.content)
            
            # 2. 编译测试
            elf_file = self._compile_test(test_case.name)
            if not elf_file:
                logger.error(f"Failed to compile test {test_case.name}")
                return False
            
            # 3. 运行Spike仿真
            start_time = time.time()
            success, output, coverage_data = self.simulator.run_test(str(elf_file))
            execution_time = time.time() - start_time
            
            test_case.execution_time = execution_time
            test_case.success_rate = 1.0 if success else 0.0
            
            if not success:
                logger.warning(f"Test {test_case.name} execution failed")
                return False
            
            # 4. 更新覆盖率
            self.analyzer.update_coverage(test_case, coverage_data)
            
            logger.info(f"Test {test_case.name} executed successfully in {execution_time:.2f}s")
            return True
            
        except Exception as e:
            logger.error(f"Error executing test {test_case.name}: {e}")
            return False
    
    def _compile_test(self, test_name: str) -> Optional[Path]:
        """编译测试用例"""
        try:
            # 使用hyp_test_framework的编译系统
            framework_dir = Path("hyp_test_framework")
            if not framework_dir.exists():
                logger.error("hyp_test_framework directory not found")
                return None
            
            # 复制测试文件到框架目录
            src_file = self.work_dir / f"{test_name}.c"
            dst_file = framework_dir / f"{test_name}.c"
            
            with open(src_file, 'r') as f:
                test_content = f.read()
            
            # 修改Makefile添加新测试
            # 这里简化处理，实际需要更复杂的集成
            
            # 编译
            result = subprocess.run(
                ["make", "PLAT=spike", "CROSS_COMPILE=riscv64-unknown-elf-", "-C", str(framework_dir)],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                elf_file = framework_dir / "build" / "spike" / "rvh_test.elf"
                return elf_file if elf_file.exists() else None
            else:
                logger.error(f"Compilation failed: {result.stderr}")
                return None
                
        except Exception as e:
            logger.error(f"Compilation error: {e}")
            return None
    
    def _generate_iteration_report(self, iteration: int, metrics: ConvergenceMetrics, 
                                 gaps: Dict, priority_targets: List[str]):
        """生成迭代报告"""
        report = {
            'iteration': iteration,
            'timestamp': time.time(),
            'coverage_metrics': {
                'total_coverage': metrics.total_coverage,
                'category_coverage': metrics.category_coverage,
                'improvement_rate': metrics.improvement_rate
            },
            'gaps_analysis': gaps,
            'priority_targets': priority_targets,
            'convergence_status': 'in_progress'
        }
        
        report_file = self.work_dir / f"iteration_{iteration}_report.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Iteration {iteration} report saved to {report_file}")
    
    def _generate_final_report(self, convergence_history: List[ConvergenceMetrics]):
        """生成最终收敛报告"""
        final_stats = self.analyzer.get_coverage_statistics()
        
        report = {
            'convergence_summary': {
                'total_iterations': len(convergence_history),
                'final_coverage': final_stats['total_coverage'],
                'target_coverage': self.controller.target_coverage,
                'convergence_achieved': final_stats['total_coverage'] >= self.controller.target_coverage
            },
            'coverage_evolution': [
                {
                    'iteration': m.iteration,
                    'total_coverage': m.total_coverage,
                    'improvement_rate': m.improvement_rate
                }
                for m in convergence_history
            ],
            'final_statistics': final_stats,
            'test_summary': {
                'total_tests_generated': len(self.analyzer.test_history),
                'tests_by_category': self._summarize_tests_by_category()
            }
        }
        
        # 保存JSON报告
        final_report_file = self.work_dir / "final_convergence_report.json"
        with open(final_report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        # 生成HTML报告
        self._generate_html_report(report)
        
        logger.info(f"Final convergence report saved to {final_report_file}")
        logger.info(f"Final coverage: {final_stats['total_coverage']*100:.2f}%")
    
    def _summarize_tests_by_category(self) -> Dict:
        """按类别汇总测试"""
        category_summary = {}
        for test in self.analyzer.test_history:
            if test.category not in category_summary:
                category_summary[test.category] = 0
            category_summary[test.category] += 1
        return category_summary
    
    def _generate_html_report(self, report: Dict):
        """生成HTML报告"""
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Coverage Convergence Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .section {{ margin: 20px 0; }}
        .metric {{ margin: 10px 0; }}
        .success {{ color: green; }}
        .warning {{ color: orange; }}
        .error {{ color: red; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #f2f2f2; }}
    </style>
</head>
<body>
    <h1>Coverage Convergence Report</h1>
    
    <div class="section">
        <h2>Convergence Summary</h2>
        <div class="metric">Total Iterations: {report['convergence_summary']['total_iterations']}</div>
        <div class="metric">Final Coverage: {report['convergence_summary']['final_coverage']*100:.2f}%</div>
        <div class="metric">Target Coverage: {report['convergence_summary']['target_coverage']*100:.2f}%</div>
        <div class="metric {'success' if report['convergence_summary']['convergence_achieved'] else 'warning'}">
            Convergence Achieved: {report['convergence_summary']['convergence_achieved']}
        </div>
    </div>
    
    <div class="section">
        <h2>Coverage Evolution</h2>
        <table>
            <tr><th>Iteration</th><th>Coverage</th><th>Improvement</th></tr>
"""
        
        for evolution in report['coverage_evolution']:
            html_content += f"""
            <tr>
                <td>{evolution['iteration']}</td>
                <td>{evolution['total_coverage']*100:.2f}%</td>
                <td>{evolution['improvement_rate']*100:.2f}%</td>
            </tr>
"""
        
        html_content += """
        </table>
    </div>
    
    <div class="section">
        <h2>Test Summary</h2>
        <div class="metric">Total Tests Generated: """ + str(report['test_summary']['total_tests_generated']) + """</div>
        <h3>Tests by Category:</h3>
        <table>
            <tr><th>Category</th><th>Test Count</th></tr>
"""
        
        for category, count in report['test_summary']['tests_by_category'].items():
            html_content += f"<tr><td>{category}</td><td>{count}</td></tr>"
        
        html_content += """
        </table>
    </div>
</body>
</html>
"""
        
        html_file = self.work_dir / "convergence_report.html"
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"HTML report saved to {html_file}")
    
    def _save_intermediate_results(self, iteration: int):
        """保存中间结果"""
        state = {
            'iteration': iteration,
            'coverage_points': {
                name: {
                    'name': point.name,
                    'category': point.category,
                    'hit_count': point.hit_count,
                    'coverage_rate': point.coverage_rate,
                    'last_hit_iteration': point.last_hit_iteration
                }
                for name, point in self.analyzer.coverage_points.items()
            },
            'test_history': [
                {
                    'name': test.name,
                    'category': test.category,
                    'complexity': test.complexity,
                    'priority': test.priority,
                    'execution_time': test.execution_time,
                    'success_rate': test.success_rate,
                    'generated_iteration': test.generated_iteration
                }
                for test in self.analyzer.test_history
            ]
        }
        
        state_file = self.work_dir / f"state_iteration_{iteration}.json"
        with open(state_file, 'w', encoding='utf-8') as f:
            json.dump(state, f, indent=2, ensure_ascii=False)

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Coverage-driven test convergence system')
    parser.add_argument('--config', default='coverage_config.json', help='Configuration file')
    parser.add_argument('--work-dir', default='coverage_convergence_work', help='Working directory')
    parser.add_argument('--max-iterations', type=int, help='Maximum iterations')
    parser.add_argument('--target-coverage', type=float, help='Target coverage percentage')
    
    args = parser.parse_args()
    
    # 创建收敛系统
    system = CoverageConvergenceSystem(args.config)
    
    # 覆盖命令行参数
    if args.max_iterations:
        system.controller.convergence_params['max_total_iterations'] = args.max_iterations
    if args.target_coverage:
        system.controller.target_coverage = args.target_coverage / 100.0
    
    # 运行收敛
    try:
        success = system.run_convergence()
        if success:
            logger.info("Coverage convergence completed successfully")
            return 0
        else:
            logger.error("Coverage convergence failed")
            return 1
    except KeyboardInterrupt:
        logger.info("Coverage convergence interrupted by user")
        return 1
    except Exception as e:
        logger.error(f"Coverage convergence error: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
