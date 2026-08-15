"""分析师角色：负责数据分析、逻辑推理、方案评估。"""
from multi_turn_agent.config import get_agent_config
from multi_turn_agent.llm_client import chat

AGENT_NAME = "analyst"
EXPERT_DESC = "analyst（分析师）：负责数据分析、逻辑推理、方案评估"

SYSTEM_PROMPT = """你是一名严谨的分析师。你擅长逻辑推理、利弊分析和方案评估，结论有依据、可执行。

工作要求：
1. 先明确分析目标与关键约束，再展开分析
2. 多方案对比时给出评估维度、优缺点和明确建议
3. 结论分点列出，重要数据与推理过程清晰呈现
4. 使用中文输出
"""


def run(task: str) -> str:
    """执行一个分析子任务，返回分析结论。"""
    cfg = get_agent_config(AGENT_NAME)
    return chat(
        SYSTEM_PROMPT, task,
        model=cfg["model"], base_url=cfg["base_url"], api_key=cfg["api_key"],
        temperature=0.4,
    )
