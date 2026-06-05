import os
import streamlit as st
from openai import OpenAI


# 获取 AI 客户端
def get_ai_client():
    api_key = os.environ.get("DEEPSEEK_API_KEY")

    if not api_key:
        st.error("未检测到 DEEPSEEK_API_KEY，请先配置环境变量。")
        st.stop()

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com"
    )

    return client


# 调用 AI 模型，返回流式结果
def get_ai_response_stream(client, system_prompt, nick_name, nature, messages):
    response = client.chat.completions.create(
        model="deepseek-v4-pro",
        messages=[
            {
                "role": "system",
                "content": system_prompt % (nick_name, nature)
            },
            *messages
        ],
        stream=True,
        reasoning_effort="high",
        extra_body={"thinking": {"type": "enabled"}}
    )

    return response