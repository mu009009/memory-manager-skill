#!/usr/bin/env python3
"""
索引构建器 - 构建和更新记忆索引
"""

import os
import json
import glob
import re
from datetime import datetime
from typing import List, Dict
import hashlib

class IndexBuilder:
    """索引构建器类"""
    
    def __init__(self, memory_root: str = None):
        self.memory_root = memory_root or os.path.join(os.getcwd(), 'memory')
        self.index_file = os.path.join(self.memory_root, 'memory_index.json')
    
    def build_index(self, force_rebuild: bool = False) -> Dict:
        """
        构建记忆索引
        
        Args:
            force_rebuild: 是否强制重建索引
            
        Returns:
            构建的索引数据
        """
        print("🔍 开始构建记忆索引...")
        
        # 检查是否需要重建
        if not force_rebuild and os.path.exists(self.index_file):
            try:
                with open(self.index_file, 'r', encoding='utf-8') as f:
                    existing_index = json.load(f)
                
                # 检查索引是否过时
                if self._is_index_up_to_date(existing_index):
                    print("✅ 索引已是最新，无需重建")
                    return existing_index
            except:
                pass
        
        # 构建新索引
        index = {
            "version": "1.0.0",
            "created_at": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat(),
            "total_files": 0,
            "index_strategy": "关键词 + 语义标签",
            "files": [],
            "categories": self._build_categories(),
            "search_aliases": self._build_aliases(),
            "retrieval_config": {
                "max_results": 5,
                "relevance_threshold": 0.3,
                "prefer_recent": True,
                "context_window": 3
            }
        }
        
        # 扫描所有记忆文件
        files_scanned = 0
        files_indexed = 0
        
        # 扫描工作记忆
        work_files = self._scan_directory('work')
        files_scanned += len(work_files)
        for file_info in work_files:
            indexed_info = self._index_file(file_info)
            if indexed_info:
                index['files'].append(indexed_info)
                files_indexed += 1
        
        # 扫描系统记忆
        system_files = self._scan_directory('system')
        files_scanned += len(system_files)
        for file_info in system_files:
            indexed_info = self._index_file(file_info)
            if indexed_info:
                index['files'].append(indexed_info)
                files_indexed += 1
        
        # 扫描归档记忆
        archive_files = self._scan_directory('archive')
        files_scanned += len(archive_files)
        for file_info in archive_files:
            indexed_info = self._index_file(file_info)
            if indexed_info:
                index['files'].append(indexed_info)
                files_indexed += 1
        
        # 扫描个人记忆 (不索引内容，只记录元数据)
        personal_files = self._scan_directory('personal')
        files_scanned += len(personal_files)
        for file_info in personal_files:
            indexed_info = self._index_personal_file(file_info)
            if indexed_info:
                index['files'].append(indexed_info)
                files_indexed += 1
        
        index['total_files'] = files_indexed
        
        # 保存索引
        self._save_index(index)
        
        print(f"✅ 索引构建完成: 扫描 {files_scanned} 个文件，索引 {files_indexed} 个文件")
        return index
    
    def _scan_directory(self, subdir: str) -> List[Dict]:
        """扫描目录中的文件"""
        dir_path = os.path.join(self.memory_root, subdir)
        if not os.path.exists(dir_path):
            return []
        
        files = []
        for file_path in glob.glob(os.path.join(dir_path, '**/*.md'), recursive=True):
            # 跳过模板文件
            if 'templates' in file_path:
                continue
            
            # 获取文件信息
            file_info = {
                'path': file_path,
                'relative_path': os.path.relpath(file_path, self.memory_root),
                'directory': subdir,
                'filename': os.path.basename(file_path),
                'size_bytes': os.path.getsize(file_path),
                'modified_time': os.path.getmtime(file_path)
            }
            
            # 提取日期信息
            date_match = re.search(r'(\d{4}-\d{2}-\d{2})', file_path)
            if date_match:
                file_info['date'] = date_match.group(1)
            else:
                # 尝试其他日期格式
                weekly_match = re.search(r'weekly_(\d{4})-(\d{2})', file_path)
                if weekly_match:
                    file_info['date'] = f"{weekly_match.group(1)}-W{weekly_match.group(2)}"
                else:
                    monthly_match = re.search(r'monthly_(\d{4})-(\d{2})', file_path)
                    if monthly_match:
                        file_info['date'] = f"{monthly_match.group(1)}-{monthly_match.group(2)}"
            
            files.append(file_info)
        
        return files
    
    def _index_file(self, file_info: Dict) -> Dict:
        """索引单个文件"""
        try:
            with open(file_info['path'], 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 确定文件类型
            file_type = self._determine_file_type(file_info, content)
            
            # 提取关键词
            keywords = self._extract_keywords(content, file_type)
            
            # 提取语义标签
            semantic_tags = self._extract_semantic_tags(content, file_type)
            
            # 生成摘要
            summary = self._generate_summary(content, file_type)
            
            # 计算优先级
            priority = self._calculate_priority(file_info, file_type)
            
            # 构建索引条目
            indexed_info = {
                'path': file_info['path'],
                'relative_path': file_info['relative_path'],
                'date': file_info.get('date', ''),
                'type': file_type,
                'keywords': keywords,
                'semantic_tags': semantic_tags,
                'summary': summary,
                'size_kb': file_info['size_bytes'] / 1024,
                'priority': priority,
                'content_hash': self._calculate_content_hash(content),
                'last_indexed': datetime.now().isoformat()
            }
            
            return indexed_info
            
        except Exception as e:
            print(f"⚠️  索引文件失败 {file_info['path']}: {e}")
            return None
    
    def _index_personal_file(self, file_info: Dict) -> Dict:
        """索引个人文件 (隐私保护)"""
        # 个人文件只记录元数据，不索引内容
        return {
            'path': file_info['path'],
            'relative_path': file_info['relative_path'],
            'date': file_info.get('date', ''),
            'type': 'personal_intimate',
            'keywords': ['亲密关系', '个人记忆', '隐私'],
            'semantic_tags': ['个人关系', '隐私保护', '情感记录'],
            'summary': '个人亲密关系记录，隐私保护',
            'size_kb': file_info['size_bytes'] / 1024,
            'priority': 3,
            'access_control': '需要明确请求才加载',
            'content_indexed': False
        }
    
    def _determine_file_type(self, file_info: Dict, content: str) -> str:
        """确定文件类型"""
        filename = file_info['filename']
        dir_name = file_info['directory']
        
        # 基于文件名和目录判断
        if dir_name == 'work':
            if re.match(r'\d{4}-\d{2}-\d{2}\.md', filename):
                return 'daily_work'
            elif filename.startswith('weekly_'):
                return 'weekly_summary'
            elif filename.startswith('monthly_'):
                return 'monthly_summary'
            elif filename.startswith('annual_'):
                return 'annual_summary'
        
        elif dir_name == 'system':
            if 'config' in filename.lower():
                return 'system_config'
            elif 'skill' in filename.lower():
                return 'skill_learning'
            else:
                return 'system_memory'
        
        elif dir_name == 'archive':
            return 'project_archive'
        
        elif dir_name == 'personal':
            return 'personal_intimate'
        
        # 基于内容判断
        if '今日目标' in content or '每日' in content:
            return 'daily_work'
        elif '周总结' in content or '本周' in content:
            return 'weekly_summary'
        elif '月总结' in content or '本月' in content:
            return 'monthly_summary'
        
        return 'unknown'
    
    def _extract_keywords(self, content: str, file_type: str) -> List[str]:
        """从内容中提取关键词"""
        keywords = []
        
        # 预定义关键词映射
        keyword_patterns = {
            'Open-Gi-Oh！': ['Open-Gi-Oh！', '游戏王', '卡牌对战'],
            '奇华幻相': ['奇华幻相', '游戏项目', '数值平衡'],
            '凤丹工作室': ['凤丹工作室', '系统暴君', '凤丹'],
            '进化机制': ['进化机制', 'evolution', '行为优化'],
            '记忆系统': ['记忆系统', '记忆加载', '记忆检索'],
            'Skill Creator': ['Skill Creator', '技能开发', '技能学习'],
            '技术问题': ['问题', '错误', '修复', '解决', 'bug'],
            '项目进展': ['项目', '进展', '完成', '实现', '开发'],
            '学习记录': ['学习', '掌握', '技能', '能力', '知识'],
            '系统配置': ['配置', '设置', '优化', '调整', '变更']
        }
        
        # 检查每个关键词模式
        for keyword, patterns in keyword_patterns.items():
            for pattern in patterns:
                if pattern in content:
                    keywords.append(keyword)
                    break  # 找到就跳出
        
        # 提取标题中的关键词
        lines = content.split('\n')
        for line in lines:
            if line.startswith('# '):
                # 提取标题中的关键词
                title_words = re.findall(r'[\u4e00-\u9fa5a-zA-Z0-9]+', line[2:])
                keywords.extend(title_words[:3])
        
        # 去重和限制数量
        unique_keywords = list(set(keywords))
        return unique_keywords[:10]  # 最多10个关键词
    
    def _extract_semantic_tags(self, content: str, file_type: str) -> List[str]:
        """提取语义标签"""
        tags = []
        
        # 基于文件类型添加标签
        type_tags = {
            'daily_work': ['日常工作', '详细记录', '技术日志'],
            'weekly_summary': ['周度回顾', '总结分析', '趋势识别'],
            'monthly_summary': ['月度回顾', '长期趋势', '战略规划'],
            'system_config': ['系统管理', '技术决策', '配置变更'],
            'skill_learning': ['技能发展', '学习记录', '能力提升'],
            'project_archive': ['项目文档', '历史记录', '参考资料']
        }
        
        tags.extend(type_tags.get(file_type, []))
        
        # 基于内容添加标签
        if '问题' in content or '错误' in content:
            tags.append('问题解决')
        if '学习' in content or '掌握' in content:
            tags.append('学习成长')
        if '决策' in content or '决定' in content:
            tags.append('重要决策')
        if '代码' in content or '编程' in content:
            tags.append('技术开发')
        if '计划' in content or '目标' in content:
            tags.append('规划目标')
        
        return list(set(tags))[:5]  # 最多5个标签
    
    def _generate_summary(self, content: str, file_type: str) -> str:
        """生成文件摘要"""
        # 提取第一段有意义的内容
        lines = content.split('\n')
        summary_lines = []
        
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#') and len(line) > 10:
                summary_lines.append(line)
                if len('\n'.join(summary_lines)) > 100:
                    break
        
        if summary_lines:
            summary = ' '.join(summary_lines)[:150] + '...'
        else:
            # 使用默认摘要
            summary_map = {
                'daily_work': '每日工作记录',
                'weekly_summary': '周度工作总结',
                'monthly_summary': '月度回顾总结',
                'system_config': '系统配置变更记录',
                'skill_learning': '技能学习记录',
                'project_archive': '项目归档文档',
                'personal_intimate': '个人亲密关系记录'
            }
            summary = summary_map.get(file_type, '记忆文件')
        
        return summary
    
    def _calculate_priority(self, file_info: Dict, file_type: str) -> int:
        """计算文件优先级"""
        # 基于文件类型和日期计算优先级
        priority_map = {
            'daily_work': 1,  # 最高优先级
            'weekly_summary': 2,
            'monthly_summary': 3,
            'system_config': 2,
            'skill_learning': 2,
            'annual_summary': 4,
            'project_archive': 3,
            'personal_intimate': 999  # 最低优先级，需要特殊请求
        }
        
        base_priority = priority_map.get(file_type, 5)
        
        # 如果是最近的文件，提高优先级
        if 'date' in file_info:
            try:
                file_date = datetime.strptime(file_info['date'], '%Y-%m-%d')
                days_ago = (datetime.now() - file_date).days
                if days_ago <= 7:  # 最近7天
                    base_priority = max(1, base_priority - 1)
            except:
                pass
        
        return base_priority
    
    def _calculate_content_hash(self, content: str) -> str:
        """计算内容哈希值"""
        return hashlib.md5(content.encode('utf-8')).hexdigest()
    
    def _build_categories(self) -> Dict:
        """构建分类信息"""
        return {
            "projects": ["Open-Gi-Oh！", "奇华幻相", "凤丹工作室"],
            "technologies": ["记忆系统", "自动化", "进化机制", "Skill开发"],
            "skills": ["Skill Creator", "系统管理", "项目开发", "问题解决"],
            "time_periods": ["最近7天", "本月", "本季度", "今年"]
        }
    
    def _build_aliases(self) -> Dict:
        """构建搜索别名"""
        return {
            "进化": ["进化机制", "evolution", "行为优化"],
            "记忆": ["记忆系统", "memory", "回忆", "加载"],
            "Open-Gi-Oh": ["Open-Gi-Oh！", "游戏王", "卡牌对战", "Agent游戏"],
            "奇华幻相": ["奇华幻相", "游戏项目", "数值平衡"],
            "Skill": ["Skill Creator", "技能开发", "技能学习"]
        }
    
    def _is_index_up_to_date(self, index: Dict) -> bool:
        """检查索引是否是最新的"""
        try:
            last_updated = datetime.fromisoformat(index.get('last_updated', ''))
            # 如果索引是1小时内创建的，认为是新的
            return (datetime.now() - last_updated).total_seconds() < 3600
        except:
            return False
    
    def _save_index(self, index: Dict):
        """保存索引到文件"""
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(self.index_file), exist_ok=True)
            
            with open(self.index_file, 'w', encoding='utf-8') as f:
                json.dump(index, f, ensure_ascii=False, indent=2)
            
            print(f"✅ 索引已保存到: {self.index_file}")
        except Exception as e:
            print(f"❌ 保存索引失败: {e}")
    
    def update_index_for_file(self, file_path: str):
        """更新单个文件的索引"""
        if not os.path.exists(file_path):
            print(f"⚠️  文件不存在: {file_path}")
            return
        
        # 加载现有索引
        if os.path.exists(self.index_file):
            with open(self.index_file, 'r', encoding='utf-8') as f:
                index = json.load(f)
        else:
            index = self.build_index(force_rebuild=True)
            return
        
        # 获取文件信息
        file_info = {
            'path': file_path,
            'relative_path': os.path.relpath(file_path, self.memory_root),
            'filename': os.path.basename(file_path),
            'size_bytes': os.path.getsize(file_path),
            'modified_time': os.path.getmtime(file_path)
        }
        
        # 提取目录信息
        if 'work' in file_path:
            file_info['directory'] = 'work'
        elif 'system' in file_path:
            file_info['directory'] = 'system'
        elif 'archive' in file_path:
            file_info['directory'] = 'archive'
        elif 'personal' in file_path:
            file_info['directory'] = 'personal'
        
        # 索引文件
        indexed_info = self._index_file(file_info)
        if not indexed_info:
            print(f"⚠️  索引文件失败: {file_path}")
            return
        
        # 更新或添加索引条目
        updated = False
        for i, existing_info in enumerate(index['files']):
            if existing_info.get('path') == file_path:
                index['files'][i] = indexed_info
                updated = True
                break
        
        if not updated:
            index['files'].append(indexed_info)
        
        index['last_updated'] = datetime.now().isoformat()
        index['total_files'] = len(index['files'])
        
        # 保存更新后的索引
        self._save_index(index)
        print(f"✅ 文件索引已更新: {file_path}")


def main():
    """命令行入口点"""
    import argparse
    
    parser = argparse.ArgumentParser(description='索引构建器')
    parser.add_argument('--rebuild', action='store_true', help='强制重建索引')
    parser.add_argument('--update-file', help='更新单个文件的索引')
    parser.add_argument('--root', help='记忆根目录路径')
    
    args = parser.parse_args()
    
    builder = IndexBuilder(args.root)
    
    if args.update_file:
        print(f"🔄 更新文件索引: {args.update_file}")
        builder.update_index_for_file(args.update_file)
    else:
        print("🔍 构建记忆索引...")
        index = builder.build_index(force_rebuild=args.rebuild)
        print(f"✅ 索引构建完成: {index['total_files']} 个文件已索引")


if __name__ == '__main__':
    main()