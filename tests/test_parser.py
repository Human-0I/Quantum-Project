from assembler.parser import parse_text


def test_parser_ignores_comments_and_blank_lines():
    program = """
    # comment
    INITIALIZE R 2

    APPLY H R // another comment
    """
    result = parse_text(program)
    assert [item.name for item in result] == ["INITIALIZE", "APPLY"]


def test_parser_reads_if_else():
    result = parse_text("""
    MEASURE R RES
    IF RES == [1, 0]
        APPLY X R
    ELSE
        APPLY H R
    ENDIF
    """)

    assert result[1].name == "IF"
    assert len(result[1].body) == 1
    assert len(result[1].else_body) == 1
