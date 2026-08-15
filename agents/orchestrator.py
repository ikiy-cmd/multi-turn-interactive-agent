"""总 agent（Orchestrator）：负责把用户需求拆分为可并行的子任务，并汇总各专家结果。

两个职责：
1. split_tasks(requirement, expert_descriptions) -> list[dict]
   输出 JSON 子任务列表，每个子任务包含 id / title / description / expert。
2. summarize(requirement, results) -> str
   合并所有 worker 的执行结果（含失败项），生成面向用户的最终交付。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import get_agent_config  # noqa: E402
from llm_client import chat, chat_json  # noqa: E402

AGENT_NAME = "orchestrator"

SPLIT_SYSTEM_PROMPT = """你是一个任务编排协调者（Orchestrator）。你的职责是把用户需求精细地拆分为若干个相互独立、可以并行执行的子任务，并给每个子任务指派最合适的专家类型。

拆分规则：
1. 子任务数量控制在 1-6 个，粒度适中，彼此独立、可并行执行
2. 每个子任务的描述必须具体明确，包含完成标准
3. 按子任务性质指派专家，例如写调研报告应拆成"背景调研(researcher) → 撰写成文(writer)"
4. 不要派发你无法完成的整体任务，确保子任务覆盖用户需求的全部要点

快速通道：如果用户输入是简单问题（问候、闲聊、事实性提问等），不需要专家团队协作即可直接回答，请不要拆分，直接输出：
{"direct_answer": "你的直接回答"}

只输出一个 JSON 对象（不要输出任何其他文字），二选一：
{"direct_answer": "..."} 或 {"subtasks": [{"id": 1, "title": "子任务标题", "description": "具体任务描述", "expert": "researcher"}]}
"""

SUMMARIZE_SYSTEM_PROMPT = """你是一个任务编排协调者（Orchestrator）。你的专家团队已经并行完成了用户需求的所有子任务，现在需要你合并所有结果，生成一份完整、连贯的最终交付。

汇总规则：
1. 整合所有子任务的结果，去掉重复内容，按逻辑顺序组织
2. 成功的结果要完整呈现其内容，而不是只写"已完成"
3. 失败的子任务要明确说明"该部分未能完成"及失败原因
4. 最终输出面向用户，结构清晰，使用中文
"""


def _config():
    return get_agent_config(AGENT_NAME)


def split_tasks(requirement: str, expert_descriptions: str) -> dict:
    """把用户需求拆分为子任务列表。

    返回 dict，二选一：
    - {"direct_answer": "..."}：简单问题，orchestrator 直接作答（快速通道，跳过派发与汇总）
    - {"subtasks": [...]}：需要专家团队协作的子任务列表
    """
    user = (
        f"可用的专家类型如下：\n{expert_descriptions}\n\n"
        f"请拆分以下用户需求：\n{requirement}"
    )
    cfg = _config()
    data = chat_json(
        SPLIT_SYSTEM_PROMPT, user,
        model=cfg["model"], base_url=cfg["base_url"], api_key=cfg["api_key"],
        temperature=0.2,
    )
    if data.get("direct_answer"):
        return {"direct_answer": data["direct_answer"], "subtasks": []}
    subtasks = data.get("subtasks")
    if not isinstance(subtasks, list) or not subtasks:
        raise ValueError(f"拆分结果格式不正确：{data}")
    for st in subtasks:
        for key in ("id", "title", "description", "expert"):
            if key not in st:
                raise ValueError(f"子任务缺少字段 {key}：{st}")
    return {"direct_answer": "", "subtasks": subtasks}


def summarize(requirement: str, results: list[dict]) -> str:
    """合并所有子任务结果，生成最终交付。"""
    lines = []
    for r in results:
        if r["status"] == "ok":
            lines.append(
                f"[子任务 {r.get('id')} - {r.get('title')} - 专家:{r.get('expert')}]\n{r['content']}"
            )
        else:
            lines.append(
                f"[子任务 {r.get('id')} - {r.get('title')} - 专家:{r.get('expert')}] 执行失败：{r.get('error')}"
            )
    user = f"用户原始需求：\n{requirement}\n\n各子任务执行结果：\n\n" + "\n\n".join(lines)
    cfg = _config()
    return chat(
        SUMMARIZE_SYSTEM_PROMPT, user,
        model=cfg["model"], base_url=cfg["base_url"], api_key=cfg["api_key"],
        temperature=0.5,
    )
