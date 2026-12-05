import httpx
from bs4 import BeautifulSoup as BS

# 某些网站（如维基媒体）要求爬虫不要伪装成正常浏览器，因此需要一个自定义用户代理请求头
customized_headers = {
    "User-Agent": "AnkiCardAdder/1.0 (mailto:charlesvongaulle@gmail.com)"
}


def fetch_ipa(lemma: str):
    url = "https://en.wiktionary.org/w/api.php"
    params = {
        "action": "parse",
        "text": f"{{{{la-IPA|{lemma}}}}}",
        "contentmodel": "wikitext",
        "prop": "text",
        "format": "json",
    }

    resp = httpx.get(url, params=params, headers=customized_headers).json()
    content = resp["parse"]["text"]["*"]

    soup = BS(markup=content, features="html.parser")
    ipa_nodes = soup.find_all(class_="IPA")

    results = [node.get_text() for node in ipa_nodes]
    if not results:
        return ""
    clean_ipa = results[0].strip("[]/ ")
    return f"/{clean_ipa}/" if clean_ipa else ""


if __name__ == "__main__":
    lemma = input("请输入词头：")
    print(fetch_ipa(lemma))
