import os
import pandas as pd
import re

try:
    from src import config
except ModuleNotFoundError:
    import config


def extract_metadata_from_block(page_block):
    """
    Intelligently parses the frontmatter block by matching line characteristics.
    """
    # CRITICAL FIX: Strip the invisible Byte Order Mark (\ufeff) and other whitespace
    page_block = page_block.replace('\ufeff', '').strip()

    # Remove empty lines so we only process lines with actual text
    lines = [l.strip() for l in page_block.split('\n') if l.strip()]

    meta = {
        "Page_Number": "", "Date": "", "House_ID": "",
        "Researcher": "", "Side_ID": "", "Main_ID": "",
        "Pinyin": "", "Chinese_Char": "", "Text": ""
    }

    unmatched_lines = lines.copy()

    # 1. Page Number (Starts with G-)
    if unmatched_lines and unmatched_lines[0].startswith('G-'):
        meta["Page_Number"] = unmatched_lines.pop(0)

    # 2. Date (Matches ##-##-##)
    if unmatched_lines and re.search(r'\d{1,2}-\d{1,2}-\d{2,4}', unmatched_lines[0]):
        meta["Date"] = unmatched_lines.pop(0)

    # 3. House ID (Contains 'Hse')
    if unmatched_lines and re.search(r'(?i)hse', unmatched_lines[0]):
        meta["House_ID"] = unmatched_lines.pop(0)

    # 4. Researcher (2-3 Uppercase Letters like MC)
    if unmatched_lines and re.match(r'^[A-Z]{2,3}$', unmatched_lines[0]):
        meta["Researcher"] = unmatched_lines.pop(0)

    # 5. ID Numbers (Side vs Main IDs)
    number_lines = []
    # Match lines that only contain digits, commas, spaces, or ampersands
    while unmatched_lines and re.match(r'^[\d,\s&]+$', unmatched_lines[0]):
        number_lines.append(unmatched_lines.pop(0))

    if len(number_lines) >= 2:
        meta["Side_ID"] = number_lines[0]
        meta["Main_ID"] = number_lines[1]
    elif len(number_lines) == 1:
        meta["Main_ID"] = number_lines[0]

    # 6. Pinyin vs Chinese vs Text
    chinese_line_idx = -1
    for i, l in enumerate(unmatched_lines):
        if re.search(r'[\u4e00-\u9fff]', l):  # Matches any Chinese Character
            chinese_line_idx = i
            break

    if chinese_line_idx != -1:
        # Pinyin is everything before the Chinese characters
        if chinese_line_idx > 0:
            meta["Pinyin"] = " ".join(unmatched_lines[:chinese_line_idx])

        meta["Chinese_Char"] = unmatched_lines[chinese_line_idx]

        # Text is everything after the Chinese characters
        meta["Text"] = "\n".join(unmatched_lines[chinese_line_idx+1:])
    else:
        # Fallback: if no Chinese characters, check if the first remaining line is Pinyin
        # (Assuming Pinyin lists don't have colons or periods, unlike main text)
        if unmatched_lines and not re.search(r'[:.]', unmatched_lines[0]):
            meta["Pinyin"] = unmatched_lines.pop(0)

        meta["Text"] = "\n".join(unmatched_lines)

    return meta


def compile_structured_database(pile_number="10"):
    """
    Parses human-validated text files using a streaming buffer.
    Aggregates multi-page sessions across DIFFERENT files until an 
    [End of Index] marker is hit.
    """
    print("[INGESTION] Compiling Structured Database from Proofread Files...")
    os.makedirs(config.RESULTS_DIR, exist_ok=True)

    database_rows = []
    global_index_counter = 1

    # The Streaming Buffer
    current_pages, current_dates, current_houses, current_researchers = [], [], [], []
    current_sides, current_mains, current_pinyin, current_chinese, current_text = [], [], [], [], []
    current_files = []

    def clean_join(items):
        flat_list = [i.strip()
                     for sublist in items for i in sublist.split(',')]
        return ", ".join(sorted(list(set(filter(None, flat_list)))))

    for filename in sorted(os.listdir(config.PROOFREAD_DIR)):
        if not filename.endswith(".txt"):
            continue

        filepath = os.path.join(config.PROOFREAD_DIR, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            # Strip BOM globally from the file just to be extra safe
            content = f.read().replace('\ufeff', '')

        parts = content.split("[End of Index]")

        for i, part in enumerate(parts):
            if part.strip():
                page_blocks = re.split(r'\n(?=G-\d+)', "\n" + part.strip())
                page_blocks = [b for b in page_blocks if b.strip()]

                for block in page_blocks:
                    data = extract_metadata_from_block(block)

                    current_files.append(filename.replace(
                        "_proofread.txt", ".jpg").replace(".txt", ".jpg"))

                    if data["Page_Number"]:
                        current_pages.append(data["Page_Number"])
                    if data["Date"]:
                        current_dates.append(data["Date"])
                    if data["House_ID"]:
                        current_houses.append(data["House_ID"])
                    if data["Researcher"]:
                        current_researchers.append(data["Researcher"])
                    if data["Side_ID"]:
                        current_sides.append(data["Side_ID"])
                    if data["Main_ID"]:
                        current_mains.append(data["Main_ID"])
                    if data["Pinyin"]:
                        current_pinyin.append(data["Pinyin"])
                    if data["Chinese_Char"]:
                        current_chinese.append(data["Chinese_Char"])
                    if data["Text"]:
                        current_text.append(data["Text"])

            if i < len(parts) - 1:
                if current_pages:
                    row = {
                        "Index": global_index_counter,
                        "Pile": pile_number,
                        "File": ", ".join(list(dict.fromkeys(current_files))),
                        "Page_Number": ", ".join(current_pages),
                        "Date": current_dates[0] if current_dates else "",
                        "House_ID": clean_join(current_houses),
                        "Researcher": clean_join(current_researchers),
                        "Side_People_ID": clean_join(current_sides),
                        "Main_People_ID": clean_join(current_mains),
                        "Pinyin": clean_join(current_pinyin),
                        "Chinese_Character": clean_join(current_chinese),
                        "Text": "\n\n".join(current_text)
                    }
                    database_rows.append(row)
                    global_index_counter += 1

                    current_pages, current_dates, current_houses, current_researchers = [], [], [], []
                    current_sides, current_mains, current_pinyin, current_chinese, current_text = [], [], [], [], []
                    current_files = []

    if current_pages:
        row = {
            "Index": global_index_counter,
            "Pile": pile_number,
            "File": ", ".join(list(dict.fromkeys(current_files))),
            "Page_Number": ", ".join(current_pages),
            "Date": current_dates[0] if current_dates else "",
            "House_ID": clean_join(current_houses),
            "Researcher": clean_join(current_researchers),
            "Side_People_ID": clean_join(current_sides),
            "Main_People_ID": clean_join(current_mains),
            "Pinyin": clean_join(current_pinyin),
            "Chinese_Character": clean_join(current_chinese),
            "Text": "\n\n".join(current_text)
        }
        database_rows.append(row)

    df = pd.DataFrame(database_rows)
    output_path = os.path.join(config.RESULTS_DIR, "structured_database.xlsx")
    df.to_excel(output_path, index=False)
    print(f"[SUCCESS] Compiled {len(df)} structured indexes.")
    print(f"[SUCCESS] Database exported to {output_path}")


if __name__ == "__main__":
    compile_structured_database()
