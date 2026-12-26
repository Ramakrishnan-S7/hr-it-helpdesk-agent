from pathlib import Path

from langchain_text_splitters import MarkdownHeaderTextSplitter

from rag import get_store

splitter = MarkdownHeaderTextSplitter(
    [("#", "title"), ("##", "section")], strip_headers=False
)

chunks = []
for path in sorted(Path("policies").glob("*.md")):
    for chunk in splitter.split_text(path.read_text()):
        chunk.metadata["source"] = path.name
        chunks.append(chunk)

store = get_store()
store.reset_collection()
store.add_documents(chunks)
print(f"Stored {len(chunks)} policy sections")