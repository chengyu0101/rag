# 💼 企业知识库智能问答系统

> 基于检索增强生成（RAG）技术打造的行业级私有化知识库引擎，支持多模型切换、会话记忆、在线文件入库与相似度阈值过滤，为企业员工与客户提供精准、安全的自然语言问答服务。

---

## 📖 项目简介

本系统以 **LangChain + ChromaDB** 为核心，将企业私有文档转化为语义向量并存入本地向量数据库，再结合大语言模型（支持 **通义千问 Qwen3-Max** 与 **Google Gemini-2.5-Pro** 双引擎）实现知识精准检索与自然语言回答。

系统采用**双角色设计**：
- **客户端（智能问答）**：员工 / 客户日常使用，自然语言查询企业知识
- **管理端（系统维护\_知识库）**：管理员在线上传文件、实时更新向量库

---

## 🏗️ 系统架构

```
┌───────────────────────────────────────────────────────────┐
│                  前端展示层 (Streamlit)                      │
│   首页导航 · 智能问答终端 · 知识库管理后台                       │
├───────────────────────────────────────────────────────────┤
│                  RAG 核心服务层 (rag.py)                     │
│   多模型路由 · LCEL Chain · 会话记忆注入 · 流式输出              │
├────────────────────────┬──────────────────────────────────┤
│    向量检索层             │       会话记忆层                    │
│  VectorStoresService   │  FileChatMessageHistory           │
│  相似度阈值过滤 (0.7)    │  JSON 文件持久化 · session_id 隔离  │
├────────────────────────┴──────────────────────────────────┤
│                  知识库入库层 (knowledge_base.py)             │
│   文件解析 (PDF/Word/TXT) · 文本分块 · MD5 去重 · Embedding   │
├───────────────────────────────────────────────────────────┤
│                  基础设施层                                   │
│          ChromaDB 本地持久化 · DashScope Embeddings          │
└───────────────────────────────────────────────────────────┘
```

---

## 📁 目录结构

```
rag/
├── app.py                        # Streamlit 首页（导航门户）
├── rag.py                        # RAG 核心服务（多模型路由 + Chain 构建）
├── knowledge_base.py             # 知识库入库服务（分块 / MD5 去重 / 向量化）
├── vector_stores.py              # 向量检索服务（相似度阈值过滤）
├── file_history_store.py         # 会话历史本地持久化（自定义 JSON 实现）
├── config_data.py                # 全局配置（模型名 / 分块参数 / 检索参数）
├── pages/
│   ├── 1_智能问答.py              # 客户端：对话式问答终端
│   └── 2_系统维护_知识库.py        # 管理端：文件上传 + 在线向量化入库
├── chroma_db/                    # ChromaDB 向量数据库持久化目录
├── chat_history/                 # 各 session_id 对应的历史记录 JSON 文件
└── md5.txt                       # 已入库文档的 MD5 指纹记录（去重用）
```

---

## ✨ 核心功能模块

### 1. RAG 检索问答（`rag.py`）

- **多模型动态路由**：根据用户在侧边栏选择的模型 Key，自动实例化对应的 LLM（`ChatTongyi` / `ChatGoogleGenerativeAI`）
- **LCEL Chain 构建**（LangChain Expression Language）：
  ```
  用户输入
    → 向量相似度检索（Top-2，阈值 ≥ 0.7）
    → 拼接参考资料 + 会话历史
    → ChatPromptTemplate 填充
    → LLM 推理（流式输出）
    → StrOutputParser 解析
  ```
- **会话记忆**：`RunnableWithMessageHistory` 自动将每轮对话注入历史上下文，支持跨问题的连贯对话

**System Prompt 设计**：

> 私有业务问题 → 严格基于检索到的参考资料回答，不捏造  
> 通用问题（天气 / 日常等）→ 忽略参考资料，使用联网能力或自带知识作答

---

### 2. 知识库管理（`knowledge_base.py`）

- **多格式文件解析**：
  - `.pdf` → `pypdf.PdfReader` 逐页提取文本
  - `.docx / .doc` → `python-docx` 段落提取
  - `.txt / .md / .py / .java / .csv` → UTF-8 直接解码
- **智能分块**：`RecursiveCharacterTextSplitter`，chunk_size=1000，overlap=100，优先按段落 / 句号切分
- **MD5 去重**：对文件内容计算 MD5 哈希，若已存在则跳过入库，避免知识库数据重复
- **元数据标注**：每个向量块附带 `filename`、`create_time` 等元数据，便于溯源

---

### 3. 向量检索（`vector_stores.py`）

- **检索策略**：`similarity_score_threshold` 相似度阈值过滤
  - Top-K：返回最多 **2** 条结果
  - 相似度阈值：**0.7**（低于此分数的文档不被召回，避免噪声）
- **Embedding 模型**：阿里云 DashScope `text-embedding-v4`
- 当检索结果为空时，System Prompt 兜底提示"无相关参考资料"，触发模型使用自身知识作答

---

### 4. 会话历史持久化（`file_history_store.py`）

自定义实现 `BaseChatMessageHistory`，将每个 `session_id` 的对话记录序列化为本地 JSON 文件：

```
chat_history/
└── cy_test          ← session_id 对应的历史记录文件（JSON 格式）
```

特点：
- 本地文件存储，无需外部数据库
- 支持多用户多会话隔离（不同 `session_id` 各自独立）
- 跨重启持久化，历史记录不丢失

---

### 5. 管理后台（`pages/2_系统维护_知识库.py`）

- **批量文件上传**：支持同时上传多个文件（TXT / MD / PDF / Word / CSV / 代码文件）
- **实时进度展示**：`st.status` + 进度条逐文件推进，每个文件的处理状态实时反馈
- **处理结果分类**：
  - ✅ SUCCESS — 成功向量化入库
  - ⏭️ SKIPPED — MD5 命中缓存，安全跳过
  - ❌ ERROR — 解析异常，显示具体错误信息
- **高危警告设计**：红色警告 Banner 提示管理员上传操作会实时影响客户端回答质量

---

## 🚀 快速开始

### 环境准备

```bash
# 进入项目目录
cd rag

# 安装依赖
pip install streamlit langchain langchain-community langchain-chroma \
            langchain-google-genai dashscope pypdf python-docx pandas
```

### 配置 API 密钥

```bash
# 通义千问（必须）
export DASHSCOPE_API_KEY="your_dashscope_api_key"

# Google Gemini（可选，使用 Gemini 模型时需要）
export GOOGLE_API_KEY="your_google_api_key"
```

### 启动服务

```bash
streamlit run app.py
```

浏览器打开 `http://localhost:8501`，通过左侧边栏选择入口：
- **智能问答** — 开始对话
- **系统维护\_知识库** — 上传知识文件

---

## 🔧 配置说明

编辑 `config_data.py` 修改核心参数：

```python
# 支持的模型（可在此处扩展）
SUPPORTED_MODELS = {
    "通义千问 (Qwen3-Max)": "qwen3-max",
    "谷歌模型 (Gemini-2.5-Pro)": "gemini-2.5-pro",
}

# 文本分块参数
chunk_size = 1000        # 每块最大字符数
chunk_overlap = 100      # 相邻块重叠字符数
split_max_num = 1000     # 小于此长度的文本不分块

# 检索参数
retriever_k = 2          # 最多返回 K 条相关文档
score_threshold = 0.7    # 相似度过滤阈值（0~1）
```

---

## 💬 使用示例

在**智能问答**页面，可以直接用自然语言提问：

**查询企业私有知识（基于上传文档）：**
> 公司的年假制度是怎么规定的？

**通用问题（模型自身知识）：**
> 帮我解释一下什么是 RAG 技术？

**追问（利用会话记忆）：**
> 刚才你说的第二点能详细展开说说吗？

---

## 🛠️ 技术栈

| 类别 | 技术选型 |
|------|---------|
| **大语言模型** | 通义千问 qwen3-max · Google Gemini-2.5-Pro |
| **Embedding 模型** | DashScope text-embedding-v4 |
| **RAG 框架** | LangChain（LCEL + RunnableWithMessageHistory） |
| **向量数据库** | ChromaDB（本地持久化） |
| **文件解析** | pypdf · python-docx · 原生 UTF-8 |
| **文本分块** | LangChain RecursiveCharacterTextSplitter |
| **前端框架** | Streamlit（多页面应用） |
| **会话持久化** | 自定义 JSON 文件（BaseChatMessageHistory 子类） |
| **编程语言** | Python 3.10+ |

---

## 📐 核心设计亮点

| 设计 | 说明 |
|------|------|
| **多模型路由** | 通过模型 Key 动态实例化 LLM，新增模型只需在 `SUPPORTED_MODELS` 和路由分支中各加一行 |
| **相似度阈值过滤** | 检索时过滤低相关性文档（< 0.7），有效降低知识库噪声对回答质量的干扰 |
| **MD5 内容去重** | 基于文件内容（非文件名）的哈希去重，重命名后的同名文件不会重复入库 |
| **私有 + 公共知识兼容** | System Prompt 区分私有问题与通用问题，既能严格引用文档，又不失 LLM 通识能力 |
| **自定义会话持久化** | 无需 Redis / 数据库，文件级 JSON 持久化即可支持跨重启的历史记忆 |
| **双角色入口设计** | 客户端与管理端完全分离，降低误操作风险 |

---

## 📄 License

本项目仅用于学习与研究目的。
