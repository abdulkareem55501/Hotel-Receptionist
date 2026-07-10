"""
RAG (Retrieval Augmented Generation) Pipeline

Handles FAQ semantic search using:
- Sentence Transformers (embeddings)
- ChromaDB (vector database)

Architecture:
1. FAQ documents loaded from database
2. Converted to embeddings via Sentence Transformers
3. Stored in ChromaDB for similarity search
4. Query: text → embedding → vector search → FAQ results

This enables natural language FAQ search (not regex).
"""

import logging
from typing import List, Dict, Any, Optional
import json

logger = logging.getLogger(__name__)

# ChromaDB and Sentence Transformers (lazy-loaded)
_chroma_client = None
_embedding_model = None


def get_chroma_client():
    """Get or create ChromaDB client."""
    global _chroma_client
    if _chroma_client is None:
        try:
            import chromadb
            logger.info("📦 Initializing ChromaDB client")
            _chroma_client = chromadb.Client()
            logger.info(" ChromaDB client ready")
        except ImportError:
            logger.error(" ChromaDB not installed. Install with: pip install chromadb")
            raise
    return _chroma_client


def get_embedding_model():
    """Get or create embedding model."""
    global _embedding_model
    if _embedding_model is None:
        try:
            from sentence_transformers import SentenceTransformer
            logger.info("📦 Loading Sentence Transformers model")
            _embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info(" Embedding model ready")
        except ImportError:
            logger.error(" Sentence Transformers not installed. Install with: pip install sentence-transformers")
            raise
    return _embedding_model


def initialize_faq_collection():
    """
    Initialize ChromaDB collection for FAQs.

    Creates collection if it doesn't exist.
    """
    logger.info("🔄 Initializing FAQ collection in ChromaDB...")

    try:
        client = get_chroma_client()

        # Create or get collection
        collection = client.get_or_create_collection(
            name="hotel_faqs",
            metadata={"hnsw:space": "cosine"}  # Use cosine similarity
        )

        logger.info(f" FAQ collection ready (cosine similarity)")
        return collection

    except Exception as e:
        logger.error(f" Failed to initialize FAQ collection: {e}")
        raise


def load_faqs_to_chromadb():
    """
    Load FAQs from database into ChromaDB.

    This should be called on startup to populate the vector database.
    """
    logger.info("📚 Loading FAQs into ChromaDB...")

    from database import get_session
    from models import FAQ

    try:
        db = get_session()
        faqs = db.query(FAQ).all()
        db.close()

        if not faqs:
            logger.warning("  No FAQs found in database")
            return

        logger.info(f"   Found {len(faqs)} FAQs")

        # Initialize collection
        collection = initialize_faq_collection()

        # Get embedding model
        embedding_model = get_embedding_model()

        # Load FAQs with embeddings
        for faq in faqs:
            # Compute embedding
            embedding = embedding_model.encode(faq.question)

            # Add to ChromaDB
            try:
                collection.add(
                    ids=[f"faq_{faq.id}"],
                    documents=[faq.question],
                    metadatas=[{
                        "faq_id": str(faq.id),
                        "question": faq.question,
                        "answer": faq.answer,
                        "category": faq.category
                    }],
                    embeddings=[embedding.tolist()]
                )
            except Exception as e:
                logger.warning(f"     Failed to add FAQ {faq.id}: {e}")
                continue

        logger.info(f" Loaded {len(faqs)} FAQs into ChromaDB")

    except Exception as e:
        logger.error(f" Failed to load FAQs: {e}")
        raise


def search_faqs(
    query: str,
    top_k: int = 3,
    category_filter: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Search FAQs using semantic similarity.

    Args:
        query: Search query (natural language question)
        top_k: Number of results to return
        category_filter: Optional category filter

    Returns:
        List of matching FAQs with relevance scores
    """
    logger.info(f"🔍 Searching FAQs: {query[:50]}... (top-{top_k})")

    try:
        # Get collection
        collection = initialize_faq_collection()

        # Get embedding model
        embedding_model = get_embedding_model()

        # Compute query embedding
        query_embedding = embedding_model.encode(query).tolist()

        # Search in ChromaDB
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where={"category": category_filter} if category_filter else None
        )

        # Format results
        faqs = []
        if results and results["ids"]:
            for i, faq_id in enumerate(results["ids"][0]):
                metadata = results["metadatas"][0][i]
                distance = results["distances"][0][i] if "distances" in results else None

                # Convert distance to similarity score (0-1)
                # ChromaDB returns distance, so similarity = 1 - distance
                similarity = 1.0 - distance if distance is not None else 1.0

                faqs.append({
                    "faq_id": metadata.get("faq_id"),
                    "question": metadata.get("question"),
                    "answer": metadata.get("answer"),
                    "category": metadata.get("category"),
                    "relevance_score": round(similarity, 3),
                    "relevance_percentage": round(similarity * 100, 1)
                })

        logger.info(f" Found {len(faqs)} matching FAQs")
        return faqs

    except Exception as e:
        logger.error(f" FAQ search failed: {e}")
        raise


def clear_faq_collection():
    """
    Clear all FAQs from ChromaDB.

    Use this for testing or reloading FAQs.
    """
    logger.warning("🗑️  Clearing FAQ collection...")

    try:
        client = get_chroma_client()
        client.delete_collection(name="hotel_faqs")
        logger.info(" FAQ collection cleared")

    except Exception as e:
        logger.warning(f"  Failed to clear collection: {e}")


def get_collection_stats() -> Dict[str, Any]:
    """Get statistics about the FAQ collection."""
    try:
        collection = initialize_faq_collection()
        count = collection.count()

        return {
            "collection_name": "hotel_faqs",
            "total_faqs": count,
            "embedding_model": "all-MiniLM-L6-v2",
            "similarity_metric": "cosine"
        }

    except Exception as e:
        logger.error(f"Failed to get collection stats: {e}")
        return {"error": str(e)}
