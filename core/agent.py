import os
import sqlite3
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver
from core.prompts import SYSTEM_PROMPT
from tools.my_tools import get_current_time, web_search

# 加载环境变量
load_dotenv()

# 初始化内存检查点（记忆存储）
# 注意：在较新版本的 langgraph 中，SqliteSaver 已被移动或弃用
# 我们先改用 MemorySaver（内存存储），以确保程序能跑通
# 如果需要持久化到硬盘，通常需要安装额外的 langgraph-checkpoint-sqlite 包
memory = MemorySaver()

def get_agent():
    """初始化并返回 Agent"""
    # 初始化模型
    llm = ChatOpenAI(
        model=os.getenv("MODEL_NAME", "deepseek-chat"),
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1"),
    )

    # 定义工具列表
    tools = [get_current_time, web_search]

    # 创建 React Agent
    # 移除了 messages_modifier 以确保最大兼容性，我们在 app.py/web 逻辑中注入
    agent = create_react_agent(
        llm,
        tools=tools,
        checkpointer=memory  # 注入记忆组件
    )

    return agent


def reset_thread(thread_id: str):
    """删除指定线程的检查点，用于在报错后自愈。

    当一次运行中途报错时，checkpoint 可能残留「只有 tool_call 没有 ToolMessage」
    的残缺状态，导致该线程后续所有对话持续报错。报错后调用此函数清空线程即可恢复。
    """
    try:
        memory.delete_thread(thread_id)
    except Exception:
        pass
