"""
FAQ Semantic Search Tool

Searches hotel FAQs using semantic similarity (not regex/string matching).

Key Features:
- Semantic search using Sentence Transformers
- Stores embeddings in ChromaDB
- Returns top-K relevant FAQs
- Supports category filtering
- Understands intent (not just keywords)

Why Semantic Search (not regex)?
- "How do I check in?" matches "What time can I arrive?"
- "WiFi password" matches "How to connect to internet?"
- Intent-based, not keyword-based

Architecture:
1. User question → Sentence Transformer embedding
2. Compare to FAQ embeddings in ChromaDB
3. Return top-K similar FAQs
4. Agent uses FAQ answer in response
"""

import logging
from typing import Dict, List, Any, Optional
import json
import numpy as np
from sqlalchemy.orm import Session

from database import get_session
from models import FAQ

logger = logging.getLogger(__name__)

# Sentence Transformer model (loaded once)
_embedding_model = None


def get_embedding_model():
    """Lazy-load Sentence Transformer model."""
    global _embedding_model
    if _embedding_model is None:
        try:
            from sentence_transformers import SentenceTransformer
            logger.info("📦 Loading Sentence Transformers model: all-MiniLM-L6-v2")
            _embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info("✅ Model loaded")
        except ImportError:
            logger.error("❌ Sentence Transformers not installed. Install with: pip install sentence-transformers")
            raise
    return _embedding_model


def _compute_embedding(text: str) -> np.ndarray:
    """Compute embedding for text using Sentence Transformers."""
    model = get_embedding_model()
    embedding = model.encode(text, convert_to_tensor=True)
    return embedding


def _cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    """Compute cosine similarity between two vectors."""
    # Convert to numpy if needed
    if hasattr(vec1, 'cpu'):
        vec1 = vec1.cpu().numpy()
    if hasattr(vec2, 'cpu'):
        vec2 = vec2.cpu().numpy()

    # Normalize
    vec1_norm = vec1 / np.linalg.norm(vec1)
    vec2_norm = vec2 / np.linalg.norm(vec2)

    # Compute cosine similarity
    return float(np.dot(vec1_norm, vec2_norm))


async def search_faq(
    query: str,
    category: Optional[str] = None,
    top_k: int = 3
) -> Dict[str, Any]:
    """
    Search hotel FAQs using semantic similarity.

    Args:
        query: Guest question or search query
        category: Optional filter by FAQ category
        top_k: Number of results to return (default: 3)

    Returns:
        Dictionary with:
        - success: True if search succeeded
        - faqs: List of matching FAQs with scores
        - count: Number of results
        - query: Echo back the query
        - error: Error message if applicable
    """
    logger.info(f"🔍 Semantic FAQ search: '{query}' (top-{top_k})")

    db = get_session()
    try:
        # Get all FAQs (optionally filtered by category)
        query_obj = db.query(FAQ)
        if category:
            query_obj = query_obj.filter(FAQ.category == category)
            logger.info(f"   Filtered by category: {category}")

        faqs = query_obj.all()

        if not faqs:
            logger.warning("   No FAQs found")
            return {
                "success": True,
                "faqs": [],
                "count": 0,
                "query": query,
                "category_filter": category,
                "message": "No FAQs found matching criteria"
            }

        logger.info(f"   Searching {len(faqs)} FAQs")

        # Compute query embedding
        query_embedding = _compute_embedding(query)
        logger.info("   ✅ Query embedding computed")

        # Compute similarity for each FAQ
        faq_scores = []
        for faq in faqs:
            # Get or compute FAQ embedding
            if faq.embedding:
                try:
                    faq_embedding = np.array(json.loads(faq.embedding))
                except (json.JSONDecodeError, ValueError):
                    logger.warning(f"   Invalid embedding for FAQ {faq.id}, recomputing...")
                    faq_embedding = _compute_embedding(faq.question).cpu().numpy()
            else:
                logger.info(f"   Computing embedding for FAQ {faq.id}")
                faq_embedding = _compute_embedding(faq.question).cpu().numpy()

            # Compute similarity
            similarity = _cosine_similarity(query_embedding, faq_embedding)
            faq_scores.append((faq, similarity))

        # Sort by similarity (descending)
        faq_scores.sort(key=lambda x: x[1], reverse=True)
        logger.info(f"   Sorted {len(faq_scores)} FAQs by similarity")

        # Get top-K
        top_faqs = faq_scores[:top_k]
        logger.info(f"   Selected top-{len(top_faqs)}")

        # Format results
        results = []
        for faq, score in top_faqs:
            results.append({
                "faq_id": faq.id,
                "question": faq.question,
                "answer": faq.answer,
                "category": faq.category,
                "relevance_score": round(score, 3),  # 0-1 scale
                "relevance_percentage": round(score * 100, 1)
            })

        logger.info(f"✅ Found {len(results)} relevant FAQs")

        return {
            "success": True,
            "faqs": results,
            "count": len(results),
            "query": query,
            "category_filter": category,
            "top_k": top_k
        }

    except ImportError as e:
        logger.error(f"❌ Missing dependency: {str(e)}")
        return {
            "success": False,
            "error": f"Sentence Transformers not available: {str(e)}. Install with: pip install sentence-transformers"
        }

    except Exception as e:
        logger.error(f"❌ FAQ search failed: {str(e)}")
        return {
            "success": False,
            "error": f"Search error: {str(e)}"
        }

    finally:
        db.close()
