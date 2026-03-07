import pandas as pd
import re
from rapidfuzz import fuzz

def normalize_title(title):
    title = re.sub(r"[^a-zA-Z0-9\s]", "", title)
    title = re.sub(r'\b(the|a|an)\b', '', title)
    title = ' '.join(title.split())
    return title.lower()

def match_titles(df_a, df_b,threshold=99):
    df_a["normalized_title"] = df_a["title"].apply(normalize_title)
    df_b["normalized_title"] = df_b["title"].apply(normalize_title)

    matched_records = []
    pair_id = 0

    for idx_a, row_a in df_a.iterrows():
      for idx_b, row_b in df_b.iterrows():
        score = fuzz.ratio(row_a["normalized_title"], row_b["normalized_title"])
        if score >= threshold:
            matched_records.append((pair_id, row_a["title"], row_b["title"], row_a["score"], row_b["score"]))
            pair_id += 1
            break

    return matched_records

df_a = pd.read_csv("tableA.csv")
df_b = pd.read_csv("tableB.csv")

records = match_titles(df_a, df_b)
print(f"Total matched records: {len(records)}")

df_matched = pd.DataFrame(records, columns = ["ID", "ltable_title", "rtable_title", "ltable_score", "rtable_score"])
df_matched.to_csv("tableC.csv", index=False, encoding="utf-8")
print("Matching completed. Results saved to tableC.csv")



