import os

# 获取当前文件所在目录的绝对路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

md5_path = os.path.join(BASE_DIR, "md5.txt")
file_chat_message_history_path = os.path.join(BASE_DIR, "chat_history")

# chroma
collection_name = "icsap"
persist_directory = os.path.join(BASE_DIR, "chroma_db")

# split
separator = ["\n", "\n\n", "!", "?", ".", "！", "？", "。", "", " "]
chunk_size = 1000
chunk_overlap = 100
split_max_num = 1000

# 向量库检索结果数量
retriever_k = 2
# 检索相识度阈值（0-1）
score_threshold = 0.7

# models
SUPPORTED_MODELS = {
    "通义千问 (Qwen3-Max)": "qwen3-max",
    "谷歌模型 (Gemini-2.5-Pro)": "gemini-2.5-pro",
}
embedding_model = "text-embedding-v4"

configurable = {"configurable": {"session_id": "cy_test"}}
