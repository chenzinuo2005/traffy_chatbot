import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
from dotenv import load_dotenv

load_dotenv('D:/LangChain/traffy/.env')
# 路径配置
DATA_DIR = os.path.join(os.path.dirname(__file__), "../../data")
CHROMA_DIR = os.path.join(os.path.dirname(__file__), "../../resources/chroma_db")

# 嵌入模型
embeddings = DashScopeEmbeddings(
    model="text-embedding-v4"
)

# 文本分割器
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50,
    separators=["\n\n", "\n", "。", "！", "？", ".", "!", "?", " ", ""],
    length_function=len,
)


def load_txt_files(directory: str) -> list:
    """加载目录下所有 txt 文件"""
    documents = []
    for filename in os.listdir(directory):
        if filename.endswith(".txt"):
            file_path = os.path.join(directory, filename)
            loader = TextLoader(file_path, encoding="utf-8")
            docs = loader.load()
            documents.extend(docs)
    return documents


def init_vector_store():
    """初始化向量数据库（离线流程）"""
    if not os.path.exists(DATA_DIR):
        raise FileNotFoundError(f"知识库目录不存在: {DATA_DIR}")

    documents = load_txt_files(DATA_DIR)
    if not documents:
        raise ValueError(f"目录中没有找到 txt 文件: {DATA_DIR}")

    split_docs = text_splitter.split_documents(documents)

    vector_store = Chroma.from_documents(
        documents=split_docs,
        embedding=embeddings,
        persist_directory=CHROMA_DIR
    )
    return vector_store, len(split_docs)


def get_vector_store():
    """获取已存在的向量数据库（在线流程）"""
    if not os.path.exists(CHROMA_DIR):
        raise FileNotFoundError(
            f"向量数据库不存在，请先运行初始化：\n"
            f"python -c \"from app.agents.rag_tools import init_vector_store; init_vector_store()\""
        )

    return Chroma(
        persist_directory=CHROMA_DIR,
        embedding_function=embeddings
    )


def retrieve(query: str, k: int = 3) -> str:
    """检索最相关的文档片段

    Args:
        query: 用户提问
        k: 返回最相似的 k 个片段

    Returns:
        拼接的参考文本，格式：[片段1内容片段2内容...]
    """
    vector_store = get_vector_store()
    results = vector_store.similarity_search(query, k=k)

    reference_text = "["
    for doc in results:
        reference_text += doc.page_content
    reference_text += "]"

    return reference_text


if __name__ == "__main__":
    print("初始化向量数据库...")
    vector_store, doc_count = init_vector_store()
    print(f"完成！共处理 {doc_count} 个文档片段")
    print(f"向量数据库路径: {CHROMA_DIR}")
