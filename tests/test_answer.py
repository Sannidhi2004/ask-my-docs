from src.answer import REFUSAL, answer_question, format_context, load_system_prompt


def fake_chunk(i, section="Item 7. MD&A.", page=10):
    return {
        "chunk_id": f"c{i}",
        "text": f"text of chunk {i}",
        "metadata": {
            "company": "Test Bank", "form": "10-K", "fiscal_year": 2025, "accession": "a",
            "url": "https://example.com", "section": section, "page_start": page, "page_end": page + 1,
        },
    }


def retriever(query, k):
    return [fake_chunk(i) for i in range(1, k + 1)]


def test_system_prompt_contains_the_exact_refusal_sentence():
    assert REFUSAL in load_system_prompt()


def test_context_is_numbered_and_labelled():
    context = format_context([fake_chunk(1), fake_chunk(2, section="Item 1A. Risk Factors.", page=20)])
    assert "[1] Test Bank 10-K FY2025, Item 7. MD&A. (p. 10)" in context
    assert "[2] Test Bank 10-K FY2025, Item 1A. Risk Factors. (p. 20)" in context


def test_sources_are_only_the_passages_the_answer_cited():
    result = answer_question("q", retriever, llm=lambda s, u: "Net income rose [2]. Revenue grew [4].", k=5)
    assert [s["number"] for s in result["sources"]] == [2, 4]
    assert len(result["retrieved"]) == 5
    assert not result["refused"]


def test_citation_to_a_passage_that_was_never_given_is_dropped():
    result = answer_question("q", retriever, llm=lambda s, u: "Made up claim [9].", k=3)
    assert result["sources"] == []


def test_refusal_is_detected_and_has_no_sources():
    result = answer_question("q", retriever, llm=lambda s, u: REFUSAL, k=3)
    assert result["refused"]
    assert result["sources"] == []


def test_user_message_contains_context_and_question():
    seen = {}

    def llm(system, user):
        seen["user"] = user
        return "ok [1]"

    answer_question("What is CET1?", retriever, llm=llm, k=2)
    assert "text of chunk 1" in seen["user"] and "Question: What is CET1?" in seen["user"]


def test_refusal_with_citations_attached_is_still_a_refusal():
    # Regression: the model once replied "<refusal sentence> [1][2][3]" and it was treated as an answer with 3 sources.
    reply = REFUSAL.rstrip(".") + " [1][2][3]"
    result = answer_question("q", retriever, llm=lambda s, u: reply, k=3)
    assert result["refused"] and result["sources"] == [] and result["answer"] == REFUSAL


def test_a_real_answer_is_not_mistaken_for_a_refusal():
    result = answer_question("q", retriever, llm=lambda s, u: "Net income was $57,048 million [1].", k=3)
    assert not result["refused"]
