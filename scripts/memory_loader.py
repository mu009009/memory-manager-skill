#!/usr/bin/env python3
"""
记忆加载器 - Memory Manager Skill的核心组件
负责启动时记忆加载和运行时记忆检索
"""

import os
import json
import glob
import re
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import hashlib

class MemoryLoader:
    """记忆加载器类"""
    
    def __init__(self, memory_root: str = None):
        """
        初始化记忆加载器
        
        Args:
            memory_root: 记忆根目录路径，默认为当前工作目录下的memory/
        """
        self.memory_root = memory_root or os.path.join(os.getcwd(), 'memory')
        self.index_file = os.path.join(self.memory_root, 'memory_index.json')
        self.load_config()
        
    def load_config(self):
        """加载配置"""
        config_path = os.path.join(os.path.dirname(__file__), '../config/memory_config.json')
        if os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
        else:
            # 默认配置
            self.config = {
                "max_startup_files": 10,
                "recent_days": 7,
                "max_retrieval_results": 5,
                "relevance_threshold": 0.3,
                "prefer_recent": True
            }
    
    def get_startup_memories(self) -> List[Dict]:
        """
        获取启动时需要加载的记忆文件
        
        Returns:
            记忆文件列表，每个元素包含文件路径和优先级信息
        """
        startup_files = []
        
        # 1. 获取最近N天的每日记忆
        recent_files = self._get_recent_daily_memories(self.config['recent_days'])
        startup_files.extend(recent_files)
        
        # 2. 获取时间汇总记忆
        summary_files = self._get_summary_memories()
        startup_files.extend(summary_files)
        
        # 3. 获取系统记忆
        system_files = self._get_system_memories()
        startup_files.extend(system_files)
        
        # 4. 获取核心记忆
        core_files = self._get_core_memories()
        startup_files.extend(core_files)
        
        # 5. 按优先级排序并限制数量
        startup_files.sort(key=lambda x: x.get('priority', 999))
        return startup_files[:self.config['max_startup_files']]
    
    def _get_recent_daily_memories(self, days: int) -> List[Dict]:
        """获取最近N天的每日记忆文件"""
        work_dir = os.path.join(self.memory_root, 'work')
        if not os.path.exists(work_dir):
            return []
        
        recent_files = []
        today = datetime.now()
        
        for i in range(days):
            date = today - timedelta(days=i)
            date_str = date.strftime('%Y-%m-%d')
            file_path = os.path.join(work_dir, f'{date_str}.md')
            
            if os.path.exists(file_path):
                recent_files.append({
                    'path': file_path,
                    'date': date_str,
                    'type': 'daily_work',
                    'priority': 1,  # 最高优先级
                    'reason': f'最近第{i+1}天记忆'
                })
        
        return recent_files
    
    def _get_summary_memories(self) -> List[Dict]:
        """获取时间汇总记忆文件"""
        work_dir = os.path.join(self.memory_root, 'work')
        if not os.path.exists(work_dir):
            return []
        
        summary_files = []
        today = datetime.now()
        
        # 周总结 (最近4周)
        for i in range(4):
            week_date = today - timedelta(weeks=i)
            year, week_num, _ = week_date.isocalendar()
            file_path = os.path.join(work_dir, f'weekly_{year}-{week_num:02d}.md')
            
            if os.path.exists(file_path):
                summary_files.append({
                    'path': file_path,
                    'date': f'{year}-W{week_num:02d}',
                    'type': 'weekly_summary',
                    'priority': 2,
                    'reason': f'第{i+1}周总结'
                })
                break  # 只加载最近的有效周总结
        
        # 月总结 (最近3个月)
        for i in range(3):
            month_date = today - timedelta(days=30*i)
            month_str = month_date.strftime('%Y-%m')
            file_path = os.path.join(work_dir, f'monthly_{month_str}.md')
            
            if os.path.exists(file_path):
                summary_files.append({
                    'path': file_path,
                    'date': month_str,
                    'type': 'monthly_summary',
                    'priority': 3,
                    'reason': f'{month_str}月总结'
                })
                break  # 只加载最近的有效月总结
        
        # 年总结
        current_year = today.year
        file_path = os.path.join(work_dir, f'annual_{current_year}.md')
        if os.path.exists(file_path):
            summary_files.append({
                'path': file_path,
                'date': str(current_year),
                'type': 'annual_summary',
                'priority': 4,
                'reason': f'{current_year}年总结'
            })
        
        return summary_files
    
    def _get_system_memories(self) -> List[Dict]:
        """获取系统记忆文件"""
        system_dir = os.path.join(self.memory_root, 'system')
        if not os.path.exists(system_dir):
            return []
        
        system_files = []
        system_files_to_load = ['config_changes.md', 'skill_learnings.md']
        
        for file_name in system_files_to_load:
            file_path = os.path.join(system_dir, file_name)
            if os.path.exists(file_path):
                system_files.append({
                    'path': file_path,
                    'type': 'system_memory',
                    'priority': 2,
                    'reason': f'系统记忆: {file_name}'
                })
        
        return system_files
    
    def _get_core_memories(self) -> List[Dict]:
        """获取核心记忆文件"""
        core_files = []
        
        # MEMORY.md (长期核心记忆)
        memory_md_path = os.path.join(os.path.dirname(self.memory_root), 'MEMORY.md')
        if os.path.exists(memory_md_path):
            core_files.append({
                'path': memory_md_path,
                'type': 'core_memory',
                'priority': 1,
                'reason': '长期核心记忆'
            })
        
        return core_files
    
    def search_memories(self, query: str, max_results: int = None) -> List[Dict]:
        """
        搜索相关记忆
        
        Args:
            query: 搜索查询
            max_results: 最大返回结果数
            
        Returns:
            相关记忆片段列表
        """
        if max_results is None:
            max_results = self.config['max_retrieval_results']
        
        # 1. 加载索引
        index = self._load_index()
        if not index:
            return []
        
        # 2. 计算相关性
        scored_results = []
        for file_info in index.get('files', []):
            score = self._calculate_relevance(file_info, query)
            if score >= self.config['relevance_threshold']:
                scored_results.append({
                    **file_info,
                    'relevance_score': score
                })
        
        # 3. 排序
        if self.config['prefer_recent']:
            scored_results.sort(key=lambda x: (
                -x['relevance_score'],
                -self._date_to_score(x.get('date', ''))
            ))
        else:
            scored_results.sort(key=lambda x: -x['relevance_score'])
        
        # 4. 获取实际内容片段
        results = []
        for result in scored_results[:max_results]:
            content_snippet = self._get_content_snippet(result['path'], query)
            if content_snippet:
                results.append({
                    'file': result['path'],
                    'date': result.get('date', ''),
                    'type': result.get('type', ''),
                    'relevance_score': result['relevance_score'],
                    'snippet': content_snippet[:500],  # 限制片段长度
                    'keywords': result.get('keywords', []),
                    'summary': result.get('summary', '')
                })
        
        return results
    
    def _load_index(self) -> Dict:
        """加载记忆索引"""
        if not os.path.exists(self.index_file):
            return {}
        
        try:
            with open(self.index_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"加载索引失败: {e}")
            return {}
    
    def _calculate_relevance(self, file_info: Dict, query: str) -> float:
        """
        计算记忆文件与查询的相关性分数
        
        Args:
            file_info: 文件信息 (来自索引)
            query: 搜索查询
            
        Returns:
            相关性分数 (0.0-1.0)
        """
        score = 0.0
        
        # 1. 关键词匹配
        keywords = file_info.get('keywords', [])
        for keyword in keywords:
            if keyword.lower() in query.lower():
                score += 0.3
        
        # 2. 语义标签匹配
        semantic_tags = file_info.get('semantic_tags', [])
        for tag in semantic_tags:
            if tag.lower() in query.lower():
                score += 0.2
        
        # 3. 摘要匹配
        summary = file_info.get('summary', '')
        if summary and any(word.lower() in summary.lower() for word in query.lower().split()):
            score += 0.1
        
        # 4. 时间相关性 (如果是时间相关查询)
        date = file_info.get('date', '')
        if self._is_time_query(query) and date:
            if self._date_matches_query(date, query):
                score += 0.4
        
        return min(score, 1.0)  # 确保不超过1.0
    
    def _is_time_query(self, query: str) -> bool:
        """判断是否为时间相关查询"""
        time_keywords = ['昨天', '上周', '上月', '去年', '之前', '最近', '上个月', '上星期']
        return any(keyword in query for keyword in time_keywords)
    
    def _date_matches_query(self, date_str: str, query: str) -> bool:
        """判断日期是否匹配查询"""
        try:
            # 简单的日期匹配逻辑
            today = datetime.now()
            
            if '昨天' in query:
                yesterday = today - timedelta(days=1)
                return date_str == yesterday.strftime('%Y-%m-%d')
            
            elif '上周' in query:
                last_week = today - timedelta(weeks=1)
                year, week_num, _ = last_week.isocalendar()
                return f'{year}-W{week_num:02d}' in date_str
            
            # 可以添加更多时间匹配逻辑
            
            return False
        except:
            return False
    
    def _date_to_score(self, date_str: str) -> float:
        """将日期转换为分数 (用于排序)"""
        try:
            if len(date_str) == 10:  # YYYY-MM-DD
                date_obj = datetime.strptime(date_str, '%Y-%m-%d')
            elif 'W' in date_str:  # YYYY-WW
                year, week = map(int, date_str.split('-W'))
                # 简单估算
                date_obj = datetime(year, 1, 1) + timedelta(weeks=week-1)
            else:
                return 0.0
            
            days_since = (datetime.now() - date_obj).days
            return max(0, 365 - days_since) / 365  # 越近分数越高
        except:
            return 0.0
    
    def _get_content_snippet(self, file_path: str, query: str) -> str:
        """
        获取文件内容片段 (包含查询相关部分)
        
        Args:
            file_path: 文件路径
            query: 查询内容
            
        Returns:
            内容片段
        """
        if not os.path.exists(file_path):
            return ""
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 简单实现：返回文件开头部分
            # 实际应用中可以实现更智能的片段提取
            lines = content.split('\n')
            relevant_lines = []
            
            for i, line in enumerate(lines):
                if any(word.lower() in line.lower() for word in query.lower().split()):
                    # 获取上下文
                    start = max(0, i - 2)
                    end = min(len(lines), i + 3)
                    relevant_lines.extend(lines[start:end])
            
            if relevant_lines:
                return '\n'.join(relevant_lines[:10])  # 限制行数
            else:
                return content[:500]  # 返回开头部分
                
        except IOError as e:
            print(f"读取文件失败 {file_path}: {e}")
            return ""
    
    def load_memory_content(self, file_path: str) -> str:
        """
        加载记忆文件内容
        
        Args:
            file_path: 文件路径
            
        Returns:
            文件内容
        """
        if not os.path.exists(file_path):
            return f"文件不存在: {file_path}"
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except IOError as e:
            return f"读取文件失败: {e}"


def main():
    """命令行入口点"""
    import argparse
    
    parser = argparse.ArgumentParser(description='记忆加载器')
    parser.add_argument('--mode', choices=['startup', 'search'], default='startup',
                       help='运行模式: startup(启动加载) 或 search(搜索)')
    parser.add_argument('--query', help='搜索查询 (search模式时使用)')
    parser.add_argument('--root', help='记忆根目录路径')
    parser.add_argument('--max-results', type=int, default=5, help='最大搜索结果数')
    
    args = parser.parse_args()
    
    loader = MemoryLoader(args.root)
    
    if args.mode == 'startup':
        # 启动加载模式
        startup_files = loader.get_startup_memories()
        print(f"🎯 启动时需要加载 {len(startup_files)} 个记忆文件:\n")
        
        for i, file_info in enumerate(startup_files, 1):
            print(f"{i}. {file_info['path']}")
            print(f"   类型: {file_info.get('type', '未知')}")
            print(f"   优先级: {file_info.get('priority', 'N/A')}")
            print(f"   原因: {file_info.get('reason', '')}")
            
            # 加载并显示摘要
            content = loader.load_memory_content(file_info['path'])
            if len(content) > 200:
                print(f"   摘要: {content[:200]}...")
            else:
                print(f"   内容: {content}")
            print()
        
        total_size = sum(os.path.getsize(f['path']) for f in startup_files if os.path.exists(f['path']))
        print(f"📊 总计: {len(startup_files)} 个文件, {total_size/1024:.1f} KB")
    
    elif args.mode == 'search':
        # 搜索模式
        if not args.query:
            print("错误: search模式需要--query参数")
            return
        
        results = loader.search_memories(args.query, args.max_results)
        print(f"🔍 搜索 '{args.query}' 找到 {len(results)} 个相关记忆:\n")
        
        for i, result in enumerate(results, 1):
            print(f"{i}. {result['file']}")
            print(f"   日期: {result.get('date', '未知')}")
            print(f"   类型: {result.get('type', '未知')}")
            print(f"   相关度: {result['relevance_score']:.2f}")
            print(f"   关键词: {', '.join(result.get('keywords', []))}")
            print(f"   摘要: {result.get('summary', '')}")
            print(f"   片段:\n{result['snippet']}\n")


if __name__ == '__main__':
    main()