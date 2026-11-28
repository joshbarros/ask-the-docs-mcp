from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from app.chat import grounded_answer
from app.retriever import retriever

mcp = FastMCP("ask-the-docs")


@mcp.tool()
def search_docs(query: str, k: int = 4) -> str:
    """Retrieve the most relevant chunks for a query (lexical BM25)."""
    hits = retriever.search(query, k=k)
    if not hits:
        return "No relevant documents found."
    return "\n\n".join(f"[{h['id']}] ({h['source']})\n{h['text']}" for h in hits)


@mcp.tool()
def ask(question: str) -> str:
    """Answer a question with grounded, cited text from the indexed documents."""
    return grounded_answer(question)


@mcp.tool()
def list_sources() -> str:
    """List the indexed document sources and chunk count."""
    sources = sorted({c.source for c in retriever.chunks})
    return f"{len(retriever.chunks)} chunks from: " + ", ".join(sources)


if __name__ == "__main__":
    mcp.run()
