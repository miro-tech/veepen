import os
import requests
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse

GIST_ID = os.environ["GIST_ID"]
GIST_TOKEN = os.environ["GIST_TOKEN"]
GIST_FILENAME = "vless_links.txt"


def modify_vless(uri):
    parsed = urlparse(uri)

    params = parse_qs(parsed.query, keep_blank_values=True)

    params["allowInsecure"] = ["1"]
    params["fp"] = ["hellorandomized"]

    new_query = urlencode(params, doseq=True)

    return urlunparse(parsed._replace(query=new_query))


def fetch_configs():
    headers = {
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
    }

    targets = [
        "https://barcloud.online",
        "https://cloude.fun"
    ]

    links = []

    for base_url in targets:
        try:
            r = requests.get(
                f"{base_url}/api/v2/vless/regions",
                headers=headers,
                timeout=10,
            )

            if r.status_code != 200:
                print(base_url, r.status_code)
                continue

            for region in r.json().get("regions", []):

                uri = region.get("default_config_uri")

                if not uri:
                    continue

                uri = modify_vless(uri.split("#")[0])

                name = f"[{region.get('country_code')}] {region.get('name')}"

                links.append(f"{uri}#{name}")

        except Exception as e:
            print(base_url, e)

    return sorted(set(links))


def upload_to_gist(text):

    headers = {
        "Authorization": f"Bearer {GIST_TOKEN}",
        "Accept": "application/vnd.github+json",
    }

    data = {
        "files": {
            GIST_FILENAME: {
                "content": text
            }
        }
    }

    r = requests.patch(
        f"https://api.github.com/gists/{GIST_ID}",
        headers=headers,
        json=data,
    )

    r.raise_for_status()

    print("Gist updated.")


def main():

    configs = fetch_configs()

    if not configs:
        raise SystemExit("No configs")

    text = "\n".join(configs)

    with open(GIST_FILENAME, "w", encoding="utf-8") as f:
        f.write(text)

    upload_to_gist(text)


if __name__ == "__main__":
    main()
