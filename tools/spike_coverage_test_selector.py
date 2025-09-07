#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基于论文"Test Selection For RTL Coverage By Unsupervised Learning From Fast Functional Simulation"
实现的Spike覆盖率驱动测试选择系统

核心思想：
1. 使用Spike快速功能仿真收集结构覆盖数据
2. 基于孤立森林异常检测选择测试
3. 减少RTL级别（或全面验证）的仿真时间
"""

import os
import sys
import json
import time
import logging
import subprocess
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Set
from dataclasses import dataclass, field
from pathlib import Path
import matplotlib.pyplot as plt
from sklearn.ensemble import IsolationForest
from sklearn.svm import OneClassSVM
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import roc_auc_score, accuracy_score
import pickle

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('spike_coverage_selection.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class TestRepresentation:
    """测试表示数据结构"""
    test_name: str
    coverage_vector: np.ndarray  # 基本块命中次数向量
    execution_time: float
    spike_success: bool
    metadata: Dict = field(default_factory=dict)

@dataclass
class CoveragePoint:
    """RTL覆盖点数据结构"""
    name: str
    category: str
    hit_by_tests: Set[str] = field(default_factory=set)
    hit_count: int = 0
    rarity_score: float = 0.0  # 稀有度评分

class SpikeStructuralCoverageCollector:
    """Spike结构覆盖收集器 - 基于论文方法"""
    
    def __init__(self, spike_path: str = "spike", isa: str = "rv64gc"):
        self.spike_path = spike_path
        self.isa = isa
        self.coverage_enabled = True
        self.basic_blocks: Dict[str, int] = {}  # 基本块计数器
        
    def collect_test_representation(self, test_elf: str, test_name: str) -> Optional[TestRepresentation]:
        """收集单个测试的表示向量"""
        try:
            start_time = time.time()
            
            # 运行Spike仿真并收集覆盖数据
            coverage_data = self._run_spike_with_coverage(test_elf)
            
            execution_time = time.time() - start_time
            
            if coverage_data is None:
                return None
            
            # 转换为表示向量
            coverage_vector = self._convert_to_vector(coverage_data)
            
            return TestRepresentation(
                test_name=test_name,
                coverage_vector=coverage_vector,
                execution_time=execution_time,
                spike_success=True,
                metadata={'raw_coverage': coverage_data}
            )
            
        except Exception as e:
            logger.error(f"Failed to collect representation for {test_name}: {e}")
            return None
    
    def _run_spike_with_coverage(self, test_elf: str) -> Optional[Dict]:
        """运行Spike并收集覆盖数据"""
        try:
            # 使用Spike的调试模式收集指令级覆盖信息
            cmd = [
                self.spike_path,
                f"--isa={self.isa}",
                "--log-commits",  # 记录所有提交的指令
                "--debug",        # 启用调试模式
                test_elf
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode != 0:
                logger.warning(f"Spike execution failed for {test_elf}")
                return None
            
            # 解析Spike输出获取覆盖信息
            coverage_data = self._parse_spike_coverage(result.stdout + result.stderr)
            return coverage_data
            
        except subprocess.TimeoutExpired:
            logger.warning(f"Spike execution timeout for {test_elf}")
            return None
        except Exception as e:
            logger.error(f"Error running Spike for {test_elf}: {e}")
            return None
    
    def _parse_spike_coverage(self, spike_output: str) -> Dict:
        """解析Spike输出获取基本块级别的覆盖信息"""
        coverage_data = {}
        pc_hits = {}  # PC地址命中次数
        instruction_types = {}  # 指令类型计数
        csr_accesses = {}  # CSR访问计数
        privilege_modes = {}  # 特权模式计数
        
        lines = spike_output.split('\n')
        
        for line in lines:
            line = line.strip()
            
            # 解析指令执行记录
            if 'core' in line and 'C0:' in line:
                # 提取PC和指令信息
                # 格式类似: core   0: 0x0000000080000000 (0x00000297) auipc   t0, 0x0
                parts = line.split()
                if len(parts) >= 4:
                    try:
                        pc = parts[2]  # PC地址
                        instruction = parts[4] if len(parts) > 4 else 'unknown'
                        
                        # 基本块级别统计（按PC地址区间）
                        block_id = self._get_basic_block_id(pc)
                        if block_id not in pc_hits:
                            pc_hits[block_id] = 0
                        pc_hits[block_id] += 1
                        
                        # 指令类型统计
                        if instruction not in instruction_types:
                            instruction_types[instruction] = 0
                        instruction_types[instruction] += 1
                        
                    except (IndexError, ValueError):
                        continue
            
            # 解析CSR访问
            elif 'csr' in line.lower():
                # CSR访问模式统计
                if 'read' in line.lower():
                    csr_accesses['csr_read'] = csr_accesses.get('csr_read', 0) + 1
                elif 'write' in line.lower():
                    csr_accesses['csr_write'] = csr_accesses.get('csr_write', 0) + 1
            
            # 解析特权模式变化
            elif 'mode' in line.lower() or 'privilege' in line.lower():
                # 特权模式统计
                if 'machine' in line.lower() or 'M' in line:
                    privilege_modes['M'] = privilege_modes.get('M', 0) + 1
                elif 'supervisor' in line.lower() or 'S' in line:
                    privilege_modes['S'] = privilege_modes.get('S', 0) + 1
                elif 'user' in line.lower() or 'U' in line:
                    privilege_modes['U'] = privilege_modes.get('U', 0) + 1
        
        coverage_data = {
            'basic_blocks': pc_hits,
            'instruction_types': instruction_types,
            'csr_accesses': csr_accesses,
            'privilege_modes': privilege_modes
        }
        
        return coverage_data
    
    def _get_basic_block_id(self, pc_str: str) -> str:
        """将PC地址映射到基本块ID"""
        try:
            # 移除0x前缀并转换为整数
            pc = int(pc_str, 16)
            # 按4KB页面对齐作为基本块（可以调整粒度）
            block_base = pc & ~0xFFF  # 4KB对齐
            return f"block_{block_base:016x}"
        except ValueError:
            return f"block_unknown_{hash(pc_str)}"
    
    def _convert_to_vector(self, coverage_data: Dict) -> np.ndarray:
        """将覆盖数据转换为特征向量"""
        features = []
        
        # 1. 基本块命中次数特征
        for block_id in sorted(self.basic_blocks.keys()):
            hit_count = coverage_data.get('basic_blocks', {}).get(block_id, 0)
            features.append(hit_count)
        
        # 2. 指令类型特征
        common_instructions = [
            'auipc', 'lui', 'jal', 'jalr', 'beq', 'bne', 'blt', 'bge', 'bltu', 'bgeu',
            'lb', 'lh', 'lw', 'ld', 'lbu', 'lhu', 'lwu', 'sb', 'sh', 'sw', 'sd',
            'addi', 'slti', 'sltiu', 'xori', 'ori', 'andi', 'slli', 'srli', 'srai',
            'add', 'sub', 'sll', 'slt', 'sltu', 'xor', 'srl', 'sra', 'or', 'and',
            'csrrw', 'csrrs', 'csrrc', 'ecall', 'ebreak', 'mret', 'sret'
        ]
        
        for instr in common_instructions:
            count = coverage_data.get('instruction_types', {}).get(instr, 0)
            features.append(count)
        
        # 3. CSR访问特征
        for csr_type in ['csr_read', 'csr_write']:
            count = coverage_data.get('csr_accesses', {}).get(csr_type, 0)
            features.append(count)
        
        # 4. 特权模式特征
        for mode in ['M', 'S', 'U']:
            count = coverage_data.get('privilege_modes', {}).get(mode, 0)
            features.append(count)
        
        return np.array(features, dtype=np.float32)
    
    def update_basic_blocks_vocabulary(self, coverage_data_list: List[Dict]):
        """更新基本块词汇表"""
        all_blocks = set()
        
        for coverage_data in coverage_data_list:
            basic_blocks = coverage_data.get('basic_blocks', {})
            all_blocks.update(basic_blocks.keys())
        
        # 按字符串排序确保一致性
        sorted_blocks = sorted(all_blocks)
        self.basic_blocks = {block: idx for idx, block in enumerate(sorted_blocks)}
        
        logger.info(f"Updated basic blocks vocabulary: {len(self.basic_blocks)} blocks")

class IsolationForestTestSelector:
    """基于孤立森林的测试选择器 - 论文核心算法"""
    
    def __init__(self, contamination: float = 0.1, n_estimators: int = 100, random_state: int = 42):
        self.contamination = contamination  # 异常比例
        self.n_estimators = n_estimators
        self.random_state = random_state
        
        # 算法组件
        self.isolation_forest = IsolationForest(
            contamination=contamination,
            n_estimators=n_estimators,
            random_state=random_state,
            n_jobs=-1
        )
        self.scaler = StandardScaler()
        
        # 对比算法
        self.ocsvm = OneClassSVM(gamma='scale', nu=contamination)
        self.fitted = False
        
    def fit_and_select(self, test_representations: List[TestRepresentation], 
                      selection_ratio: float = 0.2) -> Tuple[List[str], Dict]:
        """拟合模型并选择测试"""
        if not test_representations:
            return [], {}
        
        # 准备数据
        X = np.vstack([tr.coverage_vector for tr in test_representations])
        test_names = [tr.test_name for tr in test_representations]
        
        logger.info(f"Feature matrix shape: {X.shape}")
        
        # 数据标准化
        X_scaled = self.scaler.fit_transform(X)
        
        # 拟合孤立森林
        logger.info("Fitting Isolation Forest...")
        start_time = time.time()
        self.isolation_forest.fit(X_scaled)
        fit_time_if = time.time() - start_time
        
        # 计算异常分数
        anomaly_scores = self.isolation_forest.decision_function(X_scaled)
        
        # 选择异常测试
        n_select = max(1, int(len(test_representations) * selection_ratio))
        selected_indices = np.argsort(anomaly_scores)[:n_select]  # 分数最低的是异常
        selected_tests = [test_names[i] for i in selected_indices]
        
        # 对比OCSVM方法
        logger.info("Fitting OCSVM for comparison...")
        start_time = time.time()
        self.ocsvm.fit(X_scaled)
        fit_time_ocsvm = time.time() - start_time
        
        ocsvm_scores = self.ocsvm.decision_function(X_scaled)
        ocsvm_selected_indices = np.argsort(ocsvm_scores)[:n_select]
        ocsvm_selected_tests = [test_names[i] for i in ocsvm_selected_indices]
        
        # 随机选择基线
        np.random.seed(self.random_state)
        random_indices = np.random.choice(len(test_names), n_select, replace=False)
        random_selected_tests = [test_names[i] for i in random_indices]
        
        selection_results = {
            'isolation_forest': {
                'selected_tests': selected_tests,
                'scores': anomaly_scores[selected_indices].tolist(),
                'fit_time': fit_time_if
            },
            'ocsvm': {
                'selected_tests': ocsvm_selected_tests,
                'scores': ocsvm_scores[ocsvm_selected_indices].tolist(),
                'fit_time': fit_time_ocsvm
            },
            'random': {
                'selected_tests': random_selected_tests,
                'scores': [0.0] * len(random_selected_tests),
                'fit_time': 0.0
            },
            'total_tests': len(test_representations),
            'selection_ratio': selection_ratio,
            'feature_dimensions': X.shape[1]
        }
        
        self.fitted = True
        logger.info(f"Test selection completed. Selected {n_select} out of {len(test_representations)} tests")
        
        return selected_tests, selection_results

class RTLCoveragePredictor:
    """RTL覆盖率预测器 - 验证表示质量"""
    
    def __init__(self):
        self.mlp = MLPClassifier(
            hidden_layer_sizes=(512, 256, 128, 64, 32),
            max_iter=1000,
            random_state=42,
            early_stopping=True,
            validation_fraction=0.1
        )
        self.scaler = StandardScaler()
        self.fitted = False
    
    def train_and_evaluate(self, test_representations: List[TestRepresentation],
                          rtl_coverage_data: Dict[str, Set[str]]) -> Dict:
        """训练并评估覆盖率预测模型"""
        # 准备训练数据
        X = []
        y_dict = {}
        test_names = []
        
        for tr in test_representations:
            X.append(tr.coverage_vector)
            test_names.append(tr.test_name)
        
        X = np.vstack(X)
        X_scaled = self.scaler.fit_transform(X)
        
        # 为每个覆盖点创建预测任务
        results = {}
        
        for cp_name, hitting_tests in rtl_coverage_data.items():
            if len(hitting_tests) < 10:  # 跳过太少样本的覆盖点
                continue
            
            # 创建二元标签
            y = np.array([1 if name in hitting_tests else 0 for name in test_names])
            
            if np.sum(y) < 5 or np.sum(y) > len(y) - 5:  # 跳过太不平衡的数据
                continue
            
            # 训练/测试分割
            n_train = int(0.8 * len(X_scaled))
            X_train, X_test = X_scaled[:n_train], X_scaled[n_train:]
            y_train, y_test = y[:n_train], y[n_train:]
            
            try:
                # 训练模型
                mlp = MLPClassifier(
                    hidden_layer_sizes=(128, 64, 32),
                    max_iter=500,
                    random_state=42
                )
                mlp.fit(X_train, y_train)
                
                # 预测和评估
                y_pred = mlp.predict(X_test)
                y_prob = mlp.predict_proba(X_test)[:, 1]
                
                accuracy = accuracy_score(y_test, y_pred)
                auc = roc_auc_score(y_test, y_prob) if len(np.unique(y_test)) > 1 else 0.5
                
                results[cp_name] = {
                    'accuracy': accuracy,
                    'auc': auc,
                    'positive_samples': np.sum(y),
                    'total_samples': len(y)
                }
                
            except Exception as e:
                logger.warning(f"Failed to train predictor for {cp_name}: {e}")
                continue
        
        # 汇总结果
        if results:
            avg_accuracy = np.mean([r['accuracy'] for r in results.values()])
            avg_auc = np.mean([r['auc'] for r in results.values()])
            
            summary = {
                'average_accuracy': avg_accuracy,
                'average_auc': avg_auc,
                'coverage_points_evaluated': len(results),
                'detailed_results': results
            }
            
            logger.info(f"RTL Coverage Prediction - Avg Accuracy: {avg_accuracy:.3f}, Avg AUC: {avg_auc:.3f}")
            return summary
        else:
            logger.warning("No coverage points could be evaluated")
            return {}

class CoverageConvergenceEvaluator:
    """覆盖率收敛评估器"""
    
    def __init__(self):
        pass
    
    def evaluate_selection_methods(self, test_representations: List[TestRepresentation],
                                 rtl_coverage_data: Dict[str, Set[str]],
                                 selection_results: Dict) -> Dict:
        """评估不同测试选择方法的效果"""
        evaluation_results = {}
        
        # 计算基线覆盖率
        all_test_names = [tr.test_name for tr in test_representations]
        all_covered_cps = set()
        for hitting_tests in rtl_coverage_data.values():
            if hitting_tests.intersection(set(all_test_names)):
                all_covered_cps.add(len(all_covered_cps))  # 简化的覆盖点计数
        
        baseline_coverage = len(all_covered_cps)
        
        # 评估每种选择方法
        for method_name, method_results in selection_results.items():
            if method_name in ['total_tests', 'selection_ratio', 'feature_dimensions']:
                continue
                
            selected_tests = set(method_results['selected_tests'])
            
            # 计算选中测试覆盖的CP数量
            covered_cps = 0
            for cp_name, hitting_tests in rtl_coverage_data.items():
                if hitting_tests.intersection(selected_tests):
                    covered_cps += 1
            
            coverage_ratio = covered_cps / max(len(rtl_coverage_data), 1)
            efficiency = coverage_ratio / len(selected_tests) * len(all_test_names)
            
            evaluation_results[method_name] = {
                'covered_coverage_points': covered_cps,
                'total_coverage_points': len(rtl_coverage_data),
                'coverage_ratio': coverage_ratio,
                'efficiency_score': efficiency,
                'selected_test_count': len(selected_tests),
                'fit_time': method_results.get('fit_time', 0.0)
            }
        
        return evaluation_results

class SpikeBasedTestSelectionSystem:
    """基于Spike的测试选择系统主控制器"""
    
    def __init__(self, config_file: str = "coverage_config.json"):
        self.config = self._load_config(config_file)
        
        # 组件初始化
        self.coverage_collector = SpikeStructuralCoverageCollector()
        self.test_selector = IsolationForestTestSelector()
        self.rtl_predictor = RTLCoveragePredictor()
        self.evaluator = CoverageConvergenceEvaluator()
        
        # 工作目录
        self.work_dir = Path("spike_test_selection_work")
        self.work_dir.mkdir(exist_ok=True)
        
        logger.info("Spike-based test selection system initialized")
    
    def _load_config(self, config_file: str) -> Dict:
        """加载配置"""
        try:
            if Path(config_file).exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                return {}
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            return {}
    
    def run_test_selection_pipeline(self, test_pool_dir: str, selection_ratio: float = 0.2) -> Dict:
        """运行完整的测试选择流水线"""
        logger.info("Starting test selection pipeline...")
        
        # 1. 收集测试表示
        logger.info("Phase 1: Collecting test representations...")
        test_representations = self._collect_all_test_representations(test_pool_dir)
        
        if not test_representations:
            logger.error("No valid test representations collected")
            return {}
        
        logger.info(f"Collected {len(test_representations)} test representations")
        
        # 2. 运行测试选择
        logger.info("Phase 2: Running test selection...")
        selected_tests, selection_results = self.test_selector.fit_and_select(
            test_representations, selection_ratio
        )
        
        # 3. 模拟RTL覆盖率数据（实际应用中需要真实数据）
        logger.info("Phase 3: Simulating RTL coverage data...")
        rtl_coverage_data = self._simulate_rtl_coverage(test_representations)
        
        # 4. 评估表示质量
        logger.info("Phase 4: Evaluating representation quality...")
        prediction_results = self.rtl_predictor.train_and_evaluate(
            test_representations, rtl_coverage_data
        )
        
        # 5. 评估选择效果
        logger.info("Phase 5: Evaluating selection effectiveness...")
        evaluation_results = self.evaluator.evaluate_selection_methods(
            test_representations, rtl_coverage_data, selection_results
        )
        
        # 6. 生成报告
        final_results = {
            'pipeline_summary': {
                'total_tests_analyzed': len(test_representations),
                'selection_ratio': selection_ratio,
                'selected_test_count': len(selected_tests),
                'feature_dimensions': test_representations[0].coverage_vector.shape[0]
            },
            'test_representations': {
                'collection_summary': self._summarize_representations(test_representations)
            },
            'selection_results': selection_results,
            'prediction_quality': prediction_results,
            'effectiveness_evaluation': evaluation_results,
            'recommended_method': self._recommend_best_method(evaluation_results)
        }
        
        # 保存结果
        self._save_results(final_results)
        
        # 生成可视化报告
        self._generate_visualization_report(final_results, test_representations)
        
        logger.info("Test selection pipeline completed successfully")
        return final_results
    
    def _collect_all_test_representations(self, test_pool_dir: str) -> List[TestRepresentation]:
        """收集所有测试的表示"""
        test_pool_path = Path(test_pool_dir)
        if not test_pool_path.exists():
            logger.error(f"Test pool directory {test_pool_dir} not found")
            return []
        
        # 查找所有ELF文件
        elf_files = list(test_pool_path.glob("**/*.elf"))
        if not elf_files:
            logger.warning(f"No ELF files found in {test_pool_dir}")
            return []
        
        logger.info(f"Found {len(elf_files)} ELF files")
        
        # 首次收集以建立基本块词汇表
        logger.info("Building basic blocks vocabulary...")
        sample_size = min(100, len(elf_files))
        sample_coverage_data = []
        
        for elf_file in elf_files[:sample_size]:
            test_name = elf_file.stem
            coverage_data = self.coverage_collector._run_spike_with_coverage(str(elf_file))
            if coverage_data:
                sample_coverage_data.append(coverage_data)
        
        # 更新基本块词汇表
        self.coverage_collector.update_basic_blocks_vocabulary(sample_coverage_data)
        
        # 收集所有测试表示
        test_representations = []
        for i, elf_file in enumerate(elf_files):
            if i % 100 == 0:
                logger.info(f"Processing test {i+1}/{len(elf_files)}")
            
            test_name = elf_file.stem
            representation = self.coverage_collector.collect_test_representation(
                str(elf_file), test_name
            )
            
            if representation is not None:
                test_representations.append(representation)
        
        logger.info(f"Successfully collected {len(test_representations)} test representations")
        return test_representations
    
    def _simulate_rtl_coverage(self, test_representations: List[TestRepresentation]) -> Dict[str, Set[str]]:
        """模拟RTL覆盖率数据"""
        # 实际应用中，这里应该是真实的RTL覆盖率数据
        # 这里我们基于测试表示生成模拟数据
        
        rtl_coverage = {}
        test_names = [tr.test_name for tr in test_representations]
        
        # 模拟不同稀有度的覆盖点
        for i in range(50):  # 50个模拟覆盖点
            rarity = np.random.exponential(0.3)  # 指数分布的稀有度
            hit_probability = max(0.01, min(0.8, 0.1 + rarity))
            
            hitting_tests = set()
            for test_name in test_names:
                if np.random.random() < hit_probability:
                    hitting_tests.add(test_name)
            
            rtl_coverage[f"cp_{i:03d}"] = hitting_tests
        
        return rtl_coverage
    
    def _summarize_representations(self, test_representations: List[TestRepresentation]) -> Dict:
        """汇总测试表示统计信息"""
        if not test_representations:
            return {}
        
        execution_times = [tr.execution_time for tr in test_representations]
        success_rate = sum(tr.spike_success for tr in test_representations) / len(test_representations)
        
        # 特征统计
        X = np.vstack([tr.coverage_vector for tr in test_representations])
        feature_stats = {
            'mean': np.mean(X, axis=0).tolist(),
            'std': np.std(X, axis=0).tolist(),
            'sparsity': np.mean(X == 0),
            'dimensions': X.shape[1]
        }
        
        return {
            'total_tests': len(test_representations),
            'avg_execution_time': np.mean(execution_times),
            'success_rate': success_rate,
            'feature_statistics': feature_stats
        }
    
    def _recommend_best_method(self, evaluation_results: Dict) -> str:
        """推荐最佳方法"""
        if not evaluation_results:
            return "isolation_forest"  # 默认推荐
        
        best_method = "isolation_forest"
        best_score = 0.0
        
        for method_name, results in evaluation_results.items():
            # 综合评分：覆盖率 + 效率 - 计算时间惩罚
            score = (results.get('coverage_ratio', 0) * 0.6 + 
                    results.get('efficiency_score', 0) * 0.3 - 
                    min(results.get('fit_time', 0) / 100, 0.1) * 0.1)
            
            if score > best_score:
                best_score = score
                best_method = method_name
        
        return best_method
    
    def _save_results(self, results: Dict):
        """保存结果"""
        results_file = self.work_dir / "test_selection_results.json"
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Results saved to {results_file}")
    
    def _generate_visualization_report(self, results: Dict, test_representations: List[TestRepresentation]):
        """生成可视化报告"""
        try:
            # 创建效果对比图
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
            
            # 1. 方法对比 - 覆盖率
            evaluation_results = results.get('effectiveness_evaluation', {})
            if evaluation_results:
                methods = list(evaluation_results.keys())
                coverage_ratios = [evaluation_results[m].get('coverage_ratio', 0) for m in methods]
                
                ax1.bar(methods, coverage_ratios)
                ax1.set_title('Coverage Ratio by Method')
                ax1.set_ylabel('Coverage Ratio')
                ax1.tick_params(axis='x', rotation=45)
            
            # 2. 方法对比 - 效率
            if evaluation_results:
                efficiency_scores = [evaluation_results[m].get('efficiency_score', 0) for m in methods]
                
                ax2.bar(methods, efficiency_scores)
                ax2.set_title('Efficiency Score by Method')
                ax2.set_ylabel('Efficiency Score')
                ax2.tick_params(axis='x', rotation=45)
            
            # 3. 计算时间对比
            if evaluation_results:
                fit_times = [evaluation_results[m].get('fit_time', 0) for m in methods]
                
                ax3.bar(methods, fit_times)
                ax3.set_title('Computation Time by Method')
                ax3.set_ylabel('Time (seconds)')
                ax3.tick_params(axis='x', rotation=45)
            
            # 4. 测试表示特征分布
            if test_representations:
                X = np.vstack([tr.coverage_vector for tr in test_representations])
                feature_means = np.mean(X, axis=0)
                
                ax4.hist(feature_means, bins=50, alpha=0.7)
                ax4.set_title('Feature Value Distribution')
                ax4.set_xlabel('Mean Feature Value')
                ax4.set_ylabel('Frequency')
            
            plt.tight_layout()
            
            # 保存图像
            plot_file = self.work_dir / "test_selection_analysis.png"
            plt.savefig(plot_file, dpi=300, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Visualization report saved to {plot_file}")
            
        except Exception as e:
            logger.error(f"Failed to generate visualization: {e}")

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Spike-based test selection system')
    parser.add_argument('--test-pool', required=True, help='Test pool directory containing ELF files')
    parser.add_argument('--selection-ratio', type=float, default=0.2, help='Test selection ratio')
    parser.add_argument('--config', default='coverage_config.json', help='Configuration file')
    parser.add_argument('--output-dir', default='spike_test_selection_work', help='Output directory')
    
    args = parser.parse_args()
    
    # 创建系统
    system = SpikeBasedTestSelectionSystem(args.config)
    system.work_dir = Path(args.output_dir)
    system.work_dir.mkdir(exist_ok=True)
    
    try:
        # 运行测试选择
        results = system.run_test_selection_pipeline(
            args.test_pool,
            args.selection_ratio
        )
        
        if results:
            # 打印主要结果
            print("\n=== Test Selection Results ===")
            print(f"Total tests analyzed: {results['pipeline_summary']['total_tests_analyzed']}")
            print(f"Selected tests: {results['pipeline_summary']['selected_test_count']}")
            print(f"Selection ratio: {results['pipeline_summary']['selection_ratio']:.1%}")
            
            effectiveness = results.get('effectiveness_evaluation', {})
            if effectiveness:
                print("\n=== Method Effectiveness ===")
                for method, metrics in effectiveness.items():
                    print(f"{method:15s}: Coverage={metrics.get('coverage_ratio', 0):.3f}, "
                          f"Efficiency={metrics.get('efficiency_score', 0):.3f}")
            
            recommended = results.get('recommended_method', 'isolation_forest')
            print(f"\nRecommended method: {recommended}")
            
            return 0
        else:
            print("Test selection failed")
            return 1
            
    except Exception as e:
        logger.error(f"Test selection error: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
