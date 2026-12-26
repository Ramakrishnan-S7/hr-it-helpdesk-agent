import sys

from dotenv import load_dotenv
from langchain.tools import tool
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings

load_dotenv()


def get_store():
    return Chroma(
        collection_name="policies",
        embedding_function=OpenAIEmbeddings(
            model="text-embedding-3-small", check_embedding_ctx_length=False
        ),
        persist_directory="chroma_db",
    )


@tool
def search_policies(query: str) -> str:
    """Search the HR and IT policy documents. Returns passages with their sources."""
    docs = get_store().similarity_search(query, k=3)
    return "\n\n".join(
        f"[{doc.metadata['source']} > {doc.metadata['section']}]\n{doc.page_content}"
        for doc in docs
    )


if __name__ == "__main__":
    print(search_policies.invoke(sys.argv[1]))