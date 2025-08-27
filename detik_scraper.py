import requests
from bs4 import BeautifulSoup
import time

BASE_URL = "https://www.detik.com/search/searchall"
HEADERS = {"User-Agent": "Mozilla/5.0"}

def scrape_detik(query, max_pages=3):
    results = []

    for page in range(1, max_pages + 1):
        params = {"query": query, "page": page}
        try:
            r = requests.get(BASE_URL, headers=HEADERS, params=params, timeout=10)
            r.raise_for_status()
        except requests.RequestException as e:
            print(f"[ERROR] Failed to fetch page {page}: {e}")
            continue

        soup = BeautifulSoup(r.text, "html.parser")

        articles = soup.find_all("article")
        if not articles:
            print(f"[INFO] No articles found on page {page}")
            break

        for art in articles:
            try:
                category_tag = art.find("h2")
                category = category_tag.get_text(strip=True) if category_tag else None

                title_tag = art.find("h3")
                title = title_tag.get_text(strip=True) if title_tag else None

                link_tag = art.find("h3")
                link = link_tag.find("a")["href"] if link_tag and link_tag.find("a") else None

                img_tag = art.find("img")
                img_link = img_tag["src"] if img_tag else None

                time_tag = art.find("div", class_="media__date")
                pub_time = time_tag.get_text(strip=True) if time_tag else None
                body_text = None

                if link:
                    try:
                        art_req = requests.get(link, headers=HEADERS, timeout=10)
                        art_req.raise_for_status()
                        art_soup = BeautifulSoup(art_req.text, "html.parser")

                        body = art_soup.find("div", class_="detail__body-text")
                        body_text = body.get_text(" ", strip=True) if body else None


                    except Exception as e:
                        print(f"[WARN] Could not scrape article: {e}")

                results.append({
                    "category": category or "No category",
                    "title": title or "No title",
                    "link": link or None,
                    "image": img_link or None,
                    "body": body_text or "No body text available",
                    "published_at": pub_time or "Unknown"
                })

            except Exception as e:
                print(f"[WARN] Skipped an article due to error: {e}")

        time.sleep(1)

    return results


if __name__ == "__main__":
    query = input("Masukkan kata kunci pencarian: ")
    data = scrape_detik(query)

    for idx, item in enumerate(data, start=1):
        print("="*60)
        print(f"{idx}. {item['category']}")
        print(f"Title               : {item['title']}")
        print(f"Link                : {item['link']}")
        print(f"Image link          : {item['image']}")
        print(f"Publication time    : {item['published_at']}")
        
        body_preview = item['body'][:200] + "..." if item['body'] else "No body text available"
        print(f"Body text           : {body_preview}\n")
