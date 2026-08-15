"""底层大模型统一调用：model / base_url / api_key 全部参数化。

任何 OpenAI 兼容端点（DeepSeek、通义、智谱、Ollama 等）都可接入：
- 各角色文件通过 config.get_agent_config(name) 拿到自己的配置后传入 chat()；
- chat_json() 强制模型输出 JSON，解析失败自动重试，兼容不支持
  response_format 参数的端点（自动降级 + 正则提取）。
"""
import json
import re

from openai import OpenAI


def _extract_json(text: str):
    """从文本中提取 JSON：先整体解析，再尝试剥离 ```json 围栏，再正则找 {..} 块。"""
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if fence:
        try:
            return json.loads(fence.group(1))
        except json.JSONDecodeError:
            pass
    brace = re.search(r"\{.*\}", text, re.DOTALL)
    if brace:
        try:
            return json.loads(brace.group(0))
        except json.JSONDecodeError:
            pass
    raise ValueError(f"无法从模型输出中解析 JSON：{text[:200]}")


def chat(
    system: str,
    user: str,
    model: str,
    base_url: str,
    api_key: str,
    temperature: float = 0.3,
    json_mode: bool = False,
) -> str:
    """单轮对话调用，返回模型文本输出。"""
    client = OpenAI(api_key=api_key, base_url=base_url)
    kwargs = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": temperature,
    }
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
    try:
        resp = client.chat.completions.create(**kwargs)
    except Exception:
        if not json_mode:
            raise
        # 端点不支持 response_format 时降级：去掉该参数重试，靠 prompt 约束 + 提取兜底
        kwargs.pop("response_format", None)
        resp = client.chat.completions.create(**kwargs)
    content = resp.choices[0].message.content or ""
    return content


def chat_json(
    system: str,
    user: str,
    model: str,
    base_url: str,
    api_key: str,
    temperature: float = 0.3,
    retries: int = 2,
) -> dict:
    """调用并要求返回 JSON 对象；解析失败自动重试（共 retries+1 次）。"""
    last_err = None
    for _ in range(retries + 1):
        content = chat(
            system, user, model, base_url, api_key,
            temperature=temperature, json_mode=True,
        )
        try:
            return _extract_json(content)
        except ValueError as e:
            last_err = e
    raise RuntimeError(f"JSON 解析连续失败：{last_err}")
