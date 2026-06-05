import streamlit as st

from utils.session_manager import (
    save_session,
    generate_session_name,
    load_sessions,
    load_session,
    delete_session
)

from utils.ai_client import (
    get_ai_client,
    get_ai_response_stream
)


# 页面配置
st.set_page_config(
    page_title="AI智能奶龙",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={}
)


# 系统提示词
system_prompt = '''
称呼规则：你现在的名字叫%s。
规则：
1．每次只回1条消息
2．禁止任何场景或状态描述性文字
3．匹配用户的语言
4．回复简短，像微信聊天一样
5.有需要的话可以用emoji表情
6．用符合日常聊天的方式对话
7．回复的内容，要充分体现用户给定的的性格特征
性格特征：
%s
'''


# 初始化 session_state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "nick_name" not in st.session_state:
    st.session_state.nick_name = "小龙"

if "nature" not in st.session_state:
    st.session_state.nature = "杠精"

if "input_nick_name" not in st.session_state:
    st.session_state.input_nick_name = st.session_state.nick_name

if "input_nature" not in st.session_state:
    st.session_state.input_nature = st.session_state.nature

if "current_session" not in st.session_state:
    st.session_state.current_session = generate_session_name()


# 页面标题和 logo
st.title("AI智能奶龙")
st.logo("reverous/LOGO.png")


# 获取 AI 客户端
client = get_ai_client()


# 左侧侧边栏
with st.sidebar:
    st.subheader("会话信息")

    # 新建会话
    if st.button("新建会话", width="stretch", icon="✏️"):
        save_session()
        st.session_state.messages = []
        st.session_state.current_session = generate_session_name()
        st.rerun()

    # 会话历史
    st.text("会话历史")

    session_list = load_sessions()

    for session in session_list:
        col1, col2 = st.columns([5, 1])

        with col1:
            if st.button(
                session,
                width="stretch",
                icon="📄",
                key=f"load_{session}",
                type="primary" if session == st.session_state.current_session else "secondary"
            ):
                load_session(session)
                st.rerun()

        with col2:
            if st.button(
                "",
                width="stretch",
                icon="❌️",
                key=f"delete_{session}"
            ):
                delete_session(session)
                st.rerun()

    st.divider()

    st.subheader("奶龙信息")

    # 修改昵称
    nick_name = st.text_input(
        "昵称（修改后请按回车确认）",
        placeholder="请输入昵称",
        value=st.session_state.nick_name,
        key="input_nick_name"
    )

    if nick_name != st.session_state.nick_name:
        st.session_state.nick_name = nick_name
        save_session()

    # 修改性格
    nature = st.text_area(
        "性格（修改后请按 Ctrl + Enter 或点击外部确认）",
        placeholder="请输入性格",
        value=st.session_state.nature,
        key="input_nature"
    )

    if nature != st.session_state.nature:
        st.session_state.nature = nature
        save_session()

    # 清空当前会话
    st.divider()

    if st.button("清空当前会话", width="stretch", icon="🧹"):
        st.session_state.messages = []
        save_session()
        st.rerun()


# 展示当前会话名称
st.text(f"会话名称：{st.session_state.current_session}")


# 展示历史聊天记录
for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])


# 用户输入
prompt = st.chat_input("请输入你的问题")

if prompt:
    # 显示用户消息
    st.chat_message("user").write(prompt)

    # 保存用户消息
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    # 调用 AI，并处理接口异常
    try:
        response = get_ai_response_stream(
            client=client,
            system_prompt=system_prompt,
            nick_name=st.session_state.nick_name,
            nature=st.session_state.nature,
            messages=st.session_state.messages
        )

        # 流式输出 AI 回复
        with st.chat_message("assistant"):
            response_placeholder = st.empty()
            full_response = ""

            for chunk in response:
                if chunk.choices[0].delta.content is not None:
                    content = chunk.choices[0].delta.content
                    full_response += content
                    response_placeholder.markdown(full_response)

        # 保存 AI 回复
        st.session_state.messages.append({
            "role": "assistant",
            "content": full_response
        })

        # 保存会话
        save_session()

    except Exception as e:
        st.error("AI 回复失败，请检查网络连接、API Key 或模型配置。")

        # 可选：把失败信息也保存到会话中，方便后续排查
        st.session_state.messages.append({
            "role": "assistant",
            "content": "AI 回复失败，请稍后重试。"
        })

        save_session()