import hashlib
import os
import config_data as config

from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from datetime import datetime


def check_md5(md5_str: str):
    """检查md5值是否已存在"""
    if not os.path.exists(config.md5_path):
        # 创建md5文件
        open(config.md5_path, "w", encoding="utf-8").close()
        return False
    else:
        for line in open(config.md5_path, "r", encoding="utf-8").readlines():
            if line.strip() == md5_str:
                return True
        return False


def save_md5(md5_str: str):
    """保存md5值"""
    with open(config.md5_path, "a", encoding="utf-8") as f:
        f.write(md5_str + "\n")


def get_string_md5(input_str: str, encoding: str = "utf-8"):
    """获取字符串的md5值"""
    str_bytes = input_str.encode(encoding)
    md5_obj = hashlib.md5()
    md5_obj.update(str_bytes)
    return md5_obj.hexdigest()


class KnowledgeBaseService:
    def __init__(self):
        os.makedirs(config.persist_directory, exist_ok=True)
        self.chroma = Chroma(
            persist_directory=config.persist_directory,
            embedding_function=DashScopeEmbeddings(model="text-embedding-v4"),
            collection_name=config.collection_name,
        )
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=config.chunk_size,
            chunk_overlap=config.chunk_overlap,
            separators=config.separator,
            length_function=len,
        )

    def upload_by_str(self, data, filename):
        md5_str = get_string_md5(data)
        if check_md5(md5_str):
            return "文件已存在，无需重复上传"

        if len(data) > config.split_max_num:
            knowledge_chunks = self.splitter.split_text(data)
        else:
            knowledge_chunks = [data]

        metadata = {
            "filename": filename,
            "source": "小程",
            "create_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

        self.chroma.add_texts(
            knowledge_chunks, metadatas=[metadata for _ in knowledge_chunks]
        )
        save_md5(md5_str)
        return "上传成功"


if __name__ == "__main__":
    service = KnowledgeBaseService()
    print(service.upload_by_str("test2", "testfile2"))
