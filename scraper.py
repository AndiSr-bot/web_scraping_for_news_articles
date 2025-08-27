import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.detik.com/search/searchall"
HEADERS = {"User-Agent": "Mozilla/5.0"}

def scrape_detik(query, page=1):
    results = []
    error_message = None

    if page > 3:  
        return results, "Maximum page reached (3)"

    params = {"query": query, "page": page}
    try:
        r = requests.get(BASE_URL, headers=HEADERS, params=params, timeout=10)
        r.raise_for_status()
    except requests.RequestException as e:
        print(f"[ERROR] Failed to fetch page {page}: {e}")
        error_message = f"[ERROR] Failed to fetch page {page}: {e}"
        return results, error_message

    soup = BeautifulSoup(r.text, "html.parser")

    articles = soup.find_all("article")
    if not articles:
        return results, "No articles found on page"

    for art in articles:
        try:
            
            title_tag = art.find("h3")
            title = title_tag.get_text(strip=True) if title_tag else None
            link = title_tag.find("a")["href"] if title_tag and title_tag.find("a") else None

            
            if not title or not link:
                continue

            
            img_tag = art.find("img")
            img_link = img_tag["src"] if img_tag else None

            
            time_tag = art.find("div", class_="media__date")
            pub_time = time_tag.get_text(strip=True) if time_tag else "Unknown"

            body_text = None
            try:
                art_req = requests.get(link, headers=HEADERS, timeout=10)
                art_req.raise_for_status()
                art_soup = BeautifulSoup(art_req.text, "html.parser")

                
                body = art_soup.find("div", class_="detail__body-text")
                body_text = body.get_text(" ", strip=True) if body else "No body text available"

            except Exception as e:
                print(f"[WARN] Could not scrape article detail: {e}")
                error_message = f"[WARN] Could not scrape article detail: {e}"
                return results, error_message

            results.append({
                "title": title,
                "link": link,
                "image": img_link or None,
                "body": body_text or "No body text available",
                "published_at": pub_time or "Unknown"
            })

        except Exception as e:
            print(f"[WARN] Skipped an article due to error: {e}")
            error_message = f"[WARN] Skipped an article due to error: {e}"
            continue

    return results, error_message
