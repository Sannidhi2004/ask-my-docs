import pytest

from src.config import CHUNKS_PATH

from src.bm25 import bm25_search, tokenize
from src.search import reciprocal_rank_fusion, search


def chunk(cid):
    return {"chunk_id": cid, "text": cid, "metadata": {}}


def test_tokenizer_keeps_numbers_and_codes_whole():
    assert tokenize("CET1 ratio was 14.6% and NII 95,443") == ["cet1", "ratio", "was", "14.6", "and", "nii", "95,443"]


def test_rrf_prefers_chunks_ranked_well_in_both_lists():
    vector = [chunk("a"), chunk("b"), chunk("c")]
    keyword = [chunk("c"), chunk("b"), chunk("d")]
    fused = reciprocal_rank_fusion([vector, keyword], k=4)
    assert {c["chunk_id"] for c in fused[:2]} == {"b", "c"}  # both appear in two lists, so both beat a and d
    assert len({c["chunk_id"] for c in fused}) == len(fused)  # duplicates merged


def test_rrf_score_is_sum_of_reciprocal_ranks():
    fused = reciprocal_rank_fusion([[chunk("a")], [chunk("a")]], k=1, rrf_k=60)
    assert fused[0]["score"] == pytest.approx(2 / 61)


def test_unknown_search_mode_is_rejected():
    with pytest.raises(ValueError):
        search("q", mode="nonsense")


@pytest.mark.skipif(not CHUNKS_PATH.exists(), reason="needs data/chunks.jsonl (run the download and chunk steps)")
def test_bm25_finds_an_exact_figure_in_the_real_index():
    hits = bm25_search("95,443", k=3)
    assert hits and all("95,443" in h["text"] for h in hits)
