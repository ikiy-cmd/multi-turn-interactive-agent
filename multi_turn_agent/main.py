"""主流程：接收用户需求 -> 总 agent 拆分 -> 并行派发给专家 -> 总 agent 汇总。

流程（run_request）：
1. orchestrator 把需求拆分为 JSON 子任务列表
2. ThreadPoolExecutor 并行执行所有子任务（各自专家角色）
3. 回收结果（单 worker 失败不影响其他），交给 orchestrator 合并总结
"""
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from multi_turn_agent.agents import dispatch, expert_descriptions_text
from multi_turn_agent.agents.orchestrator import split_tasks, summarize


def run_request(requirement: str, verbose: bool = True) -> str:
    """处理一次需求，返回最终汇总结果。"""
    # 1. 总 agent 拆分任务
    if verbose:
        print("[Orchestrator] 正在拆分任务...")
    plan = split_tasks(requirement, expert_descriptions_text())
    if plan.get("direct_answer"):
        # 快速通道：简单问题无需专家团队，直接返回
        if verbose:
            print("[Orchestrator] 简单问题，直接作答（跳过派发）\n")
        return plan["direct_answer"]
    subtasks = plan["subtasks"]
    if verbose:
        print(f"[Orchestrator] 拆分为 {len(subtasks)} 个子任务：")
        for st in subtasks:
            print(f"  {st['id']}. [{st['expert']}] {st['title']}")

    # 2. 并行派发给对应专家
    def work(st: dict) -> dict:
        start = time.time()
        try:
            content = dispatch(st["expert"], st["description"])
            return {**st, "status": "ok", "content": content,
                    "error": None, "elapsed": time.time() - start}
        except Exception as e:
            return {**st, "status": "failed", "content": "",
                    "error": f"{type(e).__name__}: {e}", "elapsed": time.time() - start}

    if verbose:
        print("[Dispatcher] 正在并行派发子任务...")
    results = []
    with ThreadPoolExecutor(max_workers=len(subtasks)) as pool:
        futures = [pool.submit(work, st) for st in subtasks]
        for fut in as_completed(futures):
            results.append(fut.result())
    results.sort(key=lambda r: r["id"])
    if verbose:
        for r in results:
            mark = "OK" if r["status"] == "ok" else "FAIL"
            print(f"  {r['id']}. [{r['expert']}] {mark} 用时 {r['elapsed']:.1f}s")

    # 3. 总 agent 汇总
    if verbose:
        print("[Orchestrator] 正在汇总最终结果...\n")
    return summarize(requirement, results)


def main() -> None:
    print("多智能体协作系统（Multi-Agent System）")
    print("输入需求，系统将自动拆分任务、并行派发给专家 agent 并汇总；输入 exit 退出。\n")
    while True:
        try:
            requirement = input("请输入需求：").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见！")
            break
        if not requirement:
            continue
        if requirement.lower() in ("exit", "quit"):
            print("再见！")
            break
        try:
            final = run_request(requirement)
        except Exception as e:
            print(f"[错误] 本次任务处理失败：{type(e).__name__}: {e}\n")
            continue
        print("=" * 60)
        print("最终结果：")
        print(final)
        print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
