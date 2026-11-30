import shlex


def tokenize_line(line):
    """Split one assembly line into tokens, while respecting quoted text."""
    lexer = shlex.shlex(line, posix=True)
    lexer.whitespace_split = True
    lexer.commenters = "#"
    return list(lexer)
