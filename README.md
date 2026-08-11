# 🤖 MiniCode AI Coding Agent

> 参考 Claude Code 架构设计的终端与代码库全栈 AI Agent 执行系统，基于 Query Loop 与受控 Tool Calling 构建任务推理闭环。

---

## 🌟 核心技术亮点

- 🔄 **ReAct (Query Loop) 任务闭环**：基于观察-思考-行动循环打造端到端执行闭环，具备终端报错捕获与环境感知（如 OS 指令自愈切换）能力。
- 🎯 **Skill 二阶段分层路由**：将原子 Tool 与高层 Skill 分层解耦，通过“意图识别 + 边界约束”实现二阶段召回，降低检索噪声与 Token 消耗。
- 📦 **分层上下文压缩治理**：针对大日志/超长工具输出实施“外置化磁盘存储 + 缓存友好型占位压缩”，优化 Prompt Cache 命中率并提升长会话稳定性。
- 🧠 **自进化程序性记忆沉淀**：构建“执行-反思-提炼-分类存储-按需复用”闭环，实现跨会话规则复用与错误修复加速。
- 🛡️ **Human-in-the-Loop 多层安全防线**：内置高危命令正则拦截与 CLI 终端交互确认机制，防止破坏性指令（如 `rm -rf`）误执行。
- 🌐 **中心化多 Agent 受控协作**：主控 Agent 统一规划与质量控制，受控派发 Security、Refactor 与 TestGen 专职子 Agent 并行处理复杂代码 Review 任务。

---

## 📂 项目工程架构

```text
minicode_agent/
├── config/             # 集中配置中心 (Settings & .env 加载)
├── interfaces/         # Pydantic 强类型数据 Schemas 规范
├── core/               # ReAct 驱动引擎、主控 Agent 与专职子 Agent 团队
├── skills/             # Skill 二阶段分层路由与注册中心
├── memory/             # 自进化记忆沉淀与按需检索管理器
├── context/            # 分层上下文压缩与外置存储治理器
├── security/           # 规则拦截与 Human-in-the-Loop 安全防线
└── utils/              # 终端执行器与原子工具映射
```

# 🚀快速开始(Quick Start)
1. 环境准备与依赖安装  
git clone [https://github.com/tenyzhou/minicode_agent.git](https://github.com/tenyzhou/minicode_agent.git)  
cd minicode_agent  
pip install -r requirements.txt
2. 配置环境变量
在项目根目录下配置 .env 文件：  
OPENAI_API_KEY=your_api_key_here
OPENAI_BASE_URL=[https://api.deepseek.com](https://api.deepseek.com)
MODEL_NAME=deepseek-chat  
3. 运行测试验证  
#验证ReAct核心闭环与多Agent代码Review功能  
python test_step4.py  
