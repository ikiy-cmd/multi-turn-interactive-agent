# Multi-turn Interactive Agent

> 🎓 **学习用途项目**：本仓库用于**学习与研究**多智能体（Multi-Agent）协作的架构设计与实现，仅供学习交流，请勿直接用于生产环境。欢迎 clone / fork / 改造，把它当作理解「Orchestrator + 专家团队」模式的示例与练习素材。

开箱即用的**多智能体协作基础框架**：总 Agent（Orchestrator）把你的需求拆成子任务，并行派发给五位角色专家，再汇总成一份完整答案。

> ⚠️ 这是一个**基础框架**，不是成品应用。五位专家的提示词、任务拆分策略、角色数量都是你的创作空间——fork 它、改造它、把它变成你的产品。

## 特性

- **总 Agent 编排**：自动把需求拆分为可并行的 JSON 子任务列表，并给每个子任务指派最合适的专家
- **五位角色专家并行协作**：researcher / writer / coder / analyst / general，基于 `ThreadPoolExecutor` 并行执行
- **快速通道**：简单问题（问候、闲聊、事实性提问）自动跳过专家团队直接作答
- **单专家失败不影响整体**：某个 worker 失败只标记该部分，其余结果照常汇总
- **配置零代码**：改 `.env` 即可切换模型、端点、API key，支持任意 OpenAI 兼容接口（DeepSeek、通义、智谱、Ollama 等）
- **可作为库安装**：`pip install` 后 `import` 即用，也可 `mtia` 命令行运行

## 架构

```
用户需求
   ↓
orchestrator(拆分任务，生成 JSON 子任务列表)
   ↓ 并行派发(ThreadPoolExecutor)
┌──────┬────────┬───────┬───────┬─────────┐
│researcher│writer│coder │analyst│general  │
└──────┴────────┴───────┴───────┴─────────┘
   ↓ 回收结果(单专家失败不影响其他)
orchestrator(汇总总结)
   ↓
最终答案
```

仅依赖 `openai` + `python-dotenv` 两个包。

## 作为库安装使用（推荐）

### 1. 安装

从 GitHub 直接安装（把 `<你的用户名>` 换成你的 GitHub 用户名）：

```bash
pip install git+https://github.com/<你的用户名>/multi-turn-interactive-agent.git
```

### 2. 配置

在你自己的项目根目录放一个 `.env` 文件（参考本仓库的 `.env.example`），至少填上 API key：

```env
DEEPSEEK_API_KEY=你的 key
```

### 3. 使用

```python
from multi_turn_agent import run_request

answer = run_request("写一份关于大模型 Agent 的调研报告")
print(answer)
```

也可以用命令行交互式运行：

```bash
mtia
```

## 直接运行（开发 / 演示）

```bash
git clone https://github.com/<你的用户名>/multi-turn-interactive-agent.git
cd multi-turn-interactive-agent
pip install -r requirements.txt
cp .env.example .env   # 填入你的 DEEPSEEK_API_KEY
python main.py
```

## 配置（改 .env 即可，代码零改动）

- 全局默认：`DEFAULT_MODEL` / `DEFAULT_BASE_URL` / `DEEPSEEK_API_KEY`
- 按角色覆盖（可选）：`AGENT_MODEL_<角色名>` / `AGENT_BASE_URL_<角色名>` / `AGENT_API_KEY_<角色名>`
- 角色名：orchestrator / general / researcher / writer / coder / analyst

例如只给 coder 换 reasoning 模型、给 writer 换本地 Ollama：

```
AGENT_MODEL_coder=deepseek-reasoner
AGENT_BASE_URL_writer=http://localhost:11434/v1
AGENT_API_KEY_writer=ollama
```

> 作为库被 import 时，框架读取的是**你当前工作目录**下的 `.env`，所以只需在你自己的项目根目录维护一份配置即可。

## 自定义你的框架

- 新增专家：在 `multi_turn_agent/agents/` 写一个模块，到 `multi_turn_agent/agents/__init__.py` 的 `AGENT_REGISTRY` 登记
- 调整拆分策略：改 `multi_turn_agent/agents/orchestrator.py` 的提示词
- 更换底层模型：改 `.env`，支持任意 OpenAI 兼容接口

## License

基础框架，自由修改使用。
