import requests
import time
import pandas as pd
import os
from bs4 import BeautifulSoup

API_URL = "https://graphql.anilist.co"

QUERY = """
query ($page: Int) {
  Page(page: $page, perPage: 50) {
    media(type: MANGA, sort: POPULARITY_DESC) {
      id
      title {
        romaji
      }
      averageScore
      chapters
      volumes
      startDate {
        year
      }
    }
  }
}
"""

def crawl_anilist(pages = 25):
    records = []

    for page in range(1, pages+1):
        r = requests.post(
        "https://graphql.anilist.co",

        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0"
        },

        json={
            "query": QUERY,
            "variables": {"page": page}
        },

        timeout=15
    )

        print("PAGE", page, r.status_code)

        if r.status_code != 200:
            print("HTTP ERROR:", r.text)
            time.sleep(3)
            continue

        try:
            payload = r.json()

        except Exception as e:
            print("JSON ERROR:", e)
            continue

        if payload.get("data") is None:
            print("API ERROR on page", page, payload.get("errors"))
            time.sleep(2)
            continue

        media = payload["data"]["Page"]["media"]
        if not media:
            print("NO MEDIA on page", page)
            break

        for m in media:
            records.append({
                "anilist_id": m["id"],
                "title": m["title"]["romaji"],
                "score": m["averageScore"] / 10 if m["averageScore"] else None,
                "chapters": m["chapters"],
                "volumes": m["volumes"],
                "publication_year": m["startDate"]["year"]
            })

        time.sleep(2)
    
    return records

anilist_records = crawl_anilist(pages=25)
df = pd.DataFrame(anilist_records)

print(len(df))

df=df.rename(columns={"anilist_id": "ID"})
df=df[["ID", "title", "score", "chapters", "volumes", "publication_year"]]
df=df.fillna("")
df.to_csv("tableB.csv", index=False, encoding="utf-8")

print("tableB.csv successfully created!")

os.makedirs("html/anilist", exist_ok=True)

def crawl_anilist_html(ids):
    headers = {"User-Agent": "Mozilla/5.0"}

    for manga_id in ids:
        url = f"https://anilist.co/manga/{manga_id}"
        path = f"html/anilist/{manga_id}.html"

        if os.path.exists(path):
            continue

        try:
            r = requests.get(url, headers=headers, timeout=15)
            print("FETCH:", url, r.status_code)

            if r.status_code == 200:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(r.text)
                print("SAVED:", path)

        except Exception as e:
            print("ERROR:", manga_id, e)

        time.sleep(2)

crawl_anilist_html(df["ID"].tolist())

print("AniList HTML files:", len(os.listdir("html/anilist")))