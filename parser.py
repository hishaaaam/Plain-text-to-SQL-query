import re


# ---------- ACTION WORDS ---------- #

ACTIONS = {
    "show": "SELECT",
    "list": "SELECT",
    "display": "SELECT",
    "count": "COUNT"
}


# ---------- AGGREGATION WORDS ---------- #

AGGREGATIONS = {
    "highest": "MAX",
    "maximum": "MAX",
    "lowest": "MIN",
    "minimum": "MIN",
    "average": "AVG",
    "mean": "AVG",
    "total": "SUM",
    "sum": "SUM"
}


# ---------- OPERATORS ---------- #

OPERATORS = {
    "greater than": ">",
    "less than": "<",
    "equal to": "=",
    "equals": "="
}


# ---------- DETECTORS ---------- #

def detect_action(text):
    for word in ACTIONS:
        if word in text:
            return ACTIONS[word]
    return "SELECT"


def detect_aggregation(text):

    for word, func in AGGREGATIONS.items():
        if word in text:
            return func

    return None


def extract_number(text):
    match = re.search(r'\d+', text)
    return match.group() if match else None


def detect_columns(text, metadata):

    detected = []

    for col in metadata["column_to_table"]:
        normalized = col.replace("_", " ")

        if normalized in text or col in text:
            detected.append(col)

    return detected if detected else ["*"]


def detect_tables(columns, metadata):

    tables = set()

    if columns == ["*"]:
        return []

    for col in columns:
        table = metadata["column_to_table"].get(col)

        if table:
            tables.add(table)

    return list(tables)


def detect_condition(text, metadata):

    for phrase in OPERATORS:

        if phrase in text:

            operator = OPERATORS[phrase]
            value = extract_number(text)

            for col in metadata["column_to_table"]:
                if col in text:
                    return (col, operator, value)

    return None


# ---------- MAIN PARSER ---------- #

def parse_query(text, metadata):

    text = text.lower()

    action = detect_action(text)
    aggregation = detect_aggregation(text)
    columns = detect_columns(text, metadata)
    tables = detect_tables(columns, metadata)
    condition = detect_condition(text, metadata)

    return {
        "action": action,
        "aggregation": aggregation,
        "columns": columns,
        "tables": tables,
        "condition": condition
    }
