#!/usr/bin/env python3
"""
简化的Spike源码覆盖率分析

验证基本的覆盖率编译和收集流程
"""

import os
import subprocess
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def test_spike_coverage_compilation():
    """测试Spike覆盖率编译"""
    
    spike_source = "/nfs/home/wuyuanlong/workspace/riscv-isa-sim"
    work_dir = Path("spike_coverage_test")
    work_dir.mkdir(exist_ok=True)
    
    print("🔧 测试Spike覆盖率编译...")
    
    try:
        # 检查是否已经编译过
        spike_bin = work_dir / "install" / "bin" / "spike"
        if spike_bin.exists():
            print(f"✅ 覆盖率版本Spike已存在: {spike_bin}")
            return True
        
        # 清理构建目录
        build_dir = work_dir / "build"
        if build_dir.exists():
            import shutil
            shutil.rmtree(build_dir)
        build_dir.mkdir(parents=True)
        
        install_dir = work_dir / "install"
        
        # 配置
        configure_cmd = [
            f"{spike_source}/configure",
            f"--prefix={install_dir.absolute()}",
            "CXXFLAGS=-g -O0 --coverage",
            "CFLAGS=-g -O0 --coverage",
            "LDFLAGS=--coverage"
        ]
        
        print(f"🔧 配置: {' '.join(configure_cmd)}")
        
        result = subprocess.run(
            configure_cmd,
            cwd=build_dir,
            capture_output=True,
            text=True,
            timeout=300
        )
        
        if result.returncode != 0:
            print(f"❌ 配置失败:")
            print(result.stderr)
            return False
        
        print("✅ 配置成功")
        
        # 编译
        print("🔧 开始编译...")
        make_cmd = ["make", "-j4"]
        
        result = subprocess.run(
            make_cmd,
            cwd=build_dir,
            capture_output=True,
            text=True,
            timeout=600
        )
        
        if result.returncode != 0:
            print(f"❌ 编译失败:")
            print(result.stderr[-1000:])  # 只显示最后1000字符
            return False
        
        print("✅ 编译成功")
        
        # 安装
        print("🔧 安装...")
        install_cmd = ["make", "install"]
        
        result = subprocess.run(
            install_cmd,
            cwd=build_dir,
            capture_output=True,
            text=True,
            timeout=300
        )
        
        if result.returncode != 0:
            print(f"❌ 安装失败:")
            print(result.stderr)
            return False
        
        print("✅ 安装成功")
        
        # 验证
        if spike_bin.exists():
            print(f"✅ 覆盖率版本Spike编译完成: {spike_bin}")
            return True
        else:
            print("❌ Spike二进制文件未找到")
            return False
            
    except Exception as e:
        print(f"❌ 编译过程异常: {e}")
        return False

def test_coverage_collection():
    """测试覆盖率收集"""
    
    work_dir = Path("spike_coverage_test").absolute()
    spike_bin = work_dir / "install" / "bin" / "spike"
    
    if not spike_bin.exists():
        print("❌ 覆盖率版本Spike不存在，请先运行编译测试")
        return False
    
    print("🔍 测试覆盖率收集...")
    
    # 测试文件
    test_elf = "/nfs/home/wuyuanlong/priv_selfcode/tools/hyp_test_framework/build/spike/rvh_test.elf"
    
    if not Path(test_elf).exists():
        print(f"❌ 测试文件不存在: {test_elf}")
        return False
    
    # 创建覆盖率输出目录
    coverage_dir = work_dir / "coverage_output"
    coverage_dir.mkdir(exist_ok=True)
    
    try:
        # 设置环境变量
        env = os.environ.copy()
        env["GCOV_PREFIX"] = str(coverage_dir)
        env["GCOV_PREFIX_STRIP"] = "0"
        
        # 运行测试
        cmd = [str(spike_bin), "--isa=rv64gc", test_elf]
        
        print(f"🔧 运行: {' '.join(cmd)}")
        print(f"📁 覆盖率输出: {coverage_dir}")
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60,
            env=env,
            cwd=coverage_dir
        )
        
        print(f"✅ 测试完成，返回码: {result.returncode}")
        
        # 检查覆盖率文件
        gcda_files = list(coverage_dir.rglob("*.gcda"))
        gcno_files = list(work_dir.rglob("*.gcno"))
        
        print(f"📊 生成的覆盖率数据文件:")
        print(f"  .gcda文件: {len(gcda_files)}")
        print(f"  .gcno文件: {len(gcno_files)}")
        
        # 显示一些文件
        for i, gcda_file in enumerate(gcda_files[:5]):
            print(f"    {i+1}. {gcda_file}")
        
        if gcda_files:
            print("✅ 覆盖率数据收集成功")
            return True
        else:
            print("⚠️ 未生成覆盖率数据文件")
            return False
            
    except Exception as e:
        print(f"❌ 覆盖率收集异常: {e}")
        return False

def test_coverage_report():
    """测试覆盖率报告生成"""
    
    work_dir = Path("spike_coverage_test")
    coverage_dir = work_dir / "coverage_output"
    
    print("📊 测试覆盖率报告生成...")
    
    try:
        # 检查gcov是否可用
        result = subprocess.run(["gcov", "--version"], capture_output=True, text=True)
        if result.returncode != 0:
            print("❌ gcov不可用")
            return False
        
        print("✅ gcov可用")
        
        # 查找gcno文件
        gcno_files = list(work_dir.rglob("*.gcno"))
        print(f"🔍 找到{len(gcno_files)}个.gcno文件")
        
        if not gcno_files:
            print("❌ 没有找到.gcno文件")
            return False
        
        # 尝试生成覆盖率报告
        for i, gcno_file in enumerate(gcno_files[:3]):  # 只测试前3个
            print(f"📊 处理: {gcno_file.name}")
            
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
                    print(f"  ✅ 成功: {result.stdout.strip()}")
                else:
                    print(f"  ⚠️ 失败: {result.stderr.strip()}")
                    
            except Exception as e:
                print(f"  ❌ 异常: {e}")
        
        # 检查gcovr
        result = subprocess.run(["gcovr", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ gcovr可用，尝试生成HTML报告...")
            
            html_output = work_dir / "coverage_report.html"
            
            cmd = [
                "gcovr",
                "--root", "/nfs/home/wuyuanlong/workspace/riscv-isa-sim",
                "--object-directory", str(coverage_dir),
                "--html", str(html_output),
                "--exclude", ".*test.*"
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if result.returncode == 0 and html_output.exists():
                print(f"✅ HTML报告生成成功: {html_output}")
            else:
                print(f"⚠️ HTML报告生成失败: {result.stderr}")
        else:
            print("⚠️ gcovr不可用，跳过HTML报告生成")
        
        return True
        
    except Exception as e:
        print(f"❌ 报告生成异常: {e}")
        return False

def main():
    """主函数"""
    
    print("🔍 Spike源码覆盖率分析 - 简化测试")
    print("=" * 60)
    
    # 1. 测试编译
    compile_success = test_spike_coverage_compilation()
    
    if not compile_success:
        print("❌ 编译测试失败，停止后续测试")
        return
    
    # 2. 测试覆盖率收集
    collection_success = test_coverage_collection()
    
    if not collection_success:
        print("❌ 覆盖率收集失败，停止后续测试")
        return
    
    # 3. 测试报告生成
    report_success = test_coverage_report()
    
    # 总结
    print("\n" + "=" * 60)
    print("📊 测试结果总结")
    print("=" * 60)
    print(f"编译测试: {'✅ 成功' if compile_success else '❌ 失败'}")
    print(f"覆盖率收集: {'✅ 成功' if collection_success else '❌ 失败'}")
    print(f"报告生成: {'✅ 成功' if report_success else '❌ 失败'}")
    
    if compile_success and collection_success and report_success:
        print("\n🎉 所有测试通过！Spike源码覆盖率分析系统可用")
    else:
        print("\n⚠️ 某些测试失败，需要进一步调试")

if __name__ == "__main__":
    main()
