import enum


class OrderStatus(str, enum.Enum):
    TEMP = "TEMP"
    CLOSE = "CLOSE"


class FilterOperator(str, enum.Enum):
    GT = ">"
    LT = "<"
    EQ = "="


class ChatRole(str, enum.Enum):
    USER = "user"
    ASSISTANT = "assistant"
