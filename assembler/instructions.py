from dataclasses import dataclass, field


@dataclass
class Instruction:
    name: str
    arguments: list
    line_number: int
    body: list = field(default_factory=list)
    else_body: list = field(default_factory=list)
