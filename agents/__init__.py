"""agents 包：角色注册表。

- AGENT_REGISTRY：专家名 -> run(task) 函数映射（新增角色时在此登记）
- expert_descriptions_text()：生成给 orchestrator 使用的专家说明
- dispatch(expert, task)：按专家名派发；未知专家名回退到 general
"""
from .general import EXPERT_DESC as desc_general, run as run_general
from .researcher import EXPERT_DESC as desc_researcher, run as run_researcher
from .writer import EXPERT_DESC as desc_writer, run as run_writer
from .coder import EXPERT_DESC as desc_coder, run as run_coder
from .analyst import EXPERT_DESC as desc_analyst, run as run_analyst

AGENT_REGISTRY = {
    "general": run_general,
    "researcher": run_researcher,
    "writer": run_writer,
    "coder": run_coder,
    "analyst": run_analyst,
}

EXPERT_DESCRIPTIONS = {
    "general": desc_general,
    "researcher": desc_researcher,
    "writer": desc_writer,
    "coder": desc_coder,
    "analyst": desc_analyst,
}


def expert_descriptions_text() -> str:
    """生成给 orchestrator 拆分任务用的专家列表文本。"""
    return "\n".join(f"- {desc}" for desc in EXPERT_DESCRIPTIONS.values())


def dispatch(expert: str, task: str) -> str:
    """按专家名派发子任务；未知专家名回退到通用助手。"""
    fn = AGENT_REGISTRY.get(expert) or AGENT_REGISTRY["general"]
    return fn(task)
