import streamlit as st
import config_data as config
from rag import RagService

# --- 页面配置 ---
st.set_page_config(page_title="智能问答终端", page_icon="💬", layout="centered")

# --- UI 样式优化 ---
st.markdown("""
    <style>
    .chat-header {
        font-family: 'Inter', sans-serif;
        color: #1e293b;
        font-weight: 700;
        font-size: 2rem;
        margin-bottom: 0.5rem;
    }
    .chat-subtitle {
        color: #64748b;
        font-size: 0.95rem;
        margin-bottom: 2rem;
    }
    .disclaimer-banner {
        background-color: #fffbeb;
        border-left: 4px solid #f59e0b;
        padding: 1rem;
        font-size: 0.85rem;
        color: #78350f;
        margin-bottom: 1.5rem;
        border-radius: 4px;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="chat-header">智能客服 (Agent)</div>', unsafe_allow_html=True)
st.markdown('<div class="chat-subtitle">基于企业最新知识库的高效问答终端</div>', unsafe_allow_html=True)
st.markdown('<div class="disclaimer-banner">⚠ <strong>安全提示：</strong> 此系统输出基于生成式大模型构建。请勿输入涉密数据；由于模型不可靠性，建议人工核实关键性判断。</div>', unsafe_allow_html=True)

# --- 模型选择侧边栏 ---
with st.sidebar:
    st.markdown("### ⚙️ 会话引擎设置")
    selected_model_key = st.selectbox(
        "切换推理模型",
        options=list(config.SUPPORTED_MODELS.keys()),
        index=0,
        help="不同模型的侧重点不同。建议优先使用 Qwen3 作为基础知识库问答。"
    )
    
    # 强制清理：当切换模型时，需要用新的模型句柄重置记忆链
    if "current_model_key" not in st.session_state or st.session_state["current_model_key"] != selected_model_key:
        st.session_state["current_model_key"] = selected_model_key
        st.session_state["rag"] = RagService(model_key=selected_model_key)
        # 清空当前会话界面
        st.session_state["message"] = [
            {"role": "assistant", "content": f"🔄 已为您切换至 **{selected_model_key}** 引擎。\n\n请开始提问吧！"}
        ]

# --- 状态初始化 (Fallback) ---
if "message" not in st.session_state:
    st.session_state["message"] = [
        {"role": "assistant", "content": "👋 您好，我是智能企业客服助手！\n\n您可以用自然语言查询关于公司规章、技术文档等内容。\n\n**例如您可以这样问：**\n- 前面的知识库中提到了哪些重点工作？\n- 这个方案值得投入吗？有什么风险？"}
    ]

if "rag" not in st.session_state:
    st.session_state["rag"] = RagService(model_key=st.session_state.get("current_model_key", "通义千问 (Qwen3-Max)"))

# --- 渲染历史对话 ---
for message in st.session_state["message"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# --- 接收输入 ---
prompt = st.chat_input("请在这里输入您的问题...")

if prompt:
    # 渲染用户提问
    with st.chat_message("user"):
        st.write(prompt)

    st.session_state["message"].append({"role": "user", "content": prompt})

    ai_res_list = []

    # 替换生硬的 spinner 为正式的 status
    with st.chat_message("assistant"):
        with st.status("正在检索相关知识库与历史记录...", expanded=True) as status:
            st.write("🔍 分析问答意图...")
            st.write("📚 匹配最新企业文档...")
            
            res_stream = st.session_state["rag"].chain.stream(
                {"input": prompt},
                config=config.configurable,
            )

            # 抓取流式输出
            def capture(generator, cache_list):
                for chunk in generator:
                    cache_list.append(chunk)
                    yield chunk
            
            status.update(label="解答已生成 ✅", state="complete", expanded=False)

        # 使用空占位符接管输出流过程，放到外层这样模型恢复后不用手动点开
        response_container = st.empty()
        response_container.write(capture(res_stream, ai_res_list))

        # 写入历史记录
        final_answer = "".join(ai_res_list)
        st.session_state["message"].append(
            {"role": "assistant", "content": final_answer}
        )
