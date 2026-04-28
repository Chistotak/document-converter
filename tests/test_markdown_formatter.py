from src.infrastructure.formatters.heuristic_markdown_formatter import (
    HeuristicMarkdownFormatter,
)


def test_formats_heading_and_lists() -> None:
    formatter = HeuristicMarkdownFormatter()
    source = "\n".join(
        [
            "1. INTRODUCTION",
            "This is a wrapped",
            "paragraph line.",
            "",
            "1) first item",
            "2) second item",
        ]
    )

    result = formatter.format(source)

    assert "## INTRODUCTION" in result
    assert "This is a wrapped paragraph line." in result
    assert "- first item" in result
    assert "- second item" in result


def test_keeps_unordered_list_items() -> None:
    formatter = HeuristicMarkdownFormatter()
    source = "- alpha\n- beta"

    result = formatter.format(source)

    assert result == "- alpha\n\n- beta"


def test_merges_wrapped_paragraph_lines() -> None:
    formatter = HeuristicMarkdownFormatter()
    source = "This is line one\nthat should stay in one paragraph.\n\nNext block."

    result = formatter.format(source)

    assert "This is line one that should stay in one paragraph." in result
    assert "\n\nNext block." in result


def test_does_not_convert_sentence_to_heading() -> None:
    formatter = HeuristicMarkdownFormatter()
    source = "1) first item\n2) second item\n\nThis is not a heading."

    result = formatter.format(source)

    assert "## This is not a heading." not in result
    assert "- first item" in result
    assert "- second item" in result


def test_renders_simple_table_block() -> None:
    formatter = HeuristicMarkdownFormatter()
    source = "name | age\nAlice | 30\nBob | 25"

    result = formatter.format(source)

    assert "| name | age |" in result
    assert "| --- | --- |" in result
    assert "| Alice | 30 |" in result


def test_does_not_render_invalid_table_with_uneven_columns() -> None:
    formatter = HeuristicMarkdownFormatter()
    source = "name | age\nAlice | 30 | extra\nBob | 25"

    result = formatter.format(source)

    assert "| --- | --- |" not in result


def test_does_not_render_table_for_single_row() -> None:
    formatter = HeuristicMarkdownFormatter()
    source = "name | age"

    result = formatter.format(source)

    assert "| --- | --- |" not in result
