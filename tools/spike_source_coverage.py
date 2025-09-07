#!/usr/bin/env python3
"""
Spike源码覆盖率分析系统

分析测试用例对Spike模拟器源代码的覆盖率，帮助了解：
1. 测试覆盖了Spike的哪些功能模块
2. Spike中未被测试覆盖的代码路径  
3. 改进测试用例的方向
"""

import os
import subprocess
import json
import logging
import shutil
import tempfile
from pathlib import Path
from typing import Dict, List, Set, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)

class SpikeSourceCoverageAnalyzer:
    """Spike源码覆盖率分析器"""
    
    def __init__(self, spike_source_dir: str = None, work_dir: str = None):
        self.spike_source_dir = spike_source_dir or self._find_spike_source()
        self.work_dir = Path(work_dir) if work_dir else Path("spike_coverage_work")
        self.work_dir.mkdir(exist_ok=True)
        
        # 覆盖率输出目录
        self.coverage_dir = self.work_dir / "coverage_data"
        self.coverage_dir.mkdir(exist_ok=True)
        
        # 编译输出目录
        self.build_dir = self.work_dir / "spike_coverage_build"
        self.build_dir.mkdir(exist_ok=True)
        
        logger.info(f"Spike源码目录: {self.spike_source_dir}")
        logger.info(f"工作目录: {self.work_dir}")
    
    def _find_spike_source(self) -> str:
        """查找Spike源码目录"""
        possible_paths = [
            "/nfs/home/wuyuanlong/riscv-gnu-toolchain/spike",
            "/nfs/home/wuyuanlong/workspace/riscv-isa-sim",
            "/nfs/home/wuyuanlong/project/force-riscv/external/riscv-isa-sim",
            "riscv-isa-sim",
            "../riscv-isa-sim"
        ]
        
        for path in possible_paths:
            if Path(path).exists() and (Path(path) / "spike_main").exists():
                return str(Path(path).absolute())
        
        raise FileNotFoundError("找不到Spike源码目录，请指定spike_source_dir参数")
    
    def compile_spike_with_coverage(self) -> bool:
        """编译支持覆盖率的Spike版本"""
        logger.info("编译支持覆盖率的Spike版本...")
        
        try:
            # 清理构建目录
            if self.build_dir.exists():
                shutil.rmtree(self.build_dir)
            self.build_dir.mkdir(parents=True)
            
            # 直接在源码目录构建（避免复制大量文件）
            source_build_dir = Path(self.spike_source_dir)
            
            # 检查configure脚本
            configure_script = source_build_dir / "configure"
            if not configure_script.exists():
                logger.error(f"configure脚本不存在: {configure_script}")
                return False
            
            # 配置构建参数（启用覆盖率）
            configure_cmd = [
                str(configure_script),
                f"--prefix={self.build_dir / 'install'}",
                "CXXFLAGS=-g -O0 --coverage -fprofile-arcs -ftest-coverage",
                "CFLAGS=-g -O0 --coverage -fprofile-arcs -ftest-coverage", 
                "LDFLAGS=--coverage"
            ]
            
            logger.info(f"配置命令: {' '.join(configure_cmd)}")
            
            # 运行configure
            result = subprocess.run(
                configure_cmd,
                cwd=self.build_dir,  # 在构建目录运行configure
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.returncode != 0:
                logger.error(f"configure失败: {result.stderr}")
                return False
            
            # 编译
            logger.info("开始编译Spike...")
            make_cmd = ["make", "-j", str(os.cpu_count() or 4)]
            
            result = subprocess.run(
                make_cmd,
                cwd=self.build_dir,  # 在构建目录编译
                capture_output=True,
                text=True,
                timeout=600
            )
            
            if result.returncode != 0:
                logger.error(f"编译失败: {result.stderr}")
                return False
            
            # 安装
            logger.info("安装Spike...")
            install_cmd = ["make", "install"]
            
            result = subprocess.run(
                install_cmd,
                cwd=self.build_dir,  # 在构建目录安装
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.returncode != 0:
                logger.error(f"安装失败: {result.stderr}")
                return False
            
            logger.info("✅ Spike覆盖率版本编译完成")
            return True
            
        except Exception as e:
            logger.error(f"编译过程出错: {e}")
            return False
    
    def run_test_with_coverage(self, test_elf: str, test_name: str = "test") -> bool:
        """使用覆盖率版本的Spike运行测试"""
        logger.info(f"使用覆盖率Spike运行测试: {test_elf}")
        
        try:
            # 覆盖率Spike路径
            spike_path = self.build_dir / "install" / "bin" / "spike"
            
            if not spike_path.exists():
                logger.error(f"覆盖率Spike不存在: {spike_path}")
                return False
            
            # 设置覆盖率数据目录
            test_coverage_dir = self.coverage_dir / test_name
            test_coverage_dir.mkdir(exist_ok=True)
            
            # 设置环境变量
            env = os.environ.copy()
            env["GCOV_PREFIX"] = str(test_coverage_dir)
            env["GCOV_PREFIX_STRIP"] = "0"
            
            # 运行测试
            cmd = [str(spike_path), "--isa=rv64gc", test_elf]
            
            logger.info(f"运行命令: {' '.join(cmd)}")
            logger.info(f"覆盖率输出目录: {test_coverage_dir}")
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60,
                env=env,
                cwd=test_coverage_dir  # 确保gcda文件生成在正确位置
            )
            
            logger.info(f"测试完成，返回码: {result.returncode}")
            
            # 检查是否生成了覆盖率数据文件
            gcda_files = list(test_coverage_dir.rglob("*.gcda"))
            logger.info(f"生成的覆盖率数据文件: {len(gcda_files)}")
            
            for gcda_file in gcda_files[:5]:  # 显示前几个文件
                logger.info(f"  {gcda_file}")
            
            return len(gcda_files) > 0
            
        except Exception as e:
            logger.error(f"运行测试失败: {e}")
            return False
    
    def generate_coverage_report(self, test_name: str = "test") -> Dict:
        """生成覆盖率报告"""
        logger.info(f"生成覆盖率报告: {test_name}")
        
        try:
            test_coverage_dir = self.coverage_dir / test_name
            source_build_dir = self.build_dir / "spike_source"
            
            # 使用gcov生成覆盖率报告
            coverage_data = {}
            
            # 查找所有.gcda文件
            gcda_files = list(test_coverage_dir.rglob("*.gcda"))
            logger.info(f"处理{len(gcda_files)}个覆盖率数据文件")
            
            if not gcda_files:
                logger.warning("没有找到覆盖率数据文件")
                return {}
            
            # 使用gcovr生成报告（如果可用）
            gcovr_report = self._generate_gcovr_report(test_coverage_dir, source_build_dir)
            if gcovr_report:
                coverage_data["gcovr_report"] = gcovr_report
            
            # 使用gcov生成详细报告
            gcov_report = self._generate_gcov_report(test_coverage_dir, source_build_dir)
            if gcov_report:
                coverage_data["gcov_report"] = gcov_report
            
            # 分析覆盖的模块
            module_analysis = self._analyze_covered_modules(gcda_files)
            coverage_data["module_analysis"] = module_analysis
            
            # 保存报告
            report_file = self.work_dir / f"{test_name}_coverage_report.json"
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(coverage_data, f, indent=2, ensure_ascii=False, default=str)
            
            logger.info(f"覆盖率报告已保存: {report_file}")
            return coverage_data
            
        except Exception as e:
            logger.error(f"生成覆盖率报告失败: {e}")
            return {}
    
    def _generate_gcovr_report(self, coverage_dir: Path, source_dir: Path) -> Dict:
        """使用gcovr生成覆盖率报告"""
        try:
            # 检查gcovr是否可用
            result = subprocess.run(["gcovr", "--version"], capture_output=True, text=True)
            if result.returncode != 0:
                logger.warning("gcovr不可用，跳过gcovr报告生成")
                return {}
            
            # 生成JSON格式报告
            json_output = coverage_dir / "coverage_report.json"
            html_output = coverage_dir / "coverage_report.html"
            
            cmd = [
                "gcovr",
                "--root", str(source_dir),
                "--object-directory", str(coverage_dir),
                "--json", str(json_output),
                "--html", str(html_output),
                "--html-details",
                "--exclude", ".*test.*",  # 排除测试文件
                "--exclude", ".*external.*"  # 排除外部依赖
            ]
            
            logger.info(f"运行gcovr: {' '.join(cmd)}")
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if result.returncode == 0 and json_output.exists():
                with open(json_output, 'r') as f:
                    report_data = json.load(f)
                
                logger.info(f"✅ gcovr报告生成成功: {html_output}")
                return {
                    "json_file": str(json_output),
                    "html_file": str(html_output),
                    "data": report_data
                }
            else:
                logger.warning(f"gcovr报告生成失败: {result.stderr}")
                return {}
                
        except Exception as e:
            logger.error(f"gcovr报告生成异常: {e}")
            return {}
    
    def _generate_gcov_report(self, coverage_dir: Path, source_dir: Path) -> Dict:
        """使用gcov生成覆盖率报告"""
        try:
            gcov_data = {
                "covered_files": [],
                "summary": {},
                "details": {}
            }
            
            # 查找所有.gcno文件（编译时生成）
            gcno_files = list(source_dir.rglob("*.gcno"))
            logger.info(f"找到{len(gcno_files)}个gcno文件")
            
            for gcno_file in gcno_files:
                try:
                    # 运行gcov
                    cmd = [
                        "gcov",
                        "-b",  # 分支覆盖率
                        "-c",  # 函数调用覆盖率
                        str(gcno_file)
                    ]
                    
                    result = subprocess.run(
                        cmd,
                        capture_output=True,
                        text=True,
                        cwd=coverage_dir,
                        timeout=30
                    )
                    
                    if result.returncode == 0:
                        # 解析gcov输出
                        coverage_info = self._parse_gcov_output(result.stdout)
                        if coverage_info:
                            gcov_data["covered_files"].append(coverage_info)
                
                except Exception as e:
                    logger.debug(f"处理{gcno_file}失败: {e}")
                    continue
            
            # 计算总体统计
            if gcov_data["covered_files"]:
                total_lines = sum(f.get("total_lines", 0) for f in gcov_data["covered_files"])
                covered_lines = sum(f.get("covered_lines", 0) for f in gcov_data["covered_files"])
                
                gcov_data["summary"] = {
                    "total_files": len(gcov_data["covered_files"]),
                    "total_lines": total_lines,
                    "covered_lines": covered_lines,
                    "line_coverage": (covered_lines / total_lines * 100) if total_lines > 0 else 0
                }
            
            return gcov_data
            
        except Exception as e:
            logger.error(f"gcov报告生成异常: {e}")
            return {}
    
    def _parse_gcov_output(self, output: str) -> Dict:
        """解析gcov输出"""
        try:
            lines = output.strip().split('\n')
            
            for line in lines:
                if ":" in line and "%" in line:
                    # 解析类似 "Lines executed:85.71% of 7" 的行
                    if "Lines executed:" in line:
                        parts = line.split()
                        percentage = float(parts[1].replace('%', ''))
                        total = int(parts[3])
                        covered = int(total * percentage / 100)
                        
                        return {
                            "line_coverage": percentage,
                            "total_lines": total,
                            "covered_lines": covered
                        }
            
            return {}
            
        except Exception as e:
            logger.debug(f"解析gcov输出失败: {e}")
            return {}
    
    def _analyze_covered_modules(self, gcda_files: List[Path]) -> Dict:
        """分析覆盖的模块"""
        try:
            module_stats = {}
            
            for gcda_file in gcda_files:
                # 从文件路径推断模块名
                relative_path = gcda_file.relative_to(self.coverage_dir)
                path_parts = relative_path.parts
                
                # 提取模块信息
                if len(path_parts) > 1:
                    module_name = path_parts[-1].replace('.gcda', '')
                    
                    if module_name not in module_stats:
                        module_stats[module_name] = {
                            "files": [],
                            "file_count": 0
                        }
                    
                    module_stats[module_name]["files"].append(str(gcda_file))
                    module_stats[module_name]["file_count"] += 1
            
            return {
                "total_modules": len(module_stats),
                "modules": module_stats
            }
            
        except Exception as e:
            logger.error(f"模块分析失败: {e}")
            return {}
    
    def analyze_test_suite(self, test_files: List[str]) -> Dict:
        """分析整个测试套件的覆盖率"""
        logger.info("分析测试套件覆盖率...")
        
        suite_results = {
            "test_results": {},
            "combined_coverage": {},
            "analysis_time": datetime.now().isoformat()
        }
        
        # 1. 确保Spike已编译
        if not (self.build_dir / "install" / "bin" / "spike").exists():
            logger.info("编译覆盖率版本的Spike...")
            if not self.compile_spike_with_coverage():
                return {"error": "Spike编译失败"}
        
        # 2. 运行每个测试
        for i, test_file in enumerate(test_files):
            test_name = f"test_{i}_{Path(test_file).stem}"
            logger.info(f"运行测试 {i+1}/{len(test_files)}: {test_name}")
            
            # 运行测试
            success = self.run_test_with_coverage(test_file, test_name)
            
            if success:
                # 生成覆盖率报告
                coverage_report = self.generate_coverage_report(test_name)
                suite_results["test_results"][test_name] = {
                    "test_file": test_file,
                    "success": True,
                    "coverage_report": coverage_report
                }
            else:
                suite_results["test_results"][test_name] = {
                    "test_file": test_file,
                    "success": False,
                    "error": "测试运行失败"
                }
        
        # 3. 生成组合覆盖率报告
        suite_results["combined_coverage"] = self._generate_combined_report()
        
        # 4. 保存结果
        suite_report_file = self.work_dir / "test_suite_coverage_report.json"
        with open(suite_report_file, 'w', encoding='utf-8') as f:
            json.dump(suite_results, f, indent=2, ensure_ascii=False, default=str)
        
        logger.info(f"测试套件覆盖率报告已保存: {suite_report_file}")
        return suite_results
    
    def _generate_combined_report(self) -> Dict:
        """生成组合覆盖率报告"""
        try:
            # 使用gcovr生成所有测试的组合报告
            combined_html = self.work_dir / "combined_coverage_report.html"
            
            cmd = [
                "gcovr",
                "--root", str(self.spike_source_dir),  # 使用原始源码目录
                "--object-directory", str(self.coverage_dir),
                "--html", str(combined_html),
                "--html-details",
                "--exclude", ".*test.*",
                "--exclude", ".*external.*"
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.returncode == 0:
                return {
                    "html_report": str(combined_html),
                    "success": True
                }
            else:
                return {
                    "error": result.stderr,
                    "success": False
                }
                
        except Exception as e:
            return {
                "error": str(e),
                "success": False
            }


def demo_spike_coverage_analysis():
    """演示Spike源码覆盖率分析"""
    
    print("🔍 Spike源码覆盖率分析演示")
    print("=" * 60)
    
    # 设置日志
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    
    try:
        # 创建分析器
        analyzer = SpikeSourceCoverageAnalyzer()
        
        # 测试文件列表
        test_files = [
            "/nfs/home/wuyuanlong/priv_selfcode/tools/hyp_test_framework/build/spike/rvh_test.elf"
        ]
        
        # 检查测试文件
        existing_tests = [f for f in test_files if Path(f).exists()]
        
        if not existing_tests:
            print("❌ 没有找到可用的测试文件")
            print("请先编译测试:")
            print("cd /nfs/home/wuyuanlong/priv_selfcode/tools/hyp_test_framework")
            print("make PLAT=spike CROSS_COMPILE=riscv64-unknown-elf- -j")
            return
        
        print(f"📁 找到{len(existing_tests)}个测试文件")
        for test_file in existing_tests:
            print(f"  {test_file}")
        
        # 运行分析
        results = analyzer.analyze_test_suite(existing_tests)
        
        # 显示结果摘要
        print("\n" + "="*60)
        print("📊 Spike源码覆盖率分析结果")
        print("="*60)
        
        test_results = results.get("test_results", {})
        successful_tests = sum(1 for r in test_results.values() if r.get("success"))
        
        print(f"✅ 成功运行的测试: {successful_tests}/{len(test_results)}")
        
        # 显示每个测试的覆盖率
        for test_name, result in test_results.items():
            if result.get("success"):
                coverage_report = result.get("coverage_report", {})
                gcov_report = coverage_report.get("gcov_report", {})
                summary = gcov_report.get("summary", {})
                
                if summary:
                    line_coverage = summary.get("line_coverage", 0)
                    covered_files = summary.get("total_files", 0)
                    print(f"  {test_name}: {line_coverage:.1f}% 行覆盖率, {covered_files}个文件")
                else:
                    print(f"  {test_name}: 覆盖率数据收集中...")
            else:
                print(f"  {test_name}: ❌ 运行失败")
        
        # 显示组合报告信息
        combined_coverage = results.get("combined_coverage", {})
        if combined_coverage.get("success"):
            print(f"\n📈 组合覆盖率报告: {combined_coverage.get('html_report')}")
        
        print(f"\n📄 详细报告: {analyzer.work_dir}/test_suite_coverage_report.json")
        
    except Exception as e:
        print(f"❌ 分析过程出错: {e}")
        logger.exception("详细错误信息:")


if __name__ == "__main__":
    demo_spike_coverage_analysis()
