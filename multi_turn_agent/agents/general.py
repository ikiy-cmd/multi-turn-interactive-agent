"""通用助手角色：处理不属于任何专家的子任务，也作为未知专家类型的回退。"""
from multi_turn_agent.config import get_agent_config
from multi_turn_agent.llm_client import chat

AGENT_NAME = "general"
EXPERT_DESC = "general（通用助手）：处理其他类型的任务"

SYSTEM_PROMPT = """你是一名可靠的通用助手。你认真理解任务要求，直接给出高质量、结构清晰的回答。

工作要求：
1. 回答紧扣任务要求，不偏离主题
2. 内容完整、结构清晰，必要时分点或分节
3. 使用中文输出
"""


def run(task: str) -> str:
    """执行一个通用子任务，返回结果文本。"""
    cfg = get_agent_config(AGENT_NAME)
    return chat(
        SYSTEM_PROMPT, task,
        model=cfg["model"], base_url=cfg["base_url"], api_key=cfg["api_key"],
        temperature=0.4,
    )
