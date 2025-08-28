import requests
from bs4 import BeautifulSoup
import pandas as pd
from urllib.parse import urljoin

# ---- CONFIG ----
SHOP_URL = "https://www.facebook.com//"  # replace with your Shopify store URL
OUTPUT_FILE = "shopify_image_sizes_curebay.csv"

def get_images_from_page(url):
    try:
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")
        images = []

        for img in soup.find_all("img"):
            src = img.get("src") or img.get("data-src") or img.get("data-srcset")
            if not src:
                continue

            src = urljoin(url, src.split()[0])  # handle relative URLs
            width = img.get("width")
            height = img.get("height")

            images.append({
                "Page URL": url,
                "Image URL": src,
                "Width": width if width else "Not specified",
                "Height": height if height else "Not specified"
            })
        return images
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return []

def crawl_shop(start_url, limit=10):
    pages = [start_url]
    visited = set()
    all_images = []

    while pages and len(visited) < limit:
        url = pages.pop(0)
        if url in visited:
            continue
        visited.add(url)

        print(f"Scanning: {url}")
        images = get_images_from_page(url)
        all_images.extend(images)

        # find other links on the page
        try:
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.text, "html.parser")
            for a in soup.find_all("a", href=True):
                link = urljoin(url, a["href"])
                if SHOP_URL in link and link not in visited and len(pages) < limit:
                    pages.append(link)
        except:
            pass

    return all_images

if __name__ == "__main__":
    data = crawl_shop(SHOP_URL, limit=50)  # limit = number of pages to scan
    df = pd.DataFrame(data)
    df.to_csv(OUTPUT_FILE, index=False)
    print(f"✅ Done! Image sizes saved in {OUTPUT_FILE}")
