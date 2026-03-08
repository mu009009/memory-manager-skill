#!/usr/bin/env python3
# 🧠 Memory Manager Skill - 基础测试
# 测试核心功能是否正常工作

import os
import sys
import json
import tempfile
import shutil
from pathlib import Path

# 添加脚本目录到路径
script_dir = Path(__file__).parent.parent / "scripts"
sys.path.insert(0, str(script_dir))

def test_config_loading():
    """测试配置文件加载"""
    print("🔧 测试配置文件加载...")
    config_path = Path(__file__).parent.parent / "config" / "memory_config.json"
    
    if not config_path.exists():
        print("❌ 配置文件不存在")
        return False
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        required_keys = ['version', 'memory_system', 'startup_loading']
        for key in required_keys:
            if key not in config:
                print(f"❌ 配置缺少必要键: {key}")
                return False
        
        print(f"✅ 配置文件正常: {config['version']}")
        return True
    except Exception as e:
        print(f"❌ 配置文件加载失败: {e}")
        return False

def test_script_imports():
    """测试脚本文件存在"""
    print("📦 测试脚本文件...")
    
    scripts_to_test = [
        "memory_loader.py",
        "memory_archiver.py", 
        "index_builder.py",
        "setup_memory_system.py"
    ]
    
    all_passed = True
    for script_name in scripts_to_test:
        script_path = Path(__file__).parent.parent / "scripts" / script_name
        if script_path.exists():
            size = script_path.stat().st_size
            print(f"  ✅ {script_name} 存在 ({size} 字节)")
        else:
            print(f"  ❌ {script_name} 缺失")
            all_passed = False
    
    return all_passed

def test_memory_directory_creation():
    """测试记忆目录创建"""
    print("📁 测试记忆目录创建...")
    
    try:
        # 创建临时目录测试
        temp_dir = tempfile.mkdtemp(prefix="memory_test_")
        test_dirs = ["work", "system", "archive", "personal"]
        
        for dir_name in test_dirs:
            dir_path = os.path.join(temp_dir, dir_name)
            os.makedirs(dir_path, exist_ok=True)
            if os.path.exists(dir_path):
                print(f"  ✅ 创建目录: {dir_name}")
            else:
                print(f"  ❌ 创建目录失败: {dir_name}")
                return False
        
        # 清理临时目录
        shutil.rmtree(temp_dir)
        print("  ✅ 临时目录清理成功")
        return True
    except Exception as e:
        print(f"❌ 目录创建测试失败: {e}")
        return False

def test_readme_exists():
    """测试文档存在"""
    print("📖 测试文档文件...")
    
    required_docs = [
        "README.md",
        "SKILL.md", 
        "LICENSE",
        "CHANGELOG.md",
        "requirements.txt"
    ]
    
    base_dir = Path(__file__).parent.parent
    all_exist = True
    
    for doc in required_docs:
        doc_path = base_dir / doc
        if doc_path.exists():
            print(f"  ✅ {doc} 存在")
        else:
            print(f"  ❌ {doc} 缺失")
            all_exist = False
    
    return all_exist

def main():
    """运行所有测试"""
    print("=" * 50)
    print("🧠 Memory Manager Skill v1.0.0 - 测试套件")
    print("=" * 50)
    
    tests = [
        ("配置文件", test_config_loading),
        ("脚本导入", test_script_imports),
        ("目录创建", test_memory_directory_creation),
        ("文档检查", test_readme_exists)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🔍 运行测试: {test_name}")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"⚠️ 测试异常: {e}")
            results.append((test_name, False))
    
    # 输出总结
    print("\n" + "=" * 50)
    print("📊 测试结果总结:")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name:15} {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 通过率: {passed}/{total} ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n🎉 所有测试通过！Skill准备就绪。")
        return 0
    else:
        print(f"\n⚠️  有 {total-passed} 个测试失败，请检查。")
        return 1

if __name__ == "__main__":
    sys.exit(main())