#!/bin/bash
# ⏰ Memory Manager Skill Cron自动化任务设置
# 自动设置每日归档、每周总结、每月回顾任务

set -e

echo "⏰ 设置Memory Manager Skill自动化任务..."

WORKSPACE_ROOT="/root/.openclaw/workspace"
SKILL_DIR="$WORKSPACE_ROOT/memory-manager-skill"
MEMORY_ROOT="$WORKSPACE_ROOT/memory"
CRON_USER="root"

# 1. 每日归档任务 (23:55执行)
DAILY_CRON="55 23 * * * cd $SKILL_DIR && python3 scripts/memory_archiver.py --root $MEMORY_ROOT --daily 2>&1 | logger -t memory-manager-daily"
echo "📅 设置每日归档任务 (23:55)..."
(crontab -l 2>/dev/null | grep -v "memory-manager-daily"; echo "$DAILY_CRON") | crontab - 2>/dev/null || echo "⚠️ 可能需要root权限"

# 2. 每周总结任务 (周日23:50执行)
WEEKLY_CRON="50 23 * * 0 cd $SKILL_DIR && python3 scripts/memory_archiver.py --root $MEMORY_ROOT --weekly 2>&1 | logger -t memory-manager-weekly"
echo "📅 设置每周总结任务 (周日23:50)..."
(crontab -l 2>/dev/null | grep -v "memory-manager-weekly"; echo "$WEEKLY_CRON") | crontab - 2>/dev/null || echo "⚠️ 可能需要root权限"

# 3. 每月回顾任务 (每月1日23:45执行)
MONTHLY_CRON="45 23 1 * * cd $SKILL_DIR && python3 scripts/memory_archiver.py --root $MEMORY_ROOT --monthly 2>&1 | logger -t memory-manager-monthly"
echo "📅 设置每月回顾任务 (每月1日23:45)..."
(crontab -l 2>/dev/null | grep -v "memory-manager-monthly"; echo "$MONTHLY_CRON") | crontab - 2>/dev/null || echo "⚠️ 可能需要root权限"

# 4. 索引更新任务 (每小时第5分钟执行)
INDEX_CRON="5 * * * * cd $SKILL_DIR && python3 scripts/index_builder.py --root $MEMORY_ROOT --update 2>&1 | logger -t memory-manager-index"
echo "🔍 设置索引更新任务 (每小时第5分钟)..."
(crontab -l 2>/dev/null | grep -v "memory-manager-index"; echo "$INDEX_CRON") | crontab - 2>/dev/null || echo "⚠️ 可能需要root权限"

# 5. 显示当前cron任务
echo ""
echo "✅ 自动化任务设置完成!"
echo ""
echo "📋 当前设置的cron任务:"
crontab -l 2>/dev/null | grep memory-manager || echo "  暂无memory-manager任务"

echo ""
echo "📊 任务说明:"
echo "  - 每日归档: 23:55，归档当天工作记忆"
echo "  - 每周总结: 周日23:50，生成周度总结"
echo "  - 每月回顾: 每月1日23:45，生成月度回顾"
echo "  - 索引更新: 每小时第5分钟，更新记忆索引"
echo ""
echo "📝 日志位置:"
echo "  - 系统日志: /var/log/syslog (搜索memory-manager)"
echo "  - 技能日志: $MEMORY_ROOT/logs/"
echo ""
echo "🚀 系统暴君宣言: 自动化是效率的基石！零容忍手动重复！🔥"