"""
llm_service.py - LLM Integration Service

This module handles communication with the Claude API.
It's responsible for:
1. Formatting prompts with document context
2. Sending requests to Claude
3. Processing and returning responses

Think of this as your API client class in PHP.
"""

import os
from typing import List
import anthropic


class LLMService:
    """
    Service for interacting with Claude API.

    This is where the "magic" happens - we send your question
    along with relevant document chunks to Claude, and it
    generates an answer based on that context.
    """

    def __init__(self):
        """
        Initialize the LLM service with API credentials.

        The API key is read from environment variable for security.
        Never hardcode API keys in your code!
        """
        self.api_key = os.getenv('ANTHROPIC_API_KEY')

        if not self.api_key:
            raise ValueError(
                "ANTHROPIC_API_KEY environment variable not set!\n"
                "Get your key at: https://console.anthropic.com/\n"
                "Then set it with: export ANTHROPIC_API_KEY='your-key'"
            )

        # Initialize the Anthropic client
        self.client = anthropic.Anthropic(api_key=self.api_key)

        # Model to use - claude-sonnet is a good balance of speed and quality
        self.model = "claude-sonnet-4-20250514"

    def get_answer(self, question: str, context_chunks: List[str], document_name: str) -> str:
        """
        Get an answer to a question based on document context.

        This is RAG (Retrieval-Augmented Generation) in action:
        1. We provide relevant context from the document
        2. Claude uses this context to answer the question
        3. This grounds the response in your actual document

        Args:
            question: The user's question
            context_chunks: Relevant chunks from the document
            document_name: Name of the source document

        Returns:
            Claude's answer as a string
        """
        # Build the context from chunks
        context = self._build_context(context_chunks)

        # Create the prompt
        # This is "prompt engineering" - how you structure the prompt matters!
        system_prompt = self._create_system_prompt(document_name)
        user_message = self._create_user_message(question, context)

        try:
            # Make the API call
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,  # Maximum length of response
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_message}
                ]
            )

            # Extract the text response
            # The API returns a structured response with content blocks
            answer = response.content[0].text

            return answer

        except anthropic.APIError as e:
            # Handle API errors gracefully
            raise Exception(f"Claude API error: {str(e)}")

    def _build_context(self, chunks: List[str]) -> str:
        """
        Combine chunks into a single context string.

        We number the chunks so Claude can reference them.
        """
        if not chunks:
            return "No relevant content found in the document."

        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            context_parts.append(f"[Section {i}]\n{chunk}")

        return "\n\n".join(context_parts)

    def _create_system_prompt(self, document_name: str) -> str:
        """
        Create the system prompt that sets Claude's behavior.

        System prompts tell the model:
        - What role to play
        - How to behave
        - What rules to follow

        This is like setting up application configuration.
        """
        return f"""You are a helpful document assistant. Your job is to answer questions 
about the document "{document_name}" based on the provided context.

Rules:
1. Only answer based on the provided document context
2. If the context doesn't contain enough information, say so clearly
3. Quote relevant parts of the document when helpful
4. Be concise but thorough
5. If you're unsure, express your uncertainty

Remember: You should only use information from the provided context, not your general knowledge."""

    def _create_user_message(self, question: str, context: str) -> str:
        """
        Create the user message with question and context.

        The structure here helps Claude understand:
        1. What document content is available (context)
        2. What the user wants to know (question)
        """
        return f"""Here is the relevant content from the document:

<document_context>
{context}
</document_context>

Based on this document content, please answer the following question:

<question>
{question}
</question>

Please provide a helpful, accurate answer based only on the document content provided above."""

    def test_connection(self) -> bool:
        """
        Test if the API connection works.

        Useful for debugging setup issues.
        """
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=50,
                messages=[
                    {"role": "user", "content": "Say 'Connection successful!' and nothing else."}
                ]
            )
            return "successful" in response.content[0].text.lower()
        except Exception as e:
            print(f"Connection test failed: {e}")
            return False


# Test the module if run directly
if __name__ == '__main__':
    print("Testing LLM Service...")
    print("-" * 40)

    try:
        service = LLMService()
        print("✓ Service initialized successfully")

        # Test connection
        print("\nTesting API connection...")
        if service.test_connection():
            print("✓ API connection successful!")
        else:
            print("✗ API connection failed")

        # Test a simple question
        print("\nTesting Q&A capability...")
        test_context = [
            "Python was created by Guido van Rossum and first released in 1991.",
            "Python is known for its simple syntax and is used in web development, data science, and AI."
        ]

        answer = service.get_answer(
            question="Who created Python?",
            context_chunks=test_context,
            document_name="test_document.txt"
        )

        print(f"Question: Who created Python?")
        print(f"Answer: {answer}")
        print("\n✓ Q&A test successful!")

    except ValueError as e:
        print(f"✗ Setup error: {e}")
    except Exception as e:
        print(f"✗ Error: {e}")