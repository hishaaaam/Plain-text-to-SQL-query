def find_join(tables, metadata):

    relationships = metadata["relationships"]

    for t1 in tables:
        for t2 in tables:

            if t1 == t2:
                continue

            for rel in relationships:

                child, fk, parent, pk = rel

                if child == t1 and parent == t2:
                    return f"{child}.{fk} = {parent}.{pk}"

                if child == t2 and parent == t1:
                    return f"{child}.{fk} = {parent}.{pk}"

    return None


def build_sql(parsed, metadata):

    action = parsed["action"]
    aggregation = parsed.get("aggregation")
    columns = parsed["columns"]
    tables = parsed["tables"]
    condition = parsed["condition"]

    if not tables:
        return "⚠️ Could not detect table."

    # ---------- COLUMN STRING ---------- #

    if aggregation and columns != ["*"]:
        col_string = f"{aggregation}({columns[0]})"
    else:
        col_string = ", ".join(columns)

    # ---------- SINGLE TABLE ---------- #

    if len(tables) == 1:

        table = tables[0]

        if action == "COUNT":
            query = f"SELECT COUNT(*) FROM {table}"
        else:
            query = f"SELECT {col_string} FROM {table}"

    # ---------- MULTI TABLE ---------- #

    else:

        join_condition = find_join(tables, metadata)

        if not join_condition:
            return "⚠️ No relationship found between tables."

        query = f"""
SELECT {col_string}
FROM {tables[0]}
JOIN {tables[1]}
ON {join_condition}
""".strip()

    # ---------- WHERE ---------- #

    if condition:
        column, operator, value = condition
        query += f" WHERE {column} {operator} {value}"

    return query + ";"
