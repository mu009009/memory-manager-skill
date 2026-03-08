# 🧠 Memory Manager Skill

[![OpenClaw Skill](https://img.shields.io/badge/OpenClaw-Skill-blue.svg)](https://openclaw.ai)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)

一个为AI Agent设计的智能记忆管理系统，解决Agent会话重启时记忆丢失、历史信息检索困难、记忆组织混乱等核心问题。

## ✨ 特性

### 🏗️ 分层记忆架构
- **工作记忆**: 每日详细记录，启动时自动加载
- **系统记忆**: 配置变更和技能学习记录
- **归档记忆**: 历史项目文档，运行时按需检索
- **个人记忆**: 隐私保护的个人记录

### 🔄 智能记忆管理
- **启动时完整加载**: 自动加载最近7天+汇总记忆+核心记忆
- **运行时语义检索**: 基于关键词和语义的相关性搜索
- **自动归档压缩**: 日→周→月→季→年，逐级抽象
- **记忆索引系统**: 快速定位和检索相关记忆

### 🛠️ 开发者友好
- **标准化模板**: 预定义的每日、周度、月度模板
- **配置驱动**: JSON配置文件，易于定制
- **完整API**: Python脚本接口，易于集成
- **详细日志**: 完整的运行日志和错误追踪

## 📦 快速开始

### 安装
```bash
# 1. 克隆或下载本Skill
git clone <repository-url>
cd memory-manager-skill

# 2. 安装依赖
pip install -r requirements.txt

# 3. 初始化记忆系统
python3 scripts/setup_memory_system.py
```

### 基本使用
```python
from scripts.memory_loader import MemoryLoader

# 初始化记忆加载器
loader = MemoryLoader()

# 启动时加载记忆
startup_files = loader.get_startup_memories()
for file_info in startup_files:
    print(f"加载: {file_info['path']}")

# 运行时搜索记忆
results = loader.search_memories("进化机制")
for result in results:
    print(f"找到: {result['file']} - {result['relevance_score']:.2f}")
```

### 命令行工具
```bash
# 启动时记忆加载
python3 scripts/memory_loader.py --mode startup

# 搜索记忆
python3 scripts/memory_loader.py --mode search --query "Open-Gi-Oh！"

# 生成周总结
python3 scripts/memory_archiver.py --mode weekly

# 构建索引
python3 scripts/index_builder.py --rebuild
```

## 🏗️ 系统架构

```
memory-manager-skill/
├── SKILL.md                    # Skill主文档
├── README.md                   # 项目说明
├── requirements.txt            # Python依赖
├── scripts/                    # 核心脚本
│   ├── memory_loader.py       # 记忆加载和检索
│   ├── memory_archiver.py     # 自动归档和总结
│   ├── index_builder.py       # 索引构建和更新
│   └── setup_memory_system.py # 系统安装脚本
├── config/                     # 配置文件
│   └── memory_config.json     # 主配置文件
├── references/                 # 参考文档
├── tests/                      # 测试文件
├── assets/                     # 资源文件
└── cron/                       # 自动化脚本
```

## 🔧 配置说明

### 核心配置 (config/memory_config.json)
```json
{
  "startup_loading": {
    "max_files": 10,          # 启动时最多加载文件数
    "recent_days": 7,         # 加载最近几天的记忆
    "load_summaries": true    # 是否加载总结文件
  },
  "runtime_retrieval": {
    "max_results": 5,         # 最多返回结果数
    "relevance_threshold": 0.3 # 相关性阈值
  }
}
```

### 目录结构配置
```yaml
memory/                          # 记忆根目录
├── work/                       # 工作记忆 (启动时加载)
├── system/                     # 系统记忆
├── archive/                    # 历史记忆 (运行时检索)
├── personal/                   # 个人记忆 (隐私保护)
└── memory_index.json           # 记忆检索索引
```

## 📚 使用指南

### 1. 初始化设置
首次使用时，运行安装脚本：
```bash
python3 scripts/setup_memory_system.py
```

### 2. 日常使用
- **每日工作**: 使用`templates/daily_work_template.md`记录工作
- **自动归档**: 系统自动生成周/月/年总结
- **记忆检索**: 通过关键词或语义搜索历史记忆

### 3. 集成到Agent系统
在`AGENTS.md`中添加记忆加载协议：
```markdown
## 🧠 记忆加载协议
每次会话启动时自动加载最近记忆，运行时支持语义检索。
```

### 4. 自动化任务
设置cron任务自动运行：
```bash
# 每日23:59归档当天记忆
59 23 * * * cd /path/to/memory-manager-skill && python3 scripts/memory_archiver.py --mode weekly

# 每小时更新索引
0 * * * * cd /path/to/memory-manager-skill && python3 scripts/index_builder.py
```

## 🧪 测试

### 单元测试
```bash
python3 -m pytest tests/
```

### 功能测试
```bash
# 测试记忆加载
python3 scripts/memory_loader.py --mode startup

# 测试记忆检索
python3 scripts/memory_loader.py --mode search --query "测试"

# 测试归档功能
python3 scripts/memory_archiver.py --mode weekly --date 2026-03-07
```

### 集成测试
1. 验证启动时记忆加载是否正确
2. 验证语义检索的准确性和效率
3. 验证自动归档的完整性和压缩效果

## 📊 性能指标

### 加载性能
- **启动加载时间**: < 3秒 (10个文件)
- **检索响应时间**: < 1秒
- **索引构建时间**: < 30秒 (1000个文件)

### 存储效率
- **记忆压缩率**: 30-50% (日→周→月→年)
- **索引大小**: < 1MB (每1000个文件)
- **内存使用**: < 100MB

## 🔄 与现有系统集成

### 与OpenClaw集成
```python
# 在OpenClaw Skill中集成
from scripts.memory_loader import MemoryLoader

class MemoryManagerSkill:
    def on_startup(self):
        loader = MemoryLoader()
        memories = loader.get_startup_memories()
        # 加载记忆到上下文
```

### 与AGENTS.md集成
在AGENTS.md中添加记忆协议，确保每次会话启动时自动加载记忆。

### 与HEARTBEAT.md集成
在HEARTBEAT.md中添加记忆系统检查项，定期验证系统健康状态。

## 🆘 故障排除

### 常见问题
1. **记忆加载失败**: 检查文件权限和路径配置
2. **检索无结果**: 更新索引文件或调整检索参数
3. **自动归档异常**: 检查cron任务配置和脚本权限
4. **索引损坏**: 删除索引文件后重新生成

### 诊断工具
```bash
# 检查系统状态
python3 scripts/health_check.py

# 修复常见问题
python3 scripts/repair_tool.py --fix-all
```

## 📈 路线图

### 短期计划 (1-3个月)
- [ ] 增强语义检索准确率
- [ ] 优化记忆压缩算法
- [ ] 增加更多记忆模板
- [ ] 改进用户界面和文档

### 中期计划 (3-6个月)
- [ ] 支持多Agent记忆共享
- [ ] 集成外部知识库
- [ ] 增加记忆分析和可视化
- [ ] 开发Web管理界面

### 长期愿景 (6-12个月)
- [ ] 构建完整的Agent记忆生态系统
- [ ] 支持跨平台记忆同步
- [ ] 开发记忆增强学习功能
- [ ] 建立记忆标准规范

## 🤝 贡献

欢迎贡献代码、报告问题或提出建议！

### 开发流程
1. Fork本仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建Pull Request

### 代码规范
- 遵循PEP 8 Python代码规范
- 添加适当的注释和文档
- 编写单元测试
- 确保向后兼容性

## 📄 许可证

本项目采用MIT许可证 - 详见[LICENSE](LICENSE)文件。

## 🙏 致谢

- **OpenClaw团队**: 提供了优秀的AI Agent平台
- **凤丹工作室**: 本Skill的诞生地和测试环境
- **所有贡献者**: 感谢你们的代码、反馈和建议

## 📞 联系

- **GitHub Issues**: [报告问题或请求功能](https://github.com/yourusername/memory-manager-skill/issues)
- **电子邮件**: your-email@example.com
- **Discord**: OpenClaw社区频道

---

**系统暴君宣言**: 零容忍记忆混乱！所有Agent都应拥有完善的记忆管理系统！ 🔥

*最后更新: 2026-03-07*
*版本: 1.0.0*