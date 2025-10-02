"""
Vector RAG System using ChromaDB
Replaces simple pickle-based retrieval with semantic search
"""

import os
import pickle
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import numpy as np
from dataclasses import dataclass


@dataclass
class SearchResult:
    """Single search result with content and metadata"""
    content: str
    source: str
    score: float
    metadata: Dict[str, Any]


class VectorRAG:
    """Vector-based RAG system for celebrity knowledge"""

    def __init__(
        self,
        collection_name: str,
        embedding_model: str = "all-MiniLM-L6-v2",
        persist_directory: str = "data/chroma_db"
    ):
        """
        Initialize vector RAG system

        Args:
            collection_name: Name of the ChromaDB collection (e.g., "lenny_rachitsky")
            embedding_model: SentenceTransformer model name
            persist_directory: Directory to persist ChromaDB data
        """
        self.collection_name = collection_name
        self.persist_directory = persist_directory

        # Initialize embedding model (local_files_only to avoid HF auth issues)
        try:
            self.embedder = SentenceTransformer(embedding_model, local_files_only=True)
        except Exception:
            # If local files missing, download without auth (will work for public models)
            self.embedder = SentenceTransformer(embedding_model, use_auth_token=False)

        # Initialize ChromaDB client
        os.makedirs(persist_directory, exist_ok=True)
        self.client = chromadb.PersistentClient(path=persist_directory)

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": f"Knowledge base for {collection_name}"}
        )

        print(f"✅ VectorRAG initialized for '{collection_name}' ({self.collection.count()} chunks)")

    def add_chunks(self, chunks: List[Dict[str, Any]]) -> None:
        """
        Add knowledge chunks to vector store

        Args:
            chunks: List of dicts with 'content', 'source', 'metadata' keys
        """
        if not chunks:
            return

        # Prepare data for ChromaDB
        documents = []
        metadatas = []
        ids = []

        for i, chunk in enumerate(chunks):
            content = chunk.get('content', '')
            if not content:
                continue

            documents.append(content)
            metadatas.append({
                'source': chunk.get('source', 'unknown'),
                **chunk.get('metadata', {})
            })
            ids.append(f"{self.collection_name}_{i}")

        if not documents:
            print("⚠️  No valid chunks to add")
            return

        # Generate embeddings
        print(f"🔄 Generating embeddings for {len(documents)} chunks...")
        embeddings = self.embedder.encode(documents, show_progress_bar=True)

        # Add to ChromaDB
        self.collection.add(
            documents=documents,
            embeddings=embeddings.tolist(),
            metadatas=metadatas,
            ids=ids
        )

        print(f"✅ Added {len(documents)} chunks to {self.collection_name}")

    def search(
        self,
        query: str,
        top_k: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[SearchResult]:
        """
        Semantic search for relevant knowledge

        Args:
            query: Search query
            top_k: Number of results to return
            filter_metadata: Optional metadata filters

        Returns:
            List of SearchResult objects
        """
        # Generate query embedding
        query_embedding = self.embedder.encode(query).tolist()

        # Search in ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=filter_metadata
        )

        # Parse results
        search_results = []
        if results['documents'] and results['documents'][0]:
            for i in range(len(results['documents'][0])):
                search_results.append(SearchResult(
                    content=results['documents'][0][i],
                    source=results['metadatas'][0][i].get('source', 'unknown'),
                    score=1.0 - results['distances'][0][i],  # Convert distance to similarity
                    metadata=results['metadatas'][0][i]
                ))

        return search_results

    def get_stats(self) -> Dict[str, Any]:
        """Get collection statistics"""
        model_name = getattr(self.embedder, 'model_name_or_path', 'unknown')
        return {
            'collection_name': self.collection_name,
            'total_chunks': self.collection.count(),
            'embedding_model': model_name
        }

    def clear(self) -> None:
        """Clear all data from collection"""
        self.client.delete_collection(self.collection_name)
        self.collection = self.client.create_collection(
            name=self.collection_name,
            metadata={"description": f"Knowledge base for {self.collection_name}"}
        )
        print(f"🗑️  Cleared collection: {self.collection_name}")


def migrate_pickle_to_vector(
    pickle_path: str,
    collection_name: str,
    clear_existing: bool = False
) -> VectorRAG:
    """
    Migrate existing pickle-based knowledge to vector store

    Args:
        pickle_path: Path to existing pickle file
        collection_name: Name for ChromaDB collection
        clear_existing: Whether to clear existing data first

    Returns:
        VectorRAG instance with migrated data
    """
    # Initialize vector store
    vector_rag = VectorRAG(collection_name)

    if clear_existing:
        vector_rag.clear()

    # Load pickle data
    if not os.path.exists(pickle_path):
        print(f"⚠️  Pickle file not found: {pickle_path}")
        return vector_rag

    try:
        with open(pickle_path, 'rb') as f:
            data = pickle.load(f)

        # Extract chunks
        chunks = []
        if isinstance(data, dict) and 'chunks' in data:
            chunks = data['chunks']
        elif isinstance(data, list):
            chunks = data

        print(f"📚 Loaded {len(chunks)} chunks from {pickle_path}")

        # Add to vector store
        vector_rag.add_chunks(chunks)

    except Exception as e:
        print(f"❌ Error migrating pickle: {e}")

    return vector_rag


if __name__ == "__main__":
    """Test migration and search"""
    import sys

    # Test migration for Lenny
    print("\n🔬 Testing Vector RAG Migration\n")

    lenny_rag = migrate_pickle_to_vector(
        pickle_path="data/rag_db/lenny_rachitsky.pkl",
        collection_name="lenny_rachitsky",
        clear_existing=True
    )

    # Test search
    print("\n🔍 Testing semantic search...")
    results = lenny_rag.search("How do I measure product-market fit?", top_k=3)

    for i, result in enumerate(results, 1):
        print(f"\n--- Result {i} (score: {result.score:.3f}) ---")
        print(f"Source: {result.source}")
        print(f"Content: {result.content[:200]}...")

    print(f"\n📊 Stats: {lenny_rag.get_stats()}")
