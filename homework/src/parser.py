from pathlib import Path

from lark import Lark, Transformer, Tree
from lark.exceptions import VisitError


class ConfigError(ValueError):
    """Ошибка в конфигурации."""


class ConfigTransformer(Transformer):
    def __init__(self):
        super().__init__()
        self.constants = {}

    def number(self, children):
        return int(children[0])

    def string(self, children):
        return str(children[0])[2:-1]

    def value(self, children):
        return children[0]

    def pair(self, children):
        key, value = children
        return str(key), value

    def table(self, children):
        return dict(children)

    def start(self, children):
        return children[-1]

    def declaration(self, children):
        value, name = children
        self.constants[str(name)] = value

    def reference(self, children):
        name = str(children[0])

        if name not in self.constants:
            raise ConfigError(f"Неизвестная константа '{name}'")

        return self.constants[name]


grammar_path = Path(__file__).with_name("grammar.lark")
grammar = grammar_path.read_text(encoding="utf-8")
parser = Lark(grammar, parser="lalr")


def parse_tree(text: str) -> Tree:
    """Разобрать текст конфигурации и вернуть дерево Lark."""
    return parser.parse(text)


def parse_config(text: str):
    """Разобрать конфигурацию и подставить значения констант."""
    tree = parse_tree(text)

    try:
        return ConfigTransformer().transform(tree)
    except VisitError as error:
        if isinstance(error.orig_exc, ConfigError):
            raise error.orig_exc from None
        raise
