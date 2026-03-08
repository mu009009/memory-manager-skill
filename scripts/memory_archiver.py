#!/usr/bin/env python3
"""
记忆归档器 - 自动生成时间汇总记忆
负责生成周总结、月总结、季总结、年总结
"""

import os
import json
import glob
import re
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import markdown
from collections import defaultdict

class MemoryArchiver:
    """记忆归档器类"""
    
    def __init__(self, memory_root: str = None):
        """
        初始化记忆归档器
        
        Args:
            memory_root: 记忆根目录路径
        """
        self.memory_root = memory_root or os.path.join(os.getcwd(), 'memory')
        self.work_dir = os.path.join(self.memory_root, 'work')
        self.templates_dir = os.path.join(self.memory_root, 'templates')
        
        # 确保目录存在
        os.makedirs(self.work_dir, exist_ok=True)
        os.makedirs(self.templates_dir, exist_ok=True)
    
    def generate_weekly_summary(self, target_date: datetime = None) -> str:
        """
        生成周总结
        
        Args:
            target_date: 目标日期，默认为当前日期
            
        Returns:
            生成的周总结文件路径
        """
        if target_date is None:
            target_date = datetime.now()
        
        # 计算周的开始和结束日期
        year, week_num, weekday = target_date.isocalendar()
        week_start = target_date - timedelta(days=weekday-1)
        week_end = week_start + timedelta(days=6)
        
        # 获取本周的每日记忆文件
        daily_files = []
        for i in range(7):
            date = week_start + timedelta(days=i)
            date_str = date.strftime('%Y-%m-%d')
            file_path = os.path.join(self.work_dir, f'{date_str}.md')
            
            if os.path.exists(file_path):
                daily_files.append({
                    'date': date_str,
                    'path': file_path,
                    'content': self._read_file(file_path)
                })
        
        if not daily_files:
            return f"本周 ({week_start.strftime('%Y-%m-%d')} 至 {week_end.strftime('%Y-%m-%d')}) 没有每日记忆文件"
        
        # 分析本周记忆
        analysis = self._analyze_week_memories(daily_files)
        
        # 生成周总结内容
        summary_content = self._create_weekly_summary_content(
            year=year,
            week_num=week_num,
            week_start=week_start,
            week_end=week_end,
            daily_files=daily_files,
            analysis=analysis
        )
        
        # 写入文件
        output_file = os.path.join(self.work_dir, f'weekly_{year}-{week_num:02d}.md')
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(summary_content)
        
        # 更新索引
        self._update_index_with_summary(output_file, 'weekly_summary', 
                                       f'{year}-W{week_num:02d}', analysis)
        
        return output_file
    
    def generate_monthly_summary(self, target_date: datetime = None) -> str:
        """
        生成月总结
        
        Args:
            target_date: 目标日期，默认为当前日期
            
        Returns:
            生成的月总结文件路径
        """
        if target_date is None:
            target_date = datetime.now()
        
        year = target_date.year
        month = target_date.month
        
        # 获取本月的周总结文件
        weekly_files = []
        week_pattern = os.path.join(self.work_dir, f'weekly_{year}-*.md')
        for file_path in glob.glob(week_pattern):
            # 提取周数
            match = re.search(r'weekly_(\d+)-(\d+)\.md', file_path)
            if match:
                file_year = int(match.group(1))
                file_week = int(match.group(2))
                
                # 检查是否在目标月份内
                # 简单实现：加载前4周的周总结
                if file_year == year and file_week >= 1:
                    weekly_files.append({
                        'week': file_week,
                        'path': file_path,
                        'content': self._read_file(file_path)
                    })
        
        # 如果没有周总结，尝试从每日记忆生成
        if not weekly_files:
            return self._generate_monthly_from_daily(year, month)
        
        # 分析本月记忆
        analysis = self._analyze_month_memories(weekly_files)
        
        # 生成月总结内容
        summary_content = self._create_monthly_summary_content(
            year=year,
            month=month,
            weekly_files=weekly_files,
            analysis=analysis
        )
        
        # 写入文件
        output_file = os.path.join(self.work_dir, f'monthly_{year}-{month:02d}.md')
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(summary_content)
        
        # 更新索引
        self._update_index_with_summary(output_file, 'monthly_summary',
                                       f'{year}-{month:02d}', analysis)
        
        return output_file
    
    def _generate_monthly_from_daily(self, year: int, month: int) -> str:
        """从每日记忆生成月总结"""
        daily_files = []
        
        # 获取本月的每日记忆
        daily_pattern = os.path.join(self.work_dir, f'{year}-{month:02d}-*.md')
        for file_path in glob.glob(daily_pattern):
            match = re.search(r'(\d{4}-\d{2}-\d{2})\.md', file_path)
            if match:
                daily_files.append({
                    'date': match.group(1),
                    'path': file_path,
                    'content': self._read_file(file_path)
                })
        
        if not daily_files:
            return f"{year}年{month}月没有记忆文件"
        
        # 分析本月记忆
        analysis = self._analyze_daily_memories_for_month(daily_files)
        
        # 生成月总结内容
        summary_content = self._create_monthly_summary_from_daily(
            year=year,
            month=month,
            daily_files=daily_files,
            analysis=analysis
        )
        
        # 写入文件
        output_file = os.path.join(self.work_dir, f'monthly_{year}-{month:02d}.md')
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(summary_content)
        
        # 更新索引
        self._update_index_with_summary(output_file, 'monthly_summary',
                                       f'{year}-{month:02d}', analysis)
        
        return output_file
    
    def _analyze_week_memories(self, daily_files: List[Dict]) -> Dict:
        """分析一周的记忆"""
        analysis = {
            'total_days': len(daily_files),
            'themes': defaultdict(int),
            'projects': defaultdict(int),
            'completed_tasks': 0,
            'ongoing_tasks': 0,
            'key_decisions': [],
            'problems_solved': [],
            'skills_learned': []
        }
        
        for file_info in daily_files:
            content = file_info['content']
            
            # 提取主题关键词
            themes = self._extract_themes(content)
            for theme in themes:
                analysis['themes'][theme] += 1
            
            # 提取项目信息
            projects = self._extract_projects(content)
            for project in projects:
                analysis['projects'][project] += 1
            
            # 统计任务完成情况
            analysis['completed_tasks'] += content.count('✅')
            analysis['ongoing_tasks'] += content.count('🔄')
            
            # 提取关键决策
            decisions = self._extract_decisions(content)
            analysis['key_decisions'].extend(decisions)
            
            # 提取解决的问题
            problems = self._extract_problems(content)
            analysis['problems_solved'].extend(problems)
            
            # 提取学习的技能
            skills = self._extract_skills(content)
            analysis['skills_learned'].extend(skills)
        
        # 去重和限制数量
        analysis['key_decisions'] = list(set(analysis['key_decisions']))[:10]
        analysis['problems_solved'] = list(set(analysis['problems_solved']))[:10]
        analysis['skills_learned'] = list(set(analysis['skills_learned']))[:10]
        
        return analysis
    
    def _analyze_month_memories(self, weekly_files: List[Dict]) -> Dict:
        """分析一个月的记忆（从周总结）"""
        analysis = {
            'total_weeks': len(weekly_files),
            'themes': defaultdict(int),
            'projects': defaultdict(int),
            'trends': [],
            'achievements': [],
            'challenges': [],
            'progress_summary': {}
        }
        
        for file_info in weekly_files:
            content = file_info['content']
            
            # 从周总结中提取信息
            # 这里可以使用更智能的解析，目前使用简单关键词匹配
            if '主题' in content:
                # 提取主题行
                lines = content.split('\n')
                for line in lines:
                    if '主题' in line and '：' in line:
                        theme = line.split('：')[1].strip()
                        analysis['themes'][theme] += 1
            
            if '最大成就' in content:
                # 提取成就
                lines = content.split('\n')
                for i, line in enumerate(lines):
                    if '最大成就' in line and i+1 < len(lines):
                        achievement = lines[i+1].strip().lstrip('1. ')
                        if achievement:
                            analysis['achievements'].append(achievement)
            
            # 统计项目进展
            for project in ['Open-Gi-Oh！', '奇华幻相', '凤丹工作室']:
                if project in content:
                    analysis['projects'][project] += 1
        
        # 识别趋势
        analysis['trends'] = self._identify_trends(analysis)
        
        return analysis
    
    def _analyze_daily_memories_for_month(self, daily_files: List[Dict]) -> Dict:
        """从每日记忆分析月度数据"""
        # 合并所有每日记忆内容
        all_content = '\n'.join([f['content'] for f in daily_files])
        
        analysis = {
            'total_days': len(daily_files),
            'themes': defaultdict(int),
            'projects': defaultdict(int),
            'completed_tasks': all_content.count('✅'),
            'ongoing_tasks': all_content.count('🔄'),
            'key_events': []
        }
        
        # 提取主题和项目
        themes = self._extract_themes(all_content)
        for theme in themes:
            analysis['themes'][theme] += 1
        
        projects = self._extract_projects(all_content)
        for project in projects:
            analysis['projects'][project] += 1
        
        # 提取关键事件（基于日期）
        for file_info in daily_files:
            if '重要成果' in file_info['content'] or '关键决策' in file_info['content']:
                analysis['key_events'].append({
                    'date': file_info['date'],
                    'summary': file_info['content'][:200] + '...'
                })
        
        return analysis
    
    def _extract_themes(self, content: str) -> List[str]:
        """从内容中提取主题"""
        themes = []
        # 简单实现：使用预定义主题关键词
        theme_keywords = {
            '记忆系统': ['记忆', '加载', '检索', '归档'],
            '项目开发': ['项目', '开发', '代码', '实现'],
            '系统维护': ['系统', '维护', '配置', '优化'],
            '问题解决': ['问题', '解决', '修复', '调试'],
            '学习研究': ['学习', '研究', '技能', '知识'],
            '规划决策': ['规划', '决策', '计划', '目标']
        }
        
        for theme, keywords in theme_keywords.items():
            if any(keyword in content for keyword in keywords):
                themes.append(theme)
        
        return themes
    
    def _extract_projects(self, content: str) -> List[str]:
        """从内容中提取项目"""
        projects = []
        project_keywords = ['Open-Gi-Oh！', '奇华幻相', '凤丹工作室', '进化机制']
        
        for project in project_keywords:
            if project in content:
                projects.append(project)
        
        return projects
    
    def _extract_decisions(self, content: str) -> List[str]:
        """从内容中提取关键决策"""
        decisions = []
        lines = content.split('\n')
        
        for line in lines:
            if any(keyword in line for keyword in ['决定', '决策', '选择', '采用', '确定']):
                # 清理行内容
                clean_line = line.strip().lstrip('- ').lstrip('* ').lstrip('1. ')
                if len(clean_line) > 10 and len(clean_line) < 200:
                    decisions.append(clean_line)
        
        return decisions[:5]  # 限制数量
    
    def _extract_problems(self, content: str) -> List[str]:
        """从内容中提取解决的问题"""
        problems = []
        lines = content.split('\n')
        
        for line in lines:
            if any(keyword in line for keyword in ['问题', '错误', '故障', 'bug', '修复']):
                clean_line = line.strip().lstrip('- ').lstrip('* ')
                if len(clean_line) > 10 and len(clean_line) < 200:
                    problems.append(clean_line)
        
        return problems[:5]
    
    def _extract_skills(self, content: str) -> List[str]:
        """从内容中提取学习的技能"""
        skills = []
        lines = content.split('\n')
        
        for line in lines:
            if any(keyword in line for keyword in ['学习', '掌握', '技能', '能力', '熟悉']):
                clean_line = line.strip().lstrip('- ').lstrip('* ')
                if len(clean_line) > 10 and len(clean_line) < 200:
                    skills.append(clean_line)
        
        return skills[:5]
    
    def _identify_trends(self, analysis: Dict) -> List[str]:
        """识别趋势"""
        trends = []
        
        # 分析主题频率
        if analysis['themes']:
            top_themes = sorted(analysis['themes'].items(), key=lambda x: x[1], reverse=True)[:3]
            if top_themes:
                trends.append(f"主要工作主题: {', '.join([t[0] for t in top_themes])}")
        
        # 分析项目进展
        if analysis['projects']:
            active_projects = [p for p, count in analysis['projects'].items() if count >= 2]
            if active_projects:
                trends.append(f"活跃项目: {', '.join(active_projects)}")
        
        return trends
    
    def _create_weekly_summary_content(self, **kwargs) -> str:
        """创建周总结内容"""
        year = kwargs['year']
        week_num = kwargs['week_num']
        week_start = kwargs['week_start']
        week_end = kwargs['week_end']
        daily_files = kwargs['daily_files']
        analysis = kwargs['analysis']
        
        # 使用模板或生成默认内容
        template_path = os.path.join(self.templates_dir, 'weekly_summary_template.md')
        if os.path.exists(template_path):
            with open(template_path, 'r', encoding='utf-8') as f:
                template = f.read()
            
            # 替换模板变量
            content = template.replace('YYYY-WW', f'{year}-{week_num:02d}')
            content = content.replace('YYYY-MM-DD', week_start.strftime('%Y-%m-%d'))
            content = content.replace('YYYY-MM-DD 至 YYYY-MM-DD', 
                                    f'{week_start.strftime("%Y-%m-%d")} 至 {week_end.strftime("%Y-%m-%d")}')
            
            # 添加分析结果
            themes_str = ', '.join([f"{k}({v})" for k, v in analysis['themes'].items()][:5])
            projects_str = ', '.join([f"{k}({v})" for k, v in analysis['projects'].items()][:5])
            
            content = content.replace('...', f"{themes_str}")  # 主题
            content = content.replace('...', f"{projects_str}")  # 项目
            
            return content
        else:
            # 生成默认内容
            return f"""# 📅 周总结 {year}-W{week_num:02d} ({week_start.strftime('%Y-%m-%d')} 至 {week_end.strftime('%Y-%m-%d')})

## 📊 本周概览
**工作天数**: {analysis['total_days']} 天
**完成任务**: {analysis['completed_tasks']} 项
**进行中任务**: {analysis['ongoing_tasks']} 项

## 🎯 主要工作主题
{self._format_dict_as_list(analysis['themes'], 5)}

## 🚀 项目进展
{self._format_dict_as_list(analysis['projects'], 5)}

## 💡 关键决策
{self._format_list(analysis['key_decisions'])}

## 🔧 解决的问题
{self._format_list(analysis['problems_solved'])}

## 🛠️ 学习的技能
{self._format_list(analysis['skills_learned'])}

## 📈 本周总结
本周主要聚焦于{', '.join(list(analysis['themes'].keys())[:3])}等方面的工作，
完成了{analysis['completed_tasks']}项任务，解决了{len(analysis['problems_solved'])}个问题。

---
**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M')}
**数据来源**: {len(daily_files)} 个每日记忆文件
**系统暴君宣言**: 零容忍周度混乱！每周必须总结、反思、改进！ 🔥"""
    
    def _create_monthly_summary_content(self, **kwargs) -> str:
        """创建月总结内容"""
        year = kwargs['year']
        month = kwargs['month']
        weekly_files = kwargs['weekly_files']
        analysis = kwargs['analysis']
        
        return f"""# 📅 月总结 {year}-{month:02d}

## 📊 月度概览
**工作周数**: {analysis['total_weeks']} 周
**主要主题**: {', '.join([k for k, v in analysis['themes'].items()][:3])}
**活跃项目**: {', '.join([k for k, v in analysis['projects'].items() if v >= 2])}

## 🎯 月度成就
{self._format_list(analysis['achievements'][:5])}

## 📈 识别趋势
{self._format_list(analysis['trends'])}

## 🏆 月度亮点
1. **最大进展**: ...
2. **最有价值工作**: ...
3. **最重要学习**: ...

## 🔮 下月重点
1. 继续推进{', '.join([k for k, v in analysis['projects'].items() if v >= 2][:2])}项目
2. 解决本月遗留问题
3. 学习新技能，提升工作效率

---
**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M')}
**数据来源**: {len(weekly_files)} 个周总结文件
**系统暴君宣言**: 零容忍月度迷茫！每月必须回顾、规划、前进！ 🔥"""
    
    def _create_monthly_summary_from_daily(self, **kwargs) -> str:
        """从每日记忆创建月总结内容"""
        year = kwargs['year']
        month = kwargs['month']
        daily_files = kwargs['daily_files']
        analysis = kwargs['analysis']
        
        return f"""# 📅 月总结 {year}-{month:02d} (从每日记忆生成)

## 📊 月度概览
**工作天数**: {analysis['total_days']} 天
**完成任务**: {analysis['completed_tasks']} 项
**进行中任务**: {analysis['ongoing_tasks']} 项

## 🎯 主要工作主题
{self._format_dict_as_list(analysis['themes'], 5)}

## 🚀 项目进展
{self._format_dict_as_list(analysis['projects'], 5)}

## 📅 关键事件时间线
{self._format_key_events(analysis['key_events'][:5])}

## 📈 月度总结
本月共工作{analysis['total_days']}天，主要专注于{', '.join(list(analysis['themes'].keys())[:2])}等工作，
在{', '.join(list(analysis['projects'].keys())[:2])}等项目上取得进展。

---
**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M')}
**数据来源**: {len(daily_files)} 个每日记忆文件
**系统暴君宣言**: 零容忍月度迷茫！每月必须回顾、规划、前进！ 🔥"""
    
    def _format_dict_as_list(self, data_dict: Dict, limit: int = 5) -> str:
        """格式化字典为列表字符串"""
        items = []
        for key, value in sorted(data_dict.items(), key=lambda x: x[1], reverse=True)[:limit]:
            items.append(f"- **{key}**: {value} 次")
        
        if not items:
            return "- 无数据"
        return '\n'.join(items)
    
    def _format_list(self, data_list: List[str]) -> str:
        """格式化列表为字符串"""
        if not data_list:
            return "- 无数据"
        
        items = []
        for i, item in enumerate(data_list[:5], 1):
            items.append(f"{i}. {item}")
        
        return '\n'.join(items)
    
    def _format_key_events(self, events: List[Dict]) -> str:
        """格式化关键事件"""
        if not events:
            return "- 无关键事件"
        
        items = []
        for event in events[:5]:
            items.append(f"- **{event['date']}**: {event['summary']}")
        
        return '\n'.join(items)
    
    def _read_file(self, file_path: str) -> str:
        """读取文件内容"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except IOError:
            return ""
    
    def _update_index_with_summary(self, file_path: str, file_type: str, 
                                  date_str: str, analysis: Dict):
        """在索引中添加总结文件信息"""
        index_file = os.path.join(self.memory_root, 'memory_index.json')
        
        if not os.path.exists(index_file):
            return
        
        try:
            with open(index_file, 'r', encoding='utf-8') as f:
                index = json.load(f)
            
            # 提取关键词
            keywords = []
            if analysis.get('themes'):
                keywords.extend(list(analysis['themes'].keys())[:3])
            if analysis.get('projects'):
                keywords.extend(list(analysis['projects'].keys())[:3])
            
            # 创建文件信息
            file_info = {
                'path': file_path,
                'date': date_str,
                'type': file_type,
                'keywords': keywords,
                'semantic_tags': ['总结', '回顾', '分析'],
                'summary': f'{file_type} - {date_str}',
                'size_kb': os.path.getsize(file_path) / 1024 if os.path.exists(file_path) else 0,
                'priority': 2 if 'weekly' in file_type else 3
            }
            
            # 添加到索引
            if 'files' not in index:
                index['files'] = []
            
            # 检查是否已存在
            existing = False
            for i, existing_info in enumerate(index['files']):
                if existing_info.get('path') == file_path:
                    index['files'][i] = file_info
                    existing = True
                    break
            
            if not existing:
                index['files'].append(file_info)
            
            # 保存索引
            with open(index_file, 'w', encoding='utf-8') as f:
                json.dump(index, f, ensure_ascii=False, indent=2)
                
        except (json.JSONDecodeError, IOError) as e:
            print(f"更新索引失败: {e}")


def main():
    """命令行入口点"""
    import argparse
    
    parser = argparse.ArgumentParser(description='记忆归档器')
    parser.add_argument('--mode', choices=['weekly', 'monthly', 'all'], default='weekly',
                       help='生成模式: weekly(周总结), monthly(月总结), all(全部)')
    parser.add_argument('--date', help='目标日期 (格式: YYYY-MM-DD)，默认为今天')
    parser.add_argument('--root', help='记忆根目录路径')
    
    args = parser.parse_args()
    
    # 解析日期
    target_date = datetime.now()
    if args.date:
        try:
            target_date = datetime.strptime(args.date, '%Y-%m-%d')
        except ValueError:
            print(f"错误: 日期格式不正确，应为 YYYY-MM-DD")
            return
    
    archiver = MemoryArchiver(args.root)
    
    if args.mode in ['weekly', 'all']:
        print("📅 生成周总结...")
        weekly_file = archiver.generate_weekly_summary(target_date)
        print(f"✅ 周总结已生成: {weekly_file}")
    
    if args.mode in ['monthly', 'all']:
        print("📅 生成月总结...")
        monthly_file = archiver.generate_monthly_summary(target_date)
        print(f"✅ 月总结已生成: {monthly_file}")
    
    print("\n🎉 记忆归档完成!")


if __name__ == '__main__':
    main()