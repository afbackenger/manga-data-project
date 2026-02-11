import requests
import time
import os
import re
import pandas as pd
from bs4 import BeautifulSoup
import urllib3

headers = {"User-Agent": "Mozilla/5.0"}
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Find Urls
def collect_mal_urls(pages=25):
    urls = set()
    for p in range(pages):
        url = f"https://myanimelist.net/topmanga.php?limit={p*50}"
        r = requests.get(url, headers=headers)
        soup = BeautifulSoup(r.text, "html.parser")

        for a in soup.select("a.hoverinfo_trigger"):
            if "/manga/" in a["href"]:
                urls.add(a["href"])

        time.sleep(1)
    return list(urls)

mal_urls = collect_mal_urls()

print(f"Collected {len(mal_urls)} URLs.")

# HTML Crawler
os.makedirs("html/mal", exist_ok=True)

def crawl_mal_pages(urls):
    for url in urls:
        manga_id = url.split("/manga/")[1].split("/")[0]
        path = f"html/mal/{manga_id}.html"

        if os.path.exists(path):
            continue

        try:
            r = requests.get(url, headers=headers, verify=False, timeout=10)
            print("FETCH:", url, r.status_code)

            if r.status_code == 200:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(r.text)
                print("SAVED:", path)

        except Exception as e:
            print("ERROR:", url, e)

        time.sleep(2)

#crawl_mal_pages(mal_urls)
print("FILES:", len(os.listdir("html/mal")))

# Extract Data
def safe_text(tag):
    return tag.text.strip() if tag else None

def parse_mal(html, manga_id):
    soup = BeautifulSoup(html, "html.parser")

    title = safe_text(soup.find("h1"))
    
    score_tag = soup.find("div", class_="score-label")
    score = float(score_tag.text.strip()) if score_tag else None

    chapters = volumes = year = None

    for div in soup.select("div.information"):
        text = div.text.lower()

        if "chapters:" in text:
            span = div.find("span")
            chapters = span.text.strip() if span else None

        elif "volumes:" in text:
            span = div.find("span")
            volumes = span.text.strip() if span else None

        elif "published:" in text:
            m = re.search(r"\d{4}", div.text)
            year = int(m.group()) if m else None

    return {
        "manga_id": manga_id,
        "title": title,
        "score": score,
        "chapters": chapters,
        "volumes": volumes,
        "publication_year": year
    }

records = []


for file in os.listdir("html/mal"):
    manga_id = file.replace(".html", "")
    with open(f"html/mal/{file}", encoding="utf-8") as f:
        html = f.read()

    try:
        record = parse_mal(html, manga_id)
        records.append(record)
    except Exception as e:
        print("PARSE FAILED:", manga_id, e)

print("Total records:", len(records))
print("Missing titles:", sum(1 for r in records if r["title"] is None))

df = pd.DataFrame(records)
print(df.size)

df = df.rename(columns={"manga_id": "ID"})
df = df[["ID", "title", "score", "chapters", "volumes", "publication_year"]]
df= df.fillna("")
df.to_csv("tableA.csv", index=False, encoding="utf-8")

print("tableA.csv successfully created!")


