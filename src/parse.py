import re
import warnings
from pathlib import Path

from bs4 import BeautifulSoup, NavigableString, XMLParsedAsHTMLWarning

# The SEC serves inline XBRL (XHTML); we only want the text, so the HTML parser is enough.
warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)


def table_to_text(table):
    """Render a table as one line per row, cells joined by ' | ', so a row's label and values stay together."""
    rows = []
    for tr in table.find_all("tr"):
        cells = [c.get_text(" ", strip=True) for c in tr.find_all(["td", "th"])]
        cells = [c for c in cells if c]
        if cells:
            rows.append(" | ".join(cells))
    return "\n".join(rows)


def parse_filing(path):
    """Return the readable text of an EDGAR 10-K HTML file, with tables flattened row by row."""
    soup = BeautifulSoup(Path(path).read_text(encoding="utf-8"), "lxml")

    header = soup.find("ix:header")  # hidden XBRL metadata, not document content
    if header:
        header.decompose()

    for table in soup.find_all("table"):
        table.replace_with(NavigableString("\n" + table_to_text(table) + "\n"))

    return soup.get_text("\n", strip=True)


# A real heading line looks like "Item 1A. Risk Factors."; table-of-contents rows contain " | " and are skipped.
ITEM_HEADING = re.compile(r"^Item (\d+[A-C]?)\.\s*(.*)$")


def split_sections(text):
    """Split filing text into sections at "Item N." heading lines.

    Args:
        text: output of parse_filing.

    Returns:
        List of {"section": "Item 1A. Risk Factors.", "text": "..."} in document order.
        Text before the first Item is returned as "Front matter".
    """
    sections = [{"section": "Front matter", "lines": []}]
    for line in text.split("\n"):
        if ITEM_HEADING.match(line) and " | " not in line:
            sections.append({"section": line.strip(), "lines": []})
        else:
            sections[-1]["lines"].append(line)
    return [{"section": s["section"], "text": "\n".join(s["lines"])} for s in sections]


if __name__ == "__main__":
    import sys

    for s in split_sections(parse_filing(sys.argv[1])):
        print(f"{len(s['text']):>9,}  {s['section'][:80]}")
