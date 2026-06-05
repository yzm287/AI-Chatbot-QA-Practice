import os
import json
from datetime import datetime
import streamlit as st


# 生成会话名称
def generate_session_name():
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")


# 保存当前会话
def save_session():
    if st.session_state.current_session:
        session_data = {
            "nick_name": st.session_state.nick_name,
            "nature": st.session_state.nature,
            "current_session": st.session_state.current_session,
            "messages": st.session_state.messages
        }

        if not os.path.exists("session"):
            os.mkdir("session")

        with open(f"session/{st.session_state.current_session}.json", "w", encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=4)


# 加载所有会话名称
def load_sessions():
    session_list = []

    if os.path.exists("session"):
        file_list = os.listdir("session")
        for file in file_list:
            if file.endswith(".json"):
                session_list.append(file[:-5])

    session_list.sort(reverse=True)
    return session_list


# 加载指定会话
def load_session(session_name):
    try:
        if os.path.exists(f"session/{session_name}.json"):
            with open(f"session/{session_name}.json", "r", encoding="utf-8") as f:
                session_data = json.load(f)

                # 恢复会话数据
                st.session_state.messages = session_data["messages"]
                st.session_state.nick_name = session_data["nick_name"]
                st.session_state.nature = session_data["nature"]
                st.session_state.current_session = session_name

                # 同步侧边栏输入框的显示内容
                st.session_state.input_nick_name = session_data["nick_name"]
                st.session_state.input_nature = session_data["nature"]

    except Exception:
        st.error("加载会话失败！")


# 删除指定会话
def delete_session(session_name):
    try:
        if os.path.exists(f"session/{session_name}.json"):
            os.remove(f"session/{session_name}.json")

            if session_name == st.session_state.current_session:
                st.session_state.messages = []
                st.session_state.current_session = generate_session_name()

    except Exception:
        st.error("删除会话失败！")