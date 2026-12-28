# hello_api.py v5 —— 加入「同义词扩展」的检索（修 v4 综合题漏召回）
from openai import OpenAI
from mykey import API_KEY

# 1) 读材料
with open("material.txt", "r", encoding="utf-8") as f:
    material = f.read()

# 2) 切分
chunks = [c.strip() for c in material.split("\n") if c.strip()]

# 3) 建立连接
client = OpenAI(api_key=API_KEY, base_url="https://api.deepseek.com")

# 4) 新增：同义词/口语说法 -> 材料里可能出现的词
SYNONYMS = {
    "几点": "时间",
    "什么时候": "时间",
    "啥时候": "时间",
    "何时": "时间",
    "在哪": "地点",
    "哪里": "地点",
    "哪儿": "地点",
    "能带": "携带",
    "可以带": "携带",
    "带多少": "最多 携带",
    "几本": "本 最多",
}

def expand(question):
    extra = []
    for key, word in SYNONYMS.items():
        if key in question:
            extra.append(word)
    return question + " " + " ".join(extra)

def clean(text):
    # 去标点/空白，减少噪音（保留中文、字母、数字）
    return "".join(ch for ch in text if ch.isalnum())

# 5) 打分：先同义扩展，再去标点，按字重合
def score(question, chunk):
    q = set(clean(expand(question)))
    return sum(1 for ch in q if ch in chunk)

while True:
    question = input("请输入你的问题（输入 q 退出）：")
    if question == "q":
        print("再见！")
        break

    ranked = sorted(chunks, key=lambda c: score(question, c), reverse=True)
    top_chunks = ranked[:4]
    context = "\n".join(top_chunks)

    prompt = f"""你是校园旧书交换日活动的问答助手。
只依据下面的资料回答；资料里没有的，就说"材料未提及"，不要编造。
如果资料能直接推出结论（例如"每人最多携带5本"→ 带6本不行），
请直接给出结论，不要只回"材料未提及"；只有资料完全没有依据时才说"材料未提及"。

【资料】
{context}

【问题】
{question}"""

    resp = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )

    print("【命中的资料】")
    for i, c in enumerate(top_chunks, 1):
        print(f"  块{i}：{c}")
    print("【回答】", resp.choices[0].message.content)
    print("-" * 40)
