import streamlit as st
import os
import pandas as pd
from datetime import datetime
from knowledge_base import KnowledgeBaseService

# 设置页面配置 (管理后台风格)
st.set_page_config(
    page_title="知识库管理后台",
    page_icon="⚙️",
    layout="centered",
    initial_sidebar_state="expanded",
)

# 初始化知识库服务
@st.cache_resource
def get_service():
    return KnowledgeBaseService()

service = get_service()

# --- 后台 UI 优化 CSS ---
st.markdown("""
    <style>
    .admin-header {
        font-family: 'Inter', sans-serif;
        color: #b91c1c;
        font-weight: 700;
        font-size: 2rem;
        margin-bottom: 0.5rem;
    }
    .admin-subtitle {
        color: #64748b;
        font-size: 0.95rem;
        margin-bottom: 1.5rem;
    }
    .alert-banner {
        background-color: #fee2e2;
        border-left: 4px solid #ef4444;
        padding: 1rem;
        font-size: 0.85rem;
        color: #991b1b;
        margin-bottom: 2rem;
        border-radius: 4px;
    }
    .upload-container {
        background-color: #f8fafc;
        padding: 2rem;
        border-radius: 8px;
        border: 1px dashed #cbd5e1;
    }
    .footer {
        text-align: center;
        color: #94a3b8;
        font-size: 0.8rem;
        margin-top: 4rem;
    }
    </style>
""", unsafe_allow_html=True)

# 页面标题与警告
st.markdown('<div class="admin-header">🛡️ 知识库数据维护系统</div>', unsafe_allow_html=True)
st.markdown('<div class="admin-subtitle">向量库控制面板 - 仅供系统管理员及数据运营组使用</div>', unsafe_allow_html=True)

st.markdown("""
<div class="alert-banner">
    ⚠️ <strong>高危操作警告：</strong><br/>
    在此面板上传的文件将被立刻进行分块 (Chunking) 与向量化 (Embedding)，并写入底层 Chroma 数据库。<br/>
    数据的变动将直接、实时地影响【客户端 - 智能问答】模块中的生成结果！请确保未含有敏感涉密信息或未经审核的脏数据。
</div>
""", unsafe_allow_html=True)

# 文件上传区域
st.markdown('<div class="upload-container">', unsafe_allow_html=True)

uploaded_files = st.file_uploader(
    "📎 添加资料至业务知识库",
    type=["txt", "md", "py", "java", "csv", "pdf", "docx", "doc"],
    accept_multiple_files=True,
    help="目前支持纯文本源文件、PDF以及Word文档。超长文本将自动进行 Recursive 截断。"
)

if uploaded_files:
    st.markdown("### 📄 校验待处理文件流")
    
    file_info_list = []
    for file in uploaded_files:
        file_size_kb = file.size / 1024
        file_info_list.append({
            "文件名": file.name,
            "格式标识": file.type or os.path.splitext(file.name)[1],
            "体积 (KB)": f"{file_size_kb:.2f}"
        })
    
    st.table(pd.DataFrame(file_info_list))
    
    # 模拟处理按钮带有警示效果
    if st.button("⚡ 确认无误，执行入库转化", type="primary", use_container_width=True):
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] --- 后台知识库批处理调度开始 ---")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 待处理队列: {len(uploaded_files)} 个文件。")
        
        # 使用 status 包裹流程化进度
        with st.status("正在建立向量化连接通道...", expanded=True) as status:
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            success_count = 0
            skip_count = 0
            
            for i, file in enumerate(uploaded_files):
                try:
                    # 动态解析分发
                    ext = os.path.splitext(file.name)[1].lower()
                    file_bytes = file.read()
                    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 读取文件 [ {file.name} ], 扩展名探测: {ext}")
                    
                    if ext == ".pdf":
                        import pypdf
                        import io
                        pdf_reader = pypdf.PdfReader(io.BytesIO(file_bytes))
                        content = ""
                        for page in pdf_reader.pages:
                            extracted = page.extract_text()
                            if extracted:
                                content += extracted + "\n"
                    elif ext in [".docx", ".doc"]:
                        import docx
                        import io
                        doc = docx.Document(io.BytesIO(file_bytes))
                        content = "\n".join([para.text for para in doc.paragraphs])
                    else:
                        content = file_bytes.decode("utf-8")
            
                    status_text.text(f"➜ 分配 Embedding 算力: {file.name}")
                    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 提取纯文本完成，正在发送向 Embedding API 转换...")
                    
                    # 调用知识库服务
                    result = service.upload_by_str(content, file.name)
                    
                    if result == "上传成功":
                        success_count += 1
                        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [+] 导入完毕: {file.name}")
                        st.write(f"✅ `[SUCCESS]` 向量化完成: {file.name}")
                    elif "已存在" in result:
                        skip_count += 1
                        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [-] 检测到 MD5 已被索引 (跳过入库): {file.name}")
                        st.write(f"⏭️ `[SKIPPED]` 命中 MD5 缓存，跳过: {file.name}")
                        
                    progress_bar.progress((i + 1) / len(uploaded_files))
                    
                except Exception as e:
                    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] [ERROR] 解析异常 {file.name}: {str(e)}")
                    st.error(f"❌ 处理文件 {file.name} 时抛出异常: {str(e)}")
            
            status_text.empty()
            progress_bar.empty()
            
            if success_count > 0 or skip_count > 0:
                msg = f"入库批处理执行完毕！成功构建 {success_count} 个知识文件特征向量。"
                if skip_count > 0:
                    msg += f" (已安全忽略 {skip_count} 个重复写入请求)"
                st.success(msg)
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] --- 上传任务结束: 成功新增 {success_count} 个，忽略 {skip_count} 个 ---")
                
            status.update(label="通道已关闭，数据持久化完成", state="complete", expanded=True)

st.markdown('</div>', unsafe_allow_html=True)

# 页脚
st.markdown('<div class="footer">系统诊断级别: INFO · Chroma 持久化目录运作正常</div>', unsafe_allow_html=True)
