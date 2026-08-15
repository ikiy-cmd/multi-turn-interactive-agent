"""multi_turn_agent：多智能体协作基础框架。

开箱即用：总 Agent（Orchestrator）把需求拆成子任务，并行派发给五位角色专家，
再汇总成一份完整答案。

典型用法：
    from multi_turn_agent import run_request
    answer = run_request("写一份关于 X 的调研报告")

配置通过环境变量 / .env 文件（参考 .env.example）完成，代码零改动。
"""
from multi_turn_agent.main import run_request

__all__ = ["run_request"]

__version__ = "0.1.0"
