from langchain_core.runnables import RunnableLambda
from langchain_core.prompts import MessagesPlaceholder
from langchain_core.runnables import RunnablePassthrough
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_core.documents import Document
from vector_stores import VectorStoresService
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_community.chat_models import ChatTongyi
from langchain_google_genai import ChatGoogleGenerativeAI
from file_history_store import get_file_chat_message_history
import config_data as config
import os


def print_prompt(prompt):
    print("=" * 10, prompt.to_string(), "=" * 10)
    return prompt


def format_docs(docs: list[Document]):
    if not docs:
        return "无相关参考资料"
    prompt_str = "["
    for doc in docs:
        prompt_str += doc.page_content + ","
    prompt_str += "]"
    return prompt_str


def format_retriever(value: dict):
    return value["input"]


def format_prompt_template(value):
    new_value = {}
    new_value["input"] = value["input"]["input"]
    new_value["context"] = value["context"]
    new_value["history"] = value["input"]["history"]
    return new_value


class RagService:
    def __init__(self, model_key: str = "通义千问 (Qwen3-Max)"):
        self.vector_stores_service = VectorStoresService(
            embedding=DashScopeEmbeddings(model=config.embedding_model),
        )
        
        # 动态路由实例化不同的 LLM
        model_name = config.SUPPORTED_MODELS.get(model_key, "qwen3-max")
        print(f"[{model_key}] 路由激活，底层模型为: {model_name}")
        
        if "qwen" in model_name.lower():
            self.model = ChatTongyi(
                model=model_name,
                model_kwargs={"enable_search": True}
            )
        elif "gemini" in model_name.lower():
            self.model = ChatGoogleGenerativeAI(
                model=model_name,
                api_key=os.environ.get("GOOGLE_API_KEY", "dummy_key"),
                temperature=0.7,
                convert_system_message_to_human=True # Older Gemini models may need this
            )
        else:
            raise ValueError(f"未知的模型类型: {model_name}")
            
        self.str_output_parser = StrOutputParser()
        self.chat_prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    """你是专业且智能的企业知识库助手。
如果是企业私有相关业务，请严格按照以下提供的【参考资料】中提取关键信息予以专业回答，不要捏造。
如果【参考资料】为“无相关参考资料”或无法充分解答用户的公共问题（如查天气、问日常等），请忽略参考资料，利用你的联网搜索能力或自带知识尽力去解答。

【参考资料】开始：
{context}
【参考资料】结束
"""
                ),
                ("system", "并且我提供用户的历史对话记录如下："),
                MessagesPlaceholder("history"),
                ("human", "{input}"),
            ]
        )
        self.chain = self._get_chain()

    def _get_chain(self):
        retriever = self.vector_stores_service.get_retriever()
        chain = (
            {
                "input": RunnablePassthrough(),
                "context": (RunnableLambda(format_retriever) | retriever | format_docs),
            }
            | RunnableLambda(format_prompt_template)
            | self.chat_prompt
            | print_prompt
            | self.model
            | self.str_output_parser
        )

        runnable_with_history = RunnableWithMessageHistory(
            chain,
            get_file_chat_message_history,
            input_messages_key="input",
            history_messages_key="history",
        )

        return runnable_with_history


if __name__ == "__main__":
    rag_service = RagService()
    res = rag_service.chain.invoke(
        {"input": "我想开一个关于小学生课文文章知识分享账号，请帮我分析是否值得投入？"},
        config={"configurable": {"session_id": "cy_test"}},
    )
    print(res)
