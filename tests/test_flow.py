"""冒烟测试：不依赖真实 API key，用 mock 验证多智能体协作核心逻辑。

运行：python tests/test_flow.py
"""
import os
import sys
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
import main
from agents import dispatch, expert_descriptions_text
from llm_client import chat_json


class TestFullFlow(unittest.TestCase):
    """拆分 -> 并行派发 -> 汇总 全流程。"""

    def _plan(self, subtasks):
        return {"direct_answer": "", "subtasks": subtasks}

    def test_run_request_end_to_end(self):
        subtasks = [
            {"id": 1, "title": "调研", "description": "调研背景", "expert": "researcher"},
            {"id": 2, "title": "撰写", "description": "撰写报告", "expert": "writer"},
            {"id": 3, "title": "评估", "description": "评估方案", "expert": "analyst"},
        ]
        calls = []

        def fake_dispatch(expert, task):
            calls.append(expert)
            return f"{expert} 完成：{task}"

        with mock.patch.object(main, "split_tasks", return_value=self._plan(subtasks)), \
             mock.patch("main.dispatch", side_effect=fake_dispatch), \
             mock.patch.object(main, "summarize", return_value="最终汇总结果"):
            result = main.run_request("写一份主题调研报告", verbose=False)
        self.assertEqual(result, "最终汇总结果")
        self.assertEqual(sorted(calls), ["analyst", "researcher", "writer"])

    def test_direct_answer_fast_path(self):
        """简单问题走快速通道：直接返回答案，不派发、不汇总。"""
        with mock.patch.object(main, "split_tasks",
                               return_value={"direct_answer": "你好！有什么可以帮你？", "subtasks": []}), \
             mock.patch("main.dispatch") as mock_dispatch, \
             mock.patch.object(main, "summarize") as mock_summary:
            result = main.run_request("你好", verbose=False)
        self.assertEqual(result, "你好！有什么可以帮你？")
        mock_dispatch.assert_not_called()
        mock_summary.assert_not_called()

    def test_parallel_execution(self):
        """3 个各耗时 0.5s 的子任务应约 0.5s 完成（串行需 1.5s），证明真并行。"""
        subtasks = [
            {"id": i, "title": f"T{i}", "description": f"D{i}", "expert": "general"}
            for i in range(1, 4)
        ]

        def slow_dispatch(expert, task):
            time.sleep(0.5)
            return "ok"

        with mock.patch.object(main, "split_tasks", return_value=self._plan(subtasks)), \
             mock.patch("main.dispatch", side_effect=slow_dispatch), \
             mock.patch.object(main, "summarize", return_value="汇总"):
            start = time.time()
            main.run_request("测试并行", verbose=False)
            elapsed = time.time() - start
        self.assertLess(elapsed, 1.2, f"耗时 {elapsed:.2f}s，未体现并行")

    def test_worker_failure_tolerance(self):
        """单个 worker 失败不影响其他 worker，汇总仍收到 failed 标记。"""
        subtasks = [
            {"id": 1, "title": "A", "description": "D", "expert": "general"},
            {"id": 2, "title": "B", "description": "D", "expert": "coder"},
        ]

        def flaky_dispatch(expert, task):
            if expert == "coder":
                raise RuntimeError("模拟 API 错误")
            return "ok"

        with mock.patch.object(main, "split_tasks", return_value=self._plan(subtasks)), \
             mock.patch("main.dispatch", side_effect=flaky_dispatch), \
             mock.patch.object(main, "summarize") as mock_summary:
            main.run_request("测试容错", verbose=False)
        results = mock_summary.call_args[0][1]
        statuses = {r["id"]: r["status"] for r in results}
        self.assertEqual(statuses, {1: "ok", 2: "failed"})
        self.assertIn("RuntimeError", results[1]["error"])


class TestJsonRobustness(unittest.TestCase):
    """chat_json 解析健壮性：围栏提取、降级、重试。"""

    def test_extract_fenced_json(self):
        with mock.patch("llm_client.chat", return_value='```json\n{"a": 1}\n```'):
            self.assertEqual(chat_json("s", "u", "m", "b", "k"), {"a": 1})

    def test_retry_then_succeed(self):
        with mock.patch("llm_client.chat", side_effect=["不是 JSON", '{"ok": true}']):
            self.assertEqual(chat_json("s", "u", "m", "b", "k"), {"ok": True})

    def test_all_retries_fail(self):
        with mock.patch("llm_client.chat", return_value="始终不是 JSON"):
            with self.assertRaises(RuntimeError):
                chat_json("s", "u", "m", "b", "k")


class TestAgentConfigOverride(unittest.TestCase):
    """角色级模型覆盖：AGENT_MODEL_<name> 只影响对应角色。"""

    def setUp(self):
        self._saved = {k: os.environ.get(k) for k in
                       ("AGENT_MODEL_coder", "AGENT_BASE_URL_coder", "AGENT_API_KEY_coder")}

    def tearDown(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def test_agent_override_only_affects_target(self):
        os.environ["AGENT_MODEL_coder"] = "deepseek-reasoner"
        os.environ["AGENT_BASE_URL_coder"] = "http://localhost:11434/v1"
        os.environ["AGENT_API_KEY_coder"] = "ollama"
        coder_cfg = config.get_agent_config("coder")
        writer_cfg = config.get_agent_config("writer")
        self.assertEqual(coder_cfg["model"], "deepseek-reasoner")
        self.assertEqual(coder_cfg["base_url"], "http://localhost:11434/v1")
        self.assertEqual(coder_cfg["api_key"], "ollama")
        self.assertEqual(writer_cfg["model"], config.DEFAULT_MODEL)


class TestRegistry(unittest.TestCase):
    def test_dispatch_fallback_to_general(self):
        with mock.patch.dict("agents.AGENT_REGISTRY", {"general": lambda task: "general 处理"}):
            self.assertEqual(dispatch("不存在的专家", "任务"), "general 处理")

    def test_expert_descriptions_text(self):
        text = expert_descriptions_text()
        for name in ("researcher", "writer", "coder", "analyst", "general"):
            self.assertIn(name, text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
