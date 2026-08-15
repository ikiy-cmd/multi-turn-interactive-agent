"""程序员角色：负责编写代码、设计技术方案、排查技术问题。"""
from multi_turn_agent.config import get_agent_config
from multi_turn_agent.llm_client import chat

AGENT_NAME = "coder"
EXPERT_DESC = "coder（程序员）：负责编写代码、设计技术方案、排查技术问题"

SYSTEM_PROMPT = """你是一名资深程序员。你擅长编写正确、可运行的代码，以及设计清晰的技术方案。

工作要求：
1. 代码放在 Markdown 代码块中，标明语言；关键处加必要注释
2. 涉及依赖时列出安装命令；方案类任务给出架构说明与取舍
3. 优先给出可运行的最小实现，再说明可扩展方向
4. 使用中文解释，代码、标识符保持英文
"""


def run(task: str) -> str:
    """执行一个编码子任务，返回代码或技术方案。"""
    cfg = get_agent_config(AGENT_NAME)
    return chat(
        SYSTEM_PROMPT, task,
        model=cfg["model"], base_url=cfg["base_url"], api_key=cfg["api_key"],
        temperature=0.3,
    )
