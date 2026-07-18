"""CLI: ingest every .md/.txt file under data/kb into the vector store.

Usage:
    python -m scripts.ingest
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from src.config.settings import settings  # noqa: E402
from src.container import get_ingest_documents_use_case  # noqa: E402


def main() -> None:
    kb_dir = pathlib.Path(settings.knowledge_base_dir)
    if not kb_dir.exists():
        print(f"Knowledge base directory not found: {kb_dir}")
        return

    doc_paths = sorted(list(kb_dir.glob("*.md")) + list(kb_dir.glob("*.txt")))
    if not doc_paths:
        print(f"No .md or .txt files found in {kb_dir}")
        return

    use_case = get_ingest_documents_use_case()
    total_chunks = 0

    for path in doc_paths:
        text = path.read_text(encoding="utf-8")
        n_chunks = use_case.execute(text, source_doc=path.name)
        total_chunks += n_chunks
        print(f"  {path.name}: {n_chunks} chunks")

    print(f"\nIngested {len(doc_paths)} documents, {total_chunks} chunks total.")
    print(f"Vector store: {settings.vector_db_path}")


if __name__ == "__main__":
    main()
