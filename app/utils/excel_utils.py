def excel_cell(row_idx: int, col_idx: int):
    col_letter = ""
    col_idx += 1

    while col_idx:
        col_idx, rem = divmod(col_idx - 1, 26)
        col_letter = chr(65 + rem) + col_letter

    return f"{col_letter}{row_idx + 1}"
