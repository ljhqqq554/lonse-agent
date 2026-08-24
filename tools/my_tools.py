import datetime
from langchain_core.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun

@tool
def get_current_time():
    """获取当前系统时间。当你需要知道现在几点时调用此工具。"""
    now = datetime.datetime.now()
    return now.strftime("%Y-%m-%d %H:%M:%S")

@tool
def web_search(query: str):
    """进行联网搜索。当你需要查询实时信息、新闻、百科或你不确定的事实时调用此工具。"""
    search = DuckDuckGoSearchRun()
    return search.run(query)
