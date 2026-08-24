import os
from flask import Flask, render_template, request, jsonify
from core.agent import get_agent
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

    try:
        # 准备输入消息
        # 第一次交互时会自动注入记忆库中的内容，我们这里简单处理
        input_data = {"messages": [("user", user_message)]}
        
        # 运行 Agent 并获取最终结果
        # 为了简单起见，这里使用同步等待最终结果，而不是流式
        final_reply = ""
        for chunk in agent.stream(input_data, config=THREAD_CONFIG, stream_mode="values"):
            last_message = chunk["messages"][-1]
            if last_message.type == "ai" and last_message.content:
                final_reply = last_message.content

        return jsonify({"reply": final_reply})
    
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"reply": "抱歉，我现在大脑有点乱，请稍后再试。"}), 500

if __name__ == "__main__":
    # 启动 Flask
    print("LonseAgent Web Server 正在启动...")
    print("请访问 http://127.0.0.1:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
#