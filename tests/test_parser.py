from assembler.parser import parse_text


def test_parser_ignores_comments_and_blank_lines():
    program = """
    # comment
    INITIALIZE R 2

    APPLY H R // another comment
    """
    result = parse_text(program)
    assert [item.name for item in result] == ["INITIALIZE", "APPLY"]
