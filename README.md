# Multi-turn Interactive Agent

开箱即用的**多智能体协作基础框架**:总 Agent(Orchestrator)把你的需求拆成子任务,并行派发给五位角色专家,再汇总成一份完整答案。

> ⚠️ 这是一个**基础框架**,不是成品应用。五位专家的提示词、任务拆分策略、角色数量都是你的创作空间——fork 它、改造它、把它变成你的产品。

## 架构

```
用户需求
   ↓
orchestrator(拆分任务,生成 JSON 子任务列表)
   ↓ 并行派发(ThreadPoolExecutor)
┌──────┬────────┬───────┬───────┬─────────┐
│researcher│writer│coder │analyst│general  │
└──────┴────────┴───────┴───────┴─────────┘
   ↓ 回收结果(单专家失败不影响其他)
orchestrator(汇总总结)
   ↓
最终答案
```

- 简单问题自动走"快速通道",跳过专家团队直接作答
- 基于 DeepSeek,仅依赖 `openai` + `python-dotenv` 两个包

## 快速上手

```bash
pip install -r requirements.txt
cp .env.example .env   # 填入你的 DEEPSEEK_API_KEY
python main.py
```

## 配置(改 .env 即可,代码零改动)

- 全局默认:`DEFAULT_MODEL` / `DEFAULT_BASE_URL` / `DEEPSEEK_API_KEY`
- 按角色覆盖(可选):`AGENT_MODEL_<角色名>` / `AGENT_BASE_URL_<角色名>` / `AGENT_API_KEY_<角色名>`
- 角色名:orchestrator / general / researcher / writer / coder / analyst

例如只给 coder 换 reasoning 模型、给 writer 换本地 Ollama:

```
AGENT_MODEL_coder=deepseek-reasoner
AGENT_BASE_URL_writer=http://localhost:11434/v1
AGENT_API_KEY_writer=ollama
```

## 自定义你的框架

- 新增专家:在 `agents/` 写一个模块,到 `agents/__init__.py` 的 `AGENT_REGISTRY` 登记
- 调整拆分策略:改 `agents/orchestrator.py` 的提示词
- 更换底层模型:改 `.env`,支持任意 OpenAI 兼容接口

## License

基础框架,自由修改使用。
