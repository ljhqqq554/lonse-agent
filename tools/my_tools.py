import datetime
from langchain_core.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun

# 复用同一个搜索实例，避免每次调用都重建
_search = DuckDuckGoSearchRun()

@tool
def get_current_time():
    """获取当前系统时间。当你需要知道现在几点时调用此工具。"""
    now = datetime.datetime.now()
    return now.strftime("%Y-%m-%d %H:%M:%S")

@tool
def web_search(query: str):
    """进行联网搜索。当你需要查询实时信息、新闻、百科或你不确定的事实时调用此工具。"""
    try:
        return _search.run(query)
    except Exception as e:
        # 工具内部吞掉异常，避免异常向上抛导致 checkpoint 卡死
        return f"联网搜索失败（{type(e).__name__}）。请告知用户暂时无法联网，建议稍后重试。"
