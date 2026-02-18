def build_metadata(schema):

    column_to_table = {}
    table_columns = {}
    relationships = []

    for table, columns in schema.items():

        table_columns[table] = columns

        for col in columns:
            column_to_table[col.lower()] = table

            # -------- AUTO FOREIGN KEY DETECTION -------- #
            if col.endswith("_id"):

                parent_table = col[:-3] + "s"  # user_id -> users

                if parent_table in schema:
                    relationships.append(
                        (table, col, parent_table, "id")
                    )

    return {
        "column_to_table": column_to_table,
        "table_columns": table_columns,
        "relationships": relationships
    }
