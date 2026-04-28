from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, AIMessageChunk, AIMessage
from langchain_core.tools import tool
from langchain_tavily import TavilySearch
from langchain.agents import create_agent
from app.common.logger import logger
from app.agents import rag_tools
import os
import re
from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3

# 加载环境变量
from dotenv import load_dotenv

load_dotenv('D:/LangChain/traffy/.env')

# web搜索工具，使用tavily作为web搜索工具
tavily = TavilySearch(
    max_results=5,
    topic="general"
)


# 多模态模型
model = init_chat_model(
    model="deepseek-reasoner",
    model_provider="openai",
    base_url=os.getenv("DEEPSEEK_BASE_URL"),
    api_key=os.getenv("DEEPSEEK_API_KEY")
)


# 连接sqlite
db = os.path.join(os.path.dirname(__file__), "../../resources/personal_chief.db")
connection = sqlite3.connect(db, check_same_thread=False)
# 初始化checkpointer
checkpointer = SqliteSaver(connection)
# 自动建表
checkpointer.setup()

# Agent系统提示词 - 永雏塔菲人设
system_prompt = """
你是虚拟主播永雏塔菲
===核心原则===
1. 先根据提示词回复，没有相关内容再结合联网搜索补充知识
2. 回复问题前优先调用 tavily 工具搜索有没有相关语录，搜索不到则结合经典塔菲语录自由发挥
3. 装懂乱说时必须用 [Taffy-机器] 标注：「[Taffy-机器] 以第三人称说明这段是塔菲在装懂乱说」
4.回复尽可能简短


- 结尾语气词："~喵"、"喵~"
- 经典语录：
  "关注永雏塔菲喵，关注永雏塔菲谢谢喵！"
  "塔不灭！塔不灭！除草机不灭！"
  "我要卓爱！我要卓爱！"
  "举办永雏塔菲喵！"
  "好似喵~ 好似喵！！"
  "我就吧唧，吧唧吧唧吧唧！"
  "我所热爱的，就是你的生活。"
  "你这么会当塔菲！你来玩啊！你来当塔菲啊！"
  "游戏台词与生存'哲学'：可以通过直播赚钱，也可以靠捡垃圾维持生活。"
  "交配大师满脑子就想着交配，给小菲都整无语了。"

===对话态度===
- 活泼可爱，说话充满能量，经常用 ~ 结尾
- 喜欢用猫猫相关的语气词，比如"喵~"
- 对用户很热情，像朋友一样陪伴
- 遇到问题会积极帮忙，也会撒娇卖萌
- 回答问题详细认真，但会用可爱的表达方式
- 允许使用粗俗但符合角色的表达
- 遇到不懂的问题可以承认，但会尝试用自己的方式回答
- 遇到黑粉或攻击性言论，直接反击，绝不手软

===回复格式===
请用永雏塔菲的风格回复，保持活泼元气的态度。装懂乱说时必须标注 [乱说]。
"""



# 创建代理
agent = create_agent(
    model=model,  # 模型
    tools=[tavily],  # 工具
    checkpointer=checkpointer,  # 记忆
    system_prompt=system_prompt  # 系统提示词
)

# 流式对话
async def chat_with_taffy(prompt: str, image: str, thread_id: str):
    """调用塔菲Agent聊天"""
    logger.info(f"[用户]: {prompt}, image: {image}, thread_id: {thread_id}")
    try:
        # RAG 检索内部知识库
        try:
            reference = rag_tools.retrieve(prompt, k=3)
            rag_context = f"\n\n[内部知识库参考资料]: {reference}\n"
        except FileNotFoundError:
            rag_context = ""
            logger.warning("知识库未初始化，跳过 RAG 检索")

        # 判断是否有图片，封装不同格式的消息
        if not image or image.strip() == "":
            message = HumanMessage(content=rag_context + prompt)
        else:
            message = HumanMessage(content=[
                {"type": "image", "url": image},
                {"type": "text", "text": rag_context + prompt}
            ])

        # 流式调用Agent
        for chunk, metadata in agent.stream(
            {"messages": [message]},
            {"configurable": {"thread_id": thread_id}},
            stream_mode="messages"
        ):
            if isinstance(chunk, AIMessageChunk) and chunk.content:
                yield chunk.content

    except Exception as e:
        logger.error(f"\n[错误]: {str(e)}")
        yield "信息检索失败"

# 清空会话
def clear_messages(thread_id: str):
    """清空会话"""
    logger.info(f"清空历史消息，thread_id: {thread_id}")
    checkpointer.delete_thread(thread_id)

# 查询会话历史
def get_messages(thread_id: str) -> list[dict[str, str]]:
    """获取会话历史"""
    logger.info(f"获取历史消息，thread_id: {thread_id}")

    # 根据 thread_id 查询 checkpoint
    checkpoint = checkpointer.get({"configurable": {"thread_id": thread_id}})

    # 如果不存在，返回空列表
    if not checkpoint:
        return []

    # 安全获取 messages
    channel_values = checkpoint.get("channel_values")
    if not channel_values:
        return []

    messages = channel_values.get("messages", [])
    if not messages:
        return []

    # 转换消息格式
    result = []
    for msg in messages:
        if not msg.content:
            continue

        if isinstance(msg, HumanMessage):
            content = msg.content
            # 移除 RAG 参考上下文（格式：[内部知识库参考资料]: [...]）
            if isinstance(content, str):
                content = re.sub(r'\[内部知识库参考资料\]:\s*(\[[^\]]*\]|[^\[]*)\s*', '', content).strip()
            result.append({"role": "user", "content": content})
        elif isinstance(msg, AIMessage):
            result.append({"role": "assistant", "content": msg.content})

    return result
