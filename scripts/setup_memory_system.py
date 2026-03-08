#!/usr/bin/env python3
"""
记忆系统安装脚本
"""

import os
import sys
import shutil
import json
from pathlib import Path

def setup_memory_system(memory_root: str = None):
    """
    设置记忆系统
    
    Args:
        memory_root: 记忆根目录路径
    """
    if memory_root is None:
        # 默认使用当前工作目录下的memory/
        memory_root = os.path.join(os.getcwd(), 'memory')
    
    print(f"🚀 开始设置记忆系统，根目录: {memory_root}")
    
    # 1. 创建目录结构
    create_directory_structure(memory_root)
    
    # 2. 创建模板文件
    create_template_files(memory_root)
    
    # 3. 创建初始配置文件
    create_initial_config(memory_root)
    
    # 4. 创建初始索引
    create_initial_index(memory_root)
    
    # 5. 更新AGENTS.md (如果存在)
    update_agents_md(memory_root)
    
    # 6. 更新HEARTBEAT.md (如果存在)
    update_heartbeat_md(memory_root)
    
    print(f"✅ 记忆系统设置完成!")
    print(f"📁 根目录: {memory_root}")
    print(f"📋 下一步: 配置自动化任务和测试系统功能")

def create_directory_structure(memory_root: str):
    """创建目录结构"""
    directories = [
        'work',           # 工作记忆
        'system',         # 系统记忆
        'archive',        # 历史记忆
        'personal',       # 个人记忆 (隐私保护)
        'templates',      # 记忆模板
        'logs',           # 日志文件
        'backups'         # 备份文件
    ]
    
    for directory in directories:
        dir_path = os.path.join(memory_root, directory)
        os.makedirs(dir_path, exist_ok=True)
        print(f"📁 创建目录: {dir_path}")

def create_template_files(memory_root: str):
    """创建模板文件"""
    templates_dir = os.path.join(memory_root, 'templates')
    
    # 每日工作模板
    daily_template = """# YYYY-MM-DD 周X

## 🎯 今日目标
- [ ] 目标1
- [ ] 目标2

## 🚀 重要成果
1. **项目进展**：
   - 项目1：...
   - 项目2：...

2. **技能学习**：
   - 学习了...
   - 掌握了...

3. **系统优化**：
   - 优化了...
   - 修复了...

## 🔧 技术工作记录
### 代码开发
```语言
# 代码片段
```

### 配置变更
- 变更1：...
- 变更2：...

### 问题解决
- 问题：...
- 原因：...
- 解决：...
- 预防：...

## 🎮 长期目标追踪
### Open-Gi-Oh！进展
- 当前阶段：...
- 完成工作：...
- 下一步：...

### 其他项目
- 项目1：...
- 项目2：...

## 💬 重要对话和决策
### 与Claudius的讨论
- 主题：...
- 决策：...
- 行动计划：...

### 技术决策
- 决策：...
- 原因：...
- 影响：...

## 📊 系统状态
### 服务状态
- OpenClaw网关：✅ 正常
- HTTP服务器：✅ 正常
- Flask服务：✅ 正常

### 资源使用
- CPU：...%
- 内存：...MB
- 磁盘：...GB可用

## 🧠 思考和反思
### 成功经验
1. ...
2. ...

### 教训和改进
1. ...
2. ...

### 明日计划
1. ...
2. ...

---
**记录时间**：YYYY-MM-DD HH:MM
**记录者**：凤丹
**心情状态**：😊/😐/😠/😴

**系统暴君宣言**：零容忍工作遗漏！所有重要工作必须当天记录！ 🔥
"""
    
    # 周总结模板
    weekly_template = """# 📅 周总结 YYYY-WW (YYYY-MM-DD 至 YYYY-MM-DD)

## 📊 本周概览
**主题**：...
**关键词**：..., ..., ...
**总体评价**：✅ 成功 / ⚠️ 一般 / ❌ 困难

## 🎯 目标完成情况
### 已完成
1. ✅ 目标1：...
2. ✅ 目标2：...

### 进行中
1. 🔄 目标3：... (进度：...%)
2. 🔄 目标4：... (进度：...%)

### 未开始
1. ⏳ 目标5：... (推迟原因：...)
2. ⏳ 目标6：... (需要资源：...)

## 🚀 重要成果汇总
### 项目进展
1. **项目1**：
   - 完成：...
   - 进展：...
   - 下周计划：...

2. **项目2**：
   - 完成：...
   - 进展：...
   - 下周计划：...

## 📈 数据统计
### 时间分配
- 项目开发：...小时 (...%)
- 系统维护：...小时 (...%)
- 学习研究：...小时 (...%)
- 其他：...小时 (...%)

## 🧩 模式识别
### 高效工作模式
1. 模式1：... (效果：...)
2. 模式2：... (效果：...)

### 低效或问题模式
1. 问题1：... (影响：..., 改进：...)
2. 问题2：... (影响：..., 改进：...)

## 🎯 下周重点
### 优先级1 (必须完成)
1. ...
2. ...

### 优先级2 (应该完成)
1. ...
2. ...

## 🏆 本周亮点
1. **最大成就**：...
2. **最有价值技能**：...
3. **最重要学习**：...
4. **最佳协作**：...

---
**总结时间**：YYYY-MM-DD HH:MM
**总结者**：凤丹

**系统暴君宣言**：零容忍周度混乱！每周必须总结、反思、改进！ 🔥
"""
    
    templates = {
        'daily_work_template.md': daily_template,
        'weekly_summary_template.md': weekly_template,
        'monthly_review_template.md': '# 📅 月总结 YYYY-MM\n\n（月总结模板）',
        'annual_review_template.md': '# 📅 年总结 YYYY\n\n（年总结模板）'
    }
    
    for filename, content in templates.items():
        file_path = os.path.join(templates_dir, filename)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"📄 创建模板: {file_path}")

def create_initial_config(memory_root: str):
    """创建初始配置文件"""
    config = {
        "version": "1.0.0",
        "memory_system": {
            "root_directory": os.path.relpath(memory_root, os.getcwd()),
            "auto_create_dirs": True
        },
        "startup_loading": {
            "max_files": 10,
            "recent_days": 7
        },
        "runtime_retrieval": {
            "max_results": 5,
            "relevance_threshold": 0.3
        }
    }
    
    config_dir = os.path.join(os.path.dirname(__file__), '../config')
    os.makedirs(config_dir, exist_ok=True)
    
    config_file = os.path.join(config_dir, 'memory_config.json')
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    
    print(f"⚙️  创建配置文件: {config_file}")

def create_initial_index(memory_root: str):
    """创建初始索引"""
    index_file = os.path.join(memory_root, 'memory_index.json')
    
    index = {
        "version": "1.0.0",
        "created_at": "2026-03-07T10:30:00+08:00",
        "last_updated": "2026-03-07T10:30:00+08:00",
        "total_files": 0,
        "index_strategy": "关键词 + 语义标签",
        "files": [],
        "categories": {
            "projects": ["Open-Gi-Oh！", "奇华幻相", "凤丹工作室"],
            "technologies": ["记忆系统", "自动化", "进化机制", "Skill开发"],
            "skills": ["Skill Creator", "系统管理", "项目开发", "问题解决"]
        },
        "search_aliases": {
            "进化": ["进化机制", "evolution", "行为优化"],
            "记忆": ["记忆系统", "memory", "回忆", "加载"],
            "Open-Gi-Oh": ["Open-Gi-Oh！", "游戏王", "卡牌对战", "Agent游戏"]
        }
    }
    
    with open(index_file, 'w', encoding='utf-8') as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
    
    print(f"🏷️  创建索引文件: {index_file}")

def update_agents_md(memory_root: str):
    """更新AGENTS.md文件"""
    agents_md_path = os.path.join(os.path.dirname(memory_root), 'AGENTS.md')
    
    if not os.path.exists(agents_md_path):
        print(f"⚠️  AGENTS.md文件不存在: {agents_md_path}")
        return
    
    # 读取现有内容
    with open(agents_md_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已包含记忆协议
    if '## 🧠 记忆加载协议' in content:
        print("✅ AGENTS.md已包含记忆协议，无需更新")
        return
    
    # 添加记忆协议
    memory_protocol = """
## 🧠 记忆加载协议

### 协议生效时间：2026-03-07

### 核心原则
1. **启动时完整加载**：建立基础上下文，了解"我是谁"和"最近在做什么"
2. **运行时语义检索**：用户需要回忆时，精准匹配相关记忆
3. **分层组织**：日→周→月→季→年，逐级抽象和压缩

### 启动时加载规则
每次会话启动时，按优先级加载：
1. 最近7天的每日工作记忆
2. 最近的周总结、月总结、年总结
3. 系统记忆和核心记忆文件

### 文件组织
```
memory/
├── work/              # 工作记忆 (启动时加载)
├── system/           # 系统记忆
├── archive/          # 历史记忆
├── personal/         # 个人记忆 (隐私保护)
└── memory_index.json # 记忆检索索引
```

### 使用Memory Manager Skill
当需要记忆管理功能时，使用Memory Manager Skill：
- 启动时自动加载相关记忆
- 运行时智能检索历史信息
- 自动归档和总结记忆内容
"""
    
    # 找到合适的位置插入
    if '## 🎭 凤丹人设保持协议' in content:
        # 在人设协议后插入
        parts = content.split('## 🎭 凤丹人设保持协议', 1)
        new_content = parts[0] + '## 🎭 凤丹人设保持协议' + parts[1].replace('\n## ', '\n' + memory_protocol + '\n## ', 1)
    else:
        # 在文件末尾添加
        new_content = content.rstrip() + '\n\n' + memory_protocol
    
    # 写回文件
    with open(agents_md_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print(f"📝 更新AGENTS.md: 添加记忆加载协议")

def update_heartbeat_md(memory_root: str):
    """更新HEARTBEAT.md文件"""
    heartbeat_md_path = os.path.join(os.path.dirname(memory_root), 'HEARTBEAT.md')
    
    if not os.path.exists(heartbeat_md_path):
        print(f"⚠️  HEARTBEAT.md文件不存在: {heartbeat_md_path}")
        return
    
    # 读取现有内容
    with open(heartbeat_md_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已包含记忆检查
    if '记忆系统检查' in content:
        print("✅ HEARTBEAT.md已包含记忆检查，无需更新")
        return
    
    # 添加记忆检查项
    memory_check = """
# 记忆系统检查
- [ ] 记忆文件完整性检查
- [ ] 索引更新状态检查
- [ ] 自动归档任务检查
- [ ] 记忆加载功能验证
- [ ] 检索功能测试
"""
    
    # 在文件末尾添加
    new_content = content.rstrip() + '\n\n' + memory_check
    
    # 写回文件
    with open(heartbeat_md_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print(f"📝 更新HEARTBEAT.md: 添加记忆系统检查项")

def main():
    """命令行入口点"""
    import argparse
    
    parser = argparse.ArgumentParser(description='记忆系统安装脚本')
    parser.add_argument('--root', help='记忆根目录路径 (默认为./memory/)')
    parser.add_argument('--no-agents-update', action='store_true', help='不更新AGENTS.md')
    parser.add_argument('--no-heartbeat-update', action='store_true', help='不更新HEARTBEAT.md')
    
    args = parser.parse_args()
    
    try:
        setup_memory_system(args.root)
        print("\n🎉 记忆系统安装完成!")
        print("\n📋 下一步操作:")
        print("1. 测试记忆加载功能: python3 scripts/memory_loader.py --mode startup")
        print("2. 测试记忆搜索功能: python3 scripts/memory_loader.py --mode search --query '进化机制'")
        print("3. 设置自动化任务: 配置cron任务运行 memory_archiver.py")
        print("4. 集成到日常工作中: 使用模板记录每日工作")
        
    except Exception as e:
        print(f"❌ 安装失败: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()