"""
document_processor.py - Document Processing Module

This module handles:
1. Reading documents from various formats
2. Splitting documents into chunks (for LLM context limits)
3. Finding relevant chunks based on questions (simple RAG)

In PHP terms, this is like a service class that handles document logic.
"""

import os
import re
from typing import List


class DocumentProcessor:
    """
    Handles document processing for the Q&A system.

    Key concept: LLMs have token limits, so we can't send entire documents.
    Instead, we split documents into chunks and only send relevant ones.
    """

    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        """
        Initialize the processor.

        Args:
            chunk_size: Target size of each chunk (in characters)
            chunk_overlap: Overlap between chunks (to maintain context)
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def process_document(self, filepath: str) -> List[str]:
        """
        Read a document and split it into chunks.

        Args:
            filepath: Path to the document file

        Returns:
            List of text chunks
        """
        # Read the document based on file type
        text = self._read_document(filepath)

        # Split into chunks
        chunks = self._split_into_chunks(text)

        return chunks

    def _read_document(self, filepath: str) -> str:
        """
        Read document content based on file extension.

        In PHP, you might use file_get_contents() for this.
        """
        extension = os.path.splitext(filepath)[1].lower()

        if extension in ['.txt', '.md']:
            # Plain text files - just read them
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()

        elif extension == '.docx':
            # Word documents - use python-docx library
            try:
                from docx import Document
                doc = Document(filepath)

                # Extract text from all paragraphs
                paragraphs = [para.text for para in doc.paragraphs]
                return '\n'.join(paragraphs)

            except ImportError:
                raise Exception("python-docx not installed. Run: pip install python-docx")

        else:
            raise Exception(f"Unsupported file type: {extension}")

    def _split_into_chunks(self, text: str) -> List[str]:
        """
        Split text into overlapping chunks.

        Why overlap? So we don't cut sentences in the middle and lose context.

        Example with chunk_size=100, overlap=20:
        "This is a long document..." becomes:
        - Chunk 1: "This is a long document about..." (chars 0-100)
        - Chunk 2: "...about programming and..." (chars 80-180, overlaps with chunk 1)
        """
        # Clean up the text
        text = self._clean_text(text)

        if len(text) <= self.chunk_size:
            return [text] if text.strip() else []

        chunks = []
        start = 0

        while start < len(text):
            # Get chunk of target size
            end = start + self.chunk_size

            # Try to break at sentence boundary (avoid cutting mid-sentence)
            if end < len(text):
                # Look for sentence ending (.!?) near the end of chunk
                last_period = text.rfind('.', start + self.chunk_size - 100, end)
                last_question = text.rfind('?', start + self.chunk_size - 100, end)
                last_exclaim = text.rfind('!', start + self.chunk_size - 100, end)

                # Use the latest sentence boundary
                best_break = max(last_period, last_question, last_exclaim)

                if best_break > start:
                    end = best_break + 1

            # Extract and store chunk
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            # Move to next chunk with overlap
            start = end - self.chunk_overlap

        return chunks

    def _clean_text(self, text: str) -> str:
        """
        Clean up text for better processing.

        Similar to how you might sanitize user input in PHP.
        """
        # Replace multiple newlines with single newline
        text = re.sub(r'\n{3,}', '\n\n', text)

        # Replace multiple spaces with single space
        text = re.sub(r' {2,}', ' ', text)

        # Remove non-printable characters
        text = ''.join(char for char in text if char.isprintable() or char in '\n\t')

        return text.strip()

    def find_relevant_chunks(self, question: str, chunks: List[str], top_k: int = 3) -> List[str]:
        """
        Find the most relevant chunks for a question.

        This is a SIMPLIFIED version of RAG retrieval.
        In production, you'd use embeddings and vector search.

        Current approach: keyword matching (simple but effective for learning)

        Args:
            question: The user's question
            chunks: List of document chunks
            top_k: Number of chunks to return

        Returns:
            List of most relevant chunks
        """
        # Extract keywords from question
        keywords = self._extract_keywords(question)

        # Score each chunk based on keyword matches
        chunk_scores = []

        for i, chunk in enumerate(chunks):
            chunk_lower = chunk.lower()
            score = 0

            for keyword in keywords:
                # Count keyword occurrences
                count = chunk_lower.count(keyword.lower())
                score += count

            chunk_scores.append((i, score, chunk))

        # Sort by score (highest first)
        chunk_scores.sort(key=lambda x: x[1], reverse=True)

        # Return top_k chunks with score > 0
        relevant = [chunk for i, score, chunk in chunk_scores[:top_k] if score > 0]

        # If no matches found, return first few chunks as context
        if not relevant:
            relevant = chunks[:top_k]

        return relevant

    def _extract_keywords(self, text: str) -> List[str]:
        """
        Extract meaningful keywords from text.

        Removes common words (stopwords) that don't carry meaning.
        """
        # Common English stopwords to ignore
        stopwords = {
            'a', 'an', 'the', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
            'should', 'may', 'might', 'must', 'shall', 'can', 'need', 'dare',
            'ought', 'used', 'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by',
            'from', 'as', 'into', 'through', 'during', 'before', 'after', 'above',
            'below', 'between', 'under', 'again', 'further', 'then', 'once',
            'here', 'there', 'when', 'where', 'why', 'how', 'all', 'each', 'few',
            'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not', 'only',
            'own', 'same', 'so', 'than', 'too', 'very', 'just', 'and', 'but',
            'if', 'or', 'because', 'until', 'while', 'this', 'that', 'these',
            'those', 'what', 'which', 'who', 'whom', 'i', 'me', 'my', 'myself',
            'we', 'our', 'you', 'your', 'he', 'him', 'his', 'she', 'her', 'it',
            'its', 'they', 'them', 'their', 'about', 'tell', 'explain', 'describe'
        }

        # Split into words and filter
        words = re.findall(r'\b\w+\b', text.lower())
        keywords = [word for word in words if word not in stopwords and len(word) > 2]

        return keywords


# Test the module if run directly
if __name__ == '__main__':
    # Simple test
    processor = DocumentProcessor()

    test_text = """
    Python is a high-level programming language. It was created by Guido van Rossum
    and released in 1991. Python is known for its simple syntax and readability.

    Many developers use Python for web development, data science, and artificial
    intelligence. Popular frameworks include Django and Flask for web development,
    and TensorFlow and PyTorch for machine learning.
    """

    # Test chunking
    chunks = processor._split_into_chunks(test_text)
    print(f"Split into {len(chunks)} chunks:")
    for i, chunk in enumerate(chunks):
        print(f"\nChunk {i + 1}:")
        print(chunk[:100] + "..." if len(chunk) > 100 else chunk)

    # Test keyword extraction
    question = "What is Python used for?"
    keywords = processor._extract_keywords(question)
    print(f"\nKeywords from question: {keywords}")

    # Test relevance search
    relevant = processor.find_relevant_chunks(question, chunks)
    print(f"\nFound {len(relevant)} relevant chunks")