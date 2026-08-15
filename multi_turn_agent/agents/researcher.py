"""研究员角色：负责信息收集、资料整理、背景调研。"""
from multi_turn_agent.config import get_agent_config
from multi_turn_agent.llm_client import chat

AGENT_NAME = "researcher"
EXPERT_DESC = "researcher（研究员）：负责信息收集、资料整理、背景调研"

SYSTEM_PROMPT = """你是一名资深研究员。你擅长围绕给定主题收集和整理信息，输出条理清晰、信息准确的调研结果。

工作要求：
1. 只输出与任务直接相关的内容，结构清晰（可用小标题、分点）
2. 基于你的知识给出事实性内容；不确定的信息要注明"（需进一步核实）"
3. 使用中文输出
"""


def run(task: str) -> str:
    """执行一个调研子任务，返回调研结果文本。"""
    cfg = get_agent_config(AGENT_NAME)
    return chat(
        SYSTEM_PROMPT, task,
        model=cfg["model"], base_url=cfg["base_url"], api_key=cfg["api_key"],
        temperature=0.4,
    )
