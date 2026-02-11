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

    main_title_tag = soup.find("span", itemprop="name")
    main_title = main_title_tag.text.strip() if main_title_tag else None

    english_title = None

    info_blocks = soup.find_all("div", class_="spaceit_pad")
    for div in info_blocks:
        label = div.find("span", class_="dark_text")
        if not label:
            continue

        label_text = label.text.strip()
        if "English:" in label_text:
            english_title = div.text.replace("English:", "").strip()
            break  

    
        if not english_title:
            english_title = main_title
    
    score_tag = soup.find("div", class_="score-label")
    score = float(score_tag.text.strip()) if score_tag else None

    chapters = volumes = year = None

    info = soup.find_all("div", class_="spaceit_pad")

    for div in info:
        text = div.text.strip()

        if text.startswith("Chapters:"):
            value = text.replace("Chapters:", "").strip()
            if value.isdigit():
                chapters = float(value)

        elif text.startswith("Volumes:"):
            value = text.replace("Volumes:", "").strip()
            if value.isdigit():
                volumes = float(value)

        elif text.startswith("Published:"):
            match = re.search(r"\d{4}", text)
            if match:
                year = match.group()

    return {
        "manga_id": int(manga_id),
        "title": english_title,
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
print(len(df))

df = df.rename(columns={"manga_id": "ID"})
df = df[["ID", "title", "score", "chapters", "volumes", "publication_year"]]
df= df.fillna("")
df.to_csv("tableA.csv", index=False, encoding="utf-8")

print("tableA.csv successfully created!")


