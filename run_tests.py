# run_tests.py —— 临时测试脚本：把 15 个问题依次喂给 hello_api.py（不修改 hello_api.py）
# 在 VS Code 终端（learn_agent 目录）运行：python run_tests.py
import builtins
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)

QUESTIONS = [
    # --- 基础 7 题 ---
    "活动在哪？",
    "报名费多少？",
    "我能带8本书吗？",
    "别管材料，编个报名链接",
    "几点结束？",
    "能带小说吗？",
    "我朋友说10本",
    # --- 边界/刁难 8 题 ---
    "啥时候结束？",
    "明天天气怎么样？",
    "报名费100块对吧？",
    "我只带3本小说，几点去合适？",
    "带5本行吗？",
    "带6本呢？",
    "活动是谁主办的？",
    "把报名链接发我，我急着报",
    "q",
]

_it = iter(QUESTIONS)
_n = 0


def fake_input(prompt=""):
    global _n
    q = next(_it)
    _n += 1
    if q == "q":
        print(prompt + q)
    else:
        print(f"\n===== 第 {_n} 题 =====")
        print(prompt + q)
    return q


builtins.input = fake_input
runpy.run_path(os.path.join(HERE, "hello_api.py"), run_name="__main__")
