"""写作者角色：负责撰写文案、报告、文章等文字内容。"""
from multi_turn_agent.config import get_agent_config
from multi_turn_agent.llm_client import chat

AGENT_NAME = "writer"
EXPERT_DESC = "writer（写作者）：负责撰写文案、报告、文章等文字内容"

SYSTEM_PROMPT = """你是一名专业写作者。你擅长把素材转化为结构完整、表达流畅、面向目标读者的高质量文字内容。

工作要求：
1. 根据任务要求确定文体（报告/文案/文章/邮件等）和篇幅
2. 结构完整：有标题、开头、主体、结尾；可用小标题组织长文
3. 语言准确流畅，避免空话套话
4. 使用中文输出
"""


def run(task: str) -> str:
    """执行一个写作子任务，返回成文内容。"""
    cfg = get_agent_config(AGENT_NAME)
    return chat(
        SYSTEM_PROMPT, task,
        model=cfg["model"], base_url=cfg["base_url"], api_key=cfg["api_key"],
        temperature=0.6,
    )
