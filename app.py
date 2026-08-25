import os
import json
from flask import Flask, render_template, request, jsonify, Response, stream_with_context
from core.agent import get_agent, reset_thread
from core.prompts import SYSTEM_PROMPT

app = Flask(__name__)

# 初始化 Agent
agent = get_agent()

# 固定一个 thread_id 模拟单用户记忆
# 在实际多用户场景下，你可以根据 session 或用户 ID 动态生成
THREAD_CONFIG = {"configurable": {"thread_id": "lonse_web_user_1"}}

@app.route('/')
def index():
    """返回前端页面"""
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    """处理聊天请求"""
    user_message = request.json.get('message')
    if not user_message:
        return jsonify({"error": "No message provided"}), 400

    # 准备输入消息
    input_data = {"messages": [("user", user_message)]}

    def generate():
        """以 SSE 方式逐段产出模型回复文本"""
        try:
            for chunk in agent.stream(input_data, config=THREAD_CONFIG, stream_mode="messages"):
                message_chunk, metadata = chunk
                # 只输出模型(agent 节点)生成的文本 token，跳过工具调用与工具结果
                if metadata.get("langgraph_node") == "agent":
                    content = message_chunk.content
                    if isinstance(content, str) and content:
                        yield f"data: {json.dumps({'content': content}, ensure_ascii=False)}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as e:
            print(f"Error: {e}")
            # 报错后清空该线程的 checkpoint，避免残留的残缺状态导致后续对话持续报错
            reset_thread(THREAD_CONFIG["configurable"]["thread_id"])
            err = json.dumps({"error": "抱歉，我现在大脑有点乱，请稍后再试。"}, ensure_ascii=False)
            yield f"data: {err}\n\n"

    return Response(stream_with_context(generate()), mimetype="text/event-stream")

if __name__ == "__main__":
    # 启动 Flask
    print("LonseAgent Web Server 正在启动...")
    print("请访问 http://127.0.0.1:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
