from src.chunk import (
    chunk_filing,
    count_tokens,
    footer_page,
    make_unit,
    pack_section,
    read_units,
    relabel_annual_report,
)

SOURCE = {
    "company": "Test Bank",
    "form": "10-K",
    "fiscal_year": 2025,
    "accession": "0000000000-26-000001",
    "url": "https://example.com/filing.htm",
    "file": "test_10k_2025.htm",
}


def test_footer_page_recognises_all_three_footer_styles():
    assert footer_page("44 | Test Bank/2025 Form 10-K", 43) == 44
    assert footer_page("Test Bank/2025 Form 10-K | 45", 44) == 45
    assert footer_page("12", 11) == 12


def test_footer_page_ignores_numbers_that_are_not_the_next_page():
    assert footer_page("238", 33) is None
    assert footer_page("44 | Test Bank/2025 Form 10-K", 50) is None
    assert footer_page("A normal sentence.", 10) is None


def test_read_units_assigns_page_and_drops_footer():
    text = "Item 1. Business.\nWe sell loans.\n1\nWe also sell cards.\n2"
    units = read_units(text)
    assert [(u.text, u.page) for u in units] == [
        ("Item 1. Business.", 1),
        ("We sell loans.", 1),
        ("We also sell cards.", 2),
    ]


def test_read_units_skips_table_of_contents_rows_as_headings():
    units = read_units("Item 1A. | Risk Factors. | 9-31\nItem 1A. Risk Factors.\nSome risk.")
    assert units[0].section == "Front matter"
    assert units[2].section == "Item 1A. Risk Factors."


def test_relabel_gives_item_15_pages_the_pointed_to_section():
    item7 = "Item 7. Management's Discussion."
    units = [
        make_unit(item7, item7),
        make_unit("MD&A appears on pages 46-160.", item7),
        make_unit("revenue discussion", "Item 15. Exhibits.", page=50),
        make_unit("an actual exhibit", "Item 15. Exhibits.", page=40),
    ]
    relabel_annual_report(units)
    assert units[2].section == item7
    assert units[3].section == "Item 15. Exhibits."


def test_pack_section_respects_size_limit_and_repeats_overlap():
    units = [make_unit(f"Sentence number {i} about interest income.", "S") for i in range(60)]
    groups = pack_section(units, max_tokens=100, overlap=30)
    assert len(groups) > 1
    for group in groups:
        assert sum(u.tokens for u in group) <= 100
    for previous, following in zip(groups, groups[1:]):
        assert following[0] in previous  # overlap: next chunk starts with units the previous one ended with
        assert following[-1] not in previous  # ...but also contains new material


def test_chunk_filing_end_to_end(tmp_path):
    paragraph = "Interest rates affect our net interest income. " * 20
    html = (
        "<html><body>"
        f"<p>Item 1. Business.</p><p>{paragraph}</p>"
        f"<p>Item 1A. Risk Factors.</p><p>{paragraph}</p><p>{paragraph}</p>"
        "</body></html>"
    )
    path = tmp_path / "filing.htm"
    path.write_text(html, encoding="utf-8")

    chunks = chunk_filing(path, SOURCE, max_tokens=120, overlap=30)

    assert {c["metadata"]["section"] for c in chunks} == {"Item 1. Business.", "Item 1A. Risk Factors."}
    for chunk in chunks:
        assert count_tokens(chunk["text"]) <= 120
        assert chunk["metadata"]["company"] == "Test Bank"
        assert chunk["metadata"]["fiscal_year"] == 2025
    assert len({c["chunk_id"] for c in chunks}) == len(chunks)
    # a chunk never mixes sections
    assert not any("Item 1A." in c["text"] and c["metadata"]["section"] == "Item 1. Business." for c in chunks)
