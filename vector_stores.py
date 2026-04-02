from langchain_community.embeddings import DashScopeEmbeddings
from langchain_chroma import Chroma
import config_data as config
import warnings

warnings.filterwarnings("ignore", category=UserWarning, module="langchain_core.vectorstores.base")


class VectorStoresService:
    def __init__(self, embedding):
        self.embeddings = embedding
        self.vector_store = Chroma(
            persist_directory=config.persist_directory,
            embedding_function=self.embeddings,
            collection_name=config.collection_name,
        )

    def get_retriever(self):
        return self.vector_store.as_retriever(
            search_type="similarity_score_threshold",
            search_kwargs={
                "k": config.retriever_k,
                "score_threshold": config.score_threshold
            }
        )


if __name__ == "__main__":
    service = VectorStoresService(DashScopeEmbeddings(model="text-embedding-v4"))
    res = service.get_retriever().invoke("明天天气怎么样？")

    for i in res:
        print(i.page_content)
        print("-" * 100)
