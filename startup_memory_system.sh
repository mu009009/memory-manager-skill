#!/bin/bash
# 🧠 Memory Manager Skill 启动脚本
# 自动设置和初始化记忆系统

set -e

echo "🧠 启动 Memory Manager Skill v1.1.0..."

# 获取workspace根目录
WORKSPACE_ROOT="/root/.openclaw/workspace"
SKILL_DIR="$WORKSPACE_ROOT/memory-manager-skill"
MEMORY_ROOT="$WORKSPACE_ROOT/memory"

echo "📁 Workspace: $WORKSPACE_ROOT"
echo "📁 Skill目录: $SKILL_DIR"
echo "📁 Memory根目录: $MEMORY_ROOT"

# 1. 检查依赖
echo "🔍 检查Python依赖..."
python3 -c "import json, os, sys, shutil, re, datetime, pathlib" 2>/dev/null || {
    echo "⚠️ 缺少Python依赖，尝试安装..."
    pip3 install -r "$SKILL_DIR/requirements.txt" 2>/dev/null || echo "❌ 依赖安装失败，继续..."
}

# 2. 设置记忆系统（如果不存在）
if [ ! -f "$MEMORY_ROOT/memory_index.json" ]; then
    echo "📁 设置记忆系统..."
    cd "$SKILL_DIR"
    python3 scripts/setup_memory_system.py --root "$MEMORY_ROOT" 2>/dev/null || {
        echo "⚠️ 设置脚本可能有问题，手动创建目录..."
        mkdir -p "$MEMORY_ROOT"/{work,system,archive,personal,templates,logs,backups}
    }
else
    echo "✅ 记忆系统已存在"
fi

# 3. 重建记忆索引
echo "🔍 重建记忆索引..."
cd "$SKILL_DIR"
python3 scripts/index_builder.py --root "$MEMORY_ROOT" --rebuild 2>&1 | grep -E "(✅|❌|⚠️|🔍)" || true

# 4. 检查记忆文件位置（修复旧版本问题）
echo "🔧 检查记忆文件位置..."
if [ -f "$MEMORY_ROOT/2026-*.md" ] 2>/dev/null; then
    echo "⚠️ 发现根目录记忆文件，移动到work/目录..."
    mv "$MEMORY_ROOT/2026-"*.md "$MEMORY_ROOT/work/" 2>/dev/null || true
    mv "$MEMORY_ROOT/2025-"*.md "$MEMORY_ROOT/work/" 2>/dev/null || true
    echo "✅ 记忆文件位置修复完成"
fi

# 5. 执行自动归档（如果今天未归档）
TODAY=$(date +"%Y-%m-%d")
if [ ! -f "$MEMORY_ROOT/work/$TODAY.md" ]; then
    echo "📅 创建今日记忆文件..."
    cp "$SKILL_DIR/memory/templates/daily_work_template.md" "$MEMORY_ROOT/work/$TODAY.md" 2>/dev/null || {
        echo "# 🧠 工作记忆 - $TODAY" > "$MEMORY_ROOT/work/$TODAY.md"
        echo "" >> "$MEMORY_ROOT/work/$TODAY.md"
        echo "## 📋 今日计划" >> "$MEMORY_ROOT/work/$TODAY.md"
        echo "" >> "$MEMORY_ROOT/work/$TODAY.md"
        echo "## 📝 工作记录" >> "$MEMORY_ROOT/work/$TODAY.md"
    }
fi

# 6. 检查cron任务
echo "⏰ 检查自动化任务..."
if [ -f "$SKILL_DIR/cron/setup_cron.sh" ]; then
    echo "📅 发现cron配置脚本"
    chmod +x "$SKILL_DIR/cron/setup_cron.sh" 2>/dev/null
fi

echo "🎉 Memory Manager Skill 启动完成!"
echo "📊 记忆统计:"
find "$MEMORY_ROOT/work" -name "*.md" -type f 2>/dev/null | wc -l | xargs echo "  工作记忆文件:"
find "$MEMORY_ROOT/archive" -name "*.md" -type f 2>/dev/null | wc -l | xargs echo "  归档记忆文件:"
ls -la "$MEMORY_ROOT/memory_index.json" 2>/dev/null | awk '{print "  索引文件大小: "$5" bytes"}'

echo ""
echo "🚀 系统暴君宣言: 记忆是工作的基石！零容忍记忆丢失！🔥"