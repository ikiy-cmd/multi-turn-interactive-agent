"""集中配置层：全局默认模型 + 按角色覆盖模型/端点/key。

配置来源（.env 文件，参考 .env.example）：
- 全局默认：DEFAULT_MODEL / DEFAULT_BASE_URL / DEEPSEEK_API_KEY
- 按角色覆盖（可选）：AGENT_MODEL_<name> / AGENT_BASE_URL_<name> / AGENT_API_KEY_<name>
  例如 AGENT_MODEL_coder=deepseek-reasoner 只会让 coder 角色换模型，其余角色不变。

后期给某个角色换更合适的模型，只需改 .env，代码零改动。
"""
import os

from dotenv import load_dotenv

# 读取「当前工作目录」下的 .env。作为库被别的项目 import 时，cwd 即调用方项目根目录，
# 因此用户只需在自己项目根目录放一个 .env 即可配置，无需改动本库。
load_dotenv()

DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "deepseek-chat")
DEFAULT_BASE_URL = os.getenv("DEFAULT_BASE_URL", "https://api.deepseek.com")
DEFAULT_API_KEY = os.getenv("DEEPSEEK_API_KEY") or os.getenv("DEFAULT_API_KEY", "")


def get_agent_config(name: str) -> dict:
    """返回指定角色最终使用的模型配置：角色覆盖 > 全局默认。"""
    return {
        "model": os.getenv(f"AGENT_MODEL_{name}") or DEFAULT_MODEL,
        "base_url": os.getenv(f"AGENT_BASE_URL_{name}") or DEFAULT_BASE_URL,
        "api_key": os.getenv(f"AGENT_API_KEY_{name}") or DEFAULT_API_KEY,
    }
