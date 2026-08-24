"""Tests for the RAG pipeline — with mocked LLM to test pipeline logic deterministically."""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from app.services.rag_pipeline import (
    run_rag_pipeline,
    _detect_idk,
    RAGResult,
    IDK_RESPONSE,
)


class TestDetectIdk:
    """Test the 'I don't know' detection logic."""

    def test_exact_idk_phrase(self):
        assert _detect_idk(IDK_RESPONSE)

    def test_i_dont_know(self):
        assert _detect_idk("I don't know the answer to that question.")

    def test_cannot_find(self):
        assert _detect_idk("I cannot find this information in the policy.")

    def test_policy_doesnt_address(self):
        assert _detect_idk("The policy doesn't address this topic.")

    def test_no_relevant_information(self):
        assert _detect_idk("There is no relevant information in the provided documents.")

    def test_normal_answer(self):
        assert not _detect_idk("The income limit is $2,500 per month.")

    def test_answer_with_numbers(self):
        assert not _detect_idk("Benefits are $425 per month for individuals.")

    def test_whitespace_handling(self):
        assert _detect_idk("  I don't know  ")

    def test_case_insensitive(self):
        assert _detect_idk("I DON'T HAVE ENOUGH INFORMATION in the current policy.")


class TestRunRagPipeline:
    """Integration tests for the RAG pipeline with mocked external dependencies."""

    @pytest.mark.asyncio
    async def test_threshold_gate_triggers(self):
        """When retrieval distance exceeds threshold, should return IDK without calling LLM."""
        with patch("app.services.rag_pipeline.embed_query", new_callable=AsyncMock) as mock_embed, \
             patch("app.services.rag_pipeline.search_chunks") as mock_search:

            mock_embed.return_value = [0.1] * 384
            mock_search.return_value = {
                "documents": ["Some text"],
                "metadatas": [{"section": "Section 1", "clause": "1.1", "page": 1}],
                "distances": [0.95],  # Far above threshold (0.35)
            }

            result = await run_rag_pipeline("test question", active_version_id=1)

            assert result.is_unknown is True
            assert result.citations == []
            assert IDK_RESPONSE in result.answer

    @pytest.mark.asyncio
    async def test_empty_results_triggers_idk(self):
        """When no chunks are retrieved, should return IDK."""
        with patch("app.services.rag_pipeline.embed_query", new_callable=AsyncMock) as mock_embed, \
             patch("app.services.rag_pipeline.search_chunks") as mock_search:

            mock_embed.return_value = [0.1] * 384
            mock_search.return_value = {
                "documents": [],
                "metadatas": [],
                "distances": [],
            }

            result = await run_rag_pipeline("test question", active_version_id=1)

            assert result.is_unknown is True
            assert result.citations == []

    @pytest.mark.asyncio
    async def test_successful_answer_with_citations(self):
        """When retrieval is good and LLM answers, should return answer with citations."""
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "The income limit is $2,500 per month."

        with patch("app.services.rag_pipeline.embed_query", new_callable=AsyncMock) as mock_embed, \
             patch("app.services.rag_pipeline.search_chunks") as mock_search, \
             patch("app.services.rag_pipeline.AsyncOpenAI") as mock_openai_class:

            mock_embed.return_value = [0.1] * 384
            mock_search.return_value = {
                "documents": ["3.1.1 The income limit for a household of one is $2,500."],
                "metadatas": [{"section": "Section 3: Income", "clause": "3.1.1", "page": 5, "policy_version_id": 1}],
                "distances": [0.15],  # Below threshold
            }

            mock_client = AsyncMock()
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai_class.return_value = mock_client

            result = await run_rag_pipeline("What is the income limit?", active_version_id=1)

            assert result.is_unknown is False
            assert "2,500" in result.answer
            assert len(result.citations) >= 1
            assert result.citations[0].section == "Section 3: Income"
            assert result.citations[0].clause == "3.1.1"

    @pytest.mark.asyncio
    async def test_llm_idk_response(self):
        """When LLM itself says IDK, should mark as unknown with no citations."""
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = IDK_RESPONSE

        with patch("app.services.rag_pipeline.embed_query", new_callable=AsyncMock) as mock_embed, \
             patch("app.services.rag_pipeline.search_chunks") as mock_search, \
             patch("app.services.rag_pipeline.AsyncOpenAI") as mock_openai_class:

            mock_embed.return_value = [0.1] * 384
            mock_search.return_value = {
                "documents": ["Some document text"],
                "metadatas": [{"section": "Section 1", "clause": "1.1", "page": 1, "policy_version_id": 1}],
                "distances": [0.2],
            }

            mock_client = AsyncMock()
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai_class.return_value = mock_client

            result = await run_rag_pipeline("Unrelated question?", active_version_id=1)

            assert result.is_unknown is True
            assert result.citations == []

    @pytest.mark.asyncio
    async def test_llm_failure_returns_idk(self):
        """When LLM call fails (all retries), should return IDK gracefully."""
        with patch("app.services.rag_pipeline.embed_query", new_callable=AsyncMock) as mock_embed, \
             patch("app.services.rag_pipeline.search_chunks") as mock_search, \
             patch("app.services.rag_pipeline.AsyncOpenAI") as mock_openai_class:

            mock_embed.return_value = [0.1] * 384
            mock_search.return_value = {
                "documents": ["Some text"],
                "metadatas": [{"section": "Section 1", "clause": "1.1", "page": 1, "policy_version_id": 1}],
                "distances": [0.1],
            }

            mock_client = AsyncMock()
            mock_client.chat.completions.create.side_effect = Exception("API Error")
            mock_openai_class.return_value = mock_client

            # Patch asyncio.sleep to avoid actual delays in tests
            with patch("asyncio.sleep", new_callable=AsyncMock):
                result = await run_rag_pipeline("test?", active_version_id=1)

            assert result.is_unknown is True
            assert IDK_RESPONSE in result.answer

    @pytest.mark.asyncio
    async def test_hallucination_detected(self):
        """When LLM hallucinates unretrieved citations, should reject the answer."""
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        # LLM hallucinates Section 99 which was not retrieved
        mock_response.choices[0].message.content = "According to Section 99, you are eligible."

        with patch("app.services.rag_pipeline.embed_query", new_callable=AsyncMock) as mock_embed, \
             patch("app.services.rag_pipeline.search_chunks") as mock_search, \
             patch("app.services.rag_pipeline.AsyncOpenAI") as mock_openai_class:

            mock_embed.return_value = [0.1] * 384
            mock_search.return_value = {
                "documents": ["Eligibility criteria..."],
                "metadatas": [{"section": "Section 2: Eligibility", "clause": "2.1", "page": 3, "policy_version_id": 1}],
                "distances": [0.1],
            }

            mock_client = AsyncMock()
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai_class.return_value = mock_client

            result = await run_rag_pipeline("Am I eligible?", active_version_id=1)

            assert result.is_unknown is True

    @pytest.mark.asyncio
    async def test_conversation_history_passed(self):
        """Verify that conversation history is included in the prompt."""
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "Yes, the limit is still $2,500."

        with patch("app.services.rag_pipeline.embed_query", new_callable=AsyncMock) as mock_embed, \
             patch("app.services.rag_pipeline.search_chunks") as mock_search, \
             patch("app.services.rag_pipeline.AsyncOpenAI") as mock_openai_class:

            mock_embed.return_value = [0.1] * 384
            mock_search.return_value = {
                "documents": ["Income limit is $2,500."],
                "metadatas": [{"section": "Section 3", "clause": "3.1", "page": 5, "policy_version_id": 1}],
                "distances": [0.1],
            }

            mock_client = AsyncMock()
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai_class.return_value = mock_client

            history = [
                {"role": "user", "content": "What is the income limit?"},
                {"role": "assistant", "content": "The income limit is $2,500."},
            ]

            result = await run_rag_pipeline(
                "Is that for a household of one?",
                active_version_id=1,
                conversation_history=history,
            )

            # Verify LLM was called with conversation context
            call_args = mock_client.chat.completions.create.call_args
            user_msg = call_args.kwargs["messages"][1]["content"]
            assert "CONVERSATION CONTEXT" in user_msg
            assert "income limit" in user_msg.lower()
