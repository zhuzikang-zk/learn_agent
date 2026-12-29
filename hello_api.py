# hello_api.py v6.1 —— LLM 语义归一化：把口语问题对齐成"材料里的词"，再检索
from openai import OpenAI
from mykey import API_KEY

# 1) 读材料
with open("material.txt", "r", encoding="utf-8") as f:
    material = f.read()

# 2) 切分
chunks = [c.strip() for c in material.split("\n") if c.strip()]

# 3) 建立连接
client = OpenAI(api_key=API_KEY, base_url="https://api.deepseek.com")

def call_llm(prompt, temperature=0):
    resp = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature,
    )
    return resp.choices[0].message.content.strip()

# 4) 新增：让大模型做语义归一化（问题 -> 材料里会出现的检索词）
def normalize_keywords(question):
    numbered = "\n".join(f"{i+1}. {c}" for i, c in enumerate(chunks))
    prompt = f"""下面是一个活动的材料片段。
请把用户的问题改写成用于检索这些片段的关键词：
- 输出 2-5 个关键词，用空格分隔
- 尽量覆盖问题里的每个要点
- 尽量用材料里出现过的原词，不要编造材料没有的词
- 不要编号、不要解释
- 如果问题和材料无关，只输出：无

【材料片段】
{numbered}

【用户问题】
{question}"""
    text = call_llm(prompt)
    if text.strip() in ("无", "无。"):
        return []
    text = text.replace("，", " ").replace(",", " ").replace("、", " ")
    for prefix in ("关键词：", "关键词:", "检索词：", "检索词:"):
        if text.startswith(prefix):
            text = text[len(prefix):]
    return [w for w in text.split() if w]

# 5) 打分：归一化后的关键词，出现在哪块里就得分
def score(keywords, chunk):
    return sum(1 for k in keywords if k in chunk)
def score_chars(question, chunk):
    return sum(1 for ch in set(question) if ch.isalnum() and ch in chunk)

while True:
    question = input("请输入你的问题（输入 q 退出）：")
    if question == "q":
        print("再见！")
        break

    keywords = normalize_keywords(question)
    print("【语义归一化关键词】", keywords)

    if keywords and any(score(keywords, c) > 0 for c in chunks):
        ranked = sorted(chunks, key=lambda c: score(keywords, c), reverse=True)
    else:
        ranked = sorted(chunks, key=lambda c: score_chars(question, c), reverse=True)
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