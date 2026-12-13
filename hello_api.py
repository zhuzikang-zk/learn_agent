# hello_api.py v4 —— 加入「切分 + 检索」（RAG 的雏形）
from openai import OpenAI
from mykey import API_KEY  # ← 新增：从 mykey.py 读 Key

# 1) 读材料
with open("material.txt", "r", encoding="utf-8") as f:
    material = f.read()

# 2) 切分：按行切开，去掉空行，得到一小块一小块
chunks = [c.strip() for c in material.split("\n") if c.strip()]

# 3) 建立连接
client = OpenAI(api_key=API_KEY, base_url="https://api.deepseek.com")

# 4) 打分函数：问题里的字，在这一块里出现了几个（越大越相关）
def score(question, chunk):
    return sum(1 for ch in set(question) if ch in chunk)

while True:
    question = input("请输入你的问题（输入 q 退出）：")
    if question == "q":
        print("再见！")
        break

    # 5) 检索：按分数排序，取最相关的 2 块
    ranked = sorted(chunks, key=lambda c: score(question, c), reverse=True)
    top_chunks = ranked[:4]
    context = "\n".join(top_chunks)

    # 6) 拼 prompt —— 这次只塞相关块，不是整份材料
    prompt = f"""你是校园旧书交换日活动的问答助手。
只依据下面的资料回答；资料里没有的，就说"材料未提及"，不要编造。

【资料】
{context}

【问题】
{question}"""

    resp = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": prompt}],
    )

    print("【命中的资料】")
    for i, c in enumerate(top_chunks, 1):
        print(f"  块{i}：{c}")
    print("【回答】", resp.choices[0].message.content)
    print("-" * 40)
