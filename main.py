"""命令行入口薄封装：等价于 `mtia` 命令（见 pyproject.toml 的 [project.scripts]）。

保留此文件是为了兼容 `python main.py` 的旧用法。
"""
from multi_turn_agent.main import main

if __name__ == "__main__":
    main()
