import streamlit as st

st.set_page_config(
    page_title="企业知识库智能问答系统",
    page_icon="💼",
    layout="centered",
    initial_sidebar_state="expanded"
)

# --- 自定义 CSS (简约商务风) ---
st.markdown("""
    <style>
    .main-header {
        font-family: 'Inter', sans-serif;
        color: #0f172a;
        font-weight: 800;
        font-size: 2.5rem;
        text-align: center;
        margin-top: 1rem;
        margin-bottom: 2rem;
    }
    .sub-text {
        text-align: center;
        color: #475569;
        font-size: 1.1rem;
        margin-bottom: 3rem;
    }
    .card {
        background-color: #ffffff;
        padding: 2rem;
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        border: 1px solid #e2e8f0;
        margin-bottom: 1.5rem;
    }
    .card-title {
        color: #1e293b;
        font-size: 1.25rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    .card-desc {
        color: #64748b;
        font-size: 0.95rem;
    }
    .disclaimer {
        font-size: 0.8rem;
        color: #94a3b8;
        text-align: center;
        margin-top: 5rem;
    }
    </style>
""", unsafe_allow_html=True)

# --- 页面主体 ---
st.markdown('<div class="main-header">企业知识库智能问答系统</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-text">基于增强检索 (RAG) 技术的行业级私有化知识库引擎</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class="card">
        <div class="card-title">🔵 客户端（员工/客户访问）</div>
        <div class="card-desc">
            前往 <strong>【智能问答】</strong> 面板，体验与企业知识库的自然语言交互。系统将根据后台录入的规章、文档及行业数据，为您提供精准的业务解答。
            <br/><br/>
            <i>👈 请通过左侧边栏进入。</i>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="card">
        <div class="card-title">🔴 系统维护（仅限管理员）</div>
        <div class="card-desc">
            前往 <strong>【系统维护_知识库】</strong> 面板，更新底层向量数据。请注意：上传的知识文件将直接影响生成模型在客户端的认知判断。
            <br/><br/>
            <i>🔒 需要后台数据更新权限。</i>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
st.info("提示: 本系统同时支持会话记忆功能。请直接通过侧边栏选择您当前的业务角色入口。")

# --- 免责声明 ---
st.markdown("""
<div class="disclaimer">
    免责声明：本模块由大语言模型提供推理支持，输出内容仅基于当前最新知识库版本生成。AI 可能会产生不准确的回应，在用于严谨的生产决策前，请注意甄别和人工复核。
</div>
""", unsafe_allow_html=True)
