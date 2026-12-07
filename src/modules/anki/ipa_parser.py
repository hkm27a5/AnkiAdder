import traceback

import httpx
from bs4 import BeautifulSoup

# 某些网站（如维基媒体）要求爬虫不要伪装成正常浏览器，因此需要一个自定义用户代理请求头
customized_headers = {
    "User-Agent": "AnkiCardAdder/1.0 (mailto:charlesvongaulle@gmail.com)"
}


# 请求函数
def get_content(website: str, headers, lemma: str) -> httpx.Response | None:
    # 三次重试机制
    for attempt in range(3):
        try:
            # 打开一个 Client 上下文，以便并发提出请求
            with httpx.Client(
                base_url=website, headers=headers, timeout=15.0, follow_redirects=True
            ) as client:
                # 由于 httpx 会自动加斜杠，为了避免稀奇古怪的 bug，最好使用组合字符串
                resp = client.get(f"/wiki/{lemma}")
                return resp
        except (httpx.TimeoutException, httpx.RequestError):
            if attempt < 2:
                continue
            return httpx.Response(
                status_code=408,
                request=httpx.Request(method="GET", url=f"{website}/wiki/{lemma}"),
            )


def ipa_getter(srccode: str, lang: str) -> list[str] | None:
    # 全局语言映射表
    lang_map = {
        "fr": "French",
        "de": "German",
    }
    target_lang = lang_map[lang]  # 通过语言代码提取目标语言
    soup = BeautifulSoup(
        markup=srccode, features="html.parser"
    )  # 使用 BeautifulSoup 清洗 HTML 源码
    lang_header = soup.find(id=target_lang)  # 寻找对应语言区块标题
    if not lang_header:
        raise ValueError(
            f"页面无{target_lang}区块。"
        )  # 如果找不到对应语言区块，则抛出异常
    ipa_li = None
    # 遍历标题后方的所有标签，寻找拥有 "IPA" 类名的 <span>
    for span in lang_header.find_all_next(name="span", class_="IPA"):
        prev_h2 = span.find_previous("h2")  # 从找到的标签前向遍历，反向寻找其标题
        # 如果标题不是对应语言区块，说明本页面没有该语言区块的音标，直接跳出遍历
        if prev_h2 and (
            prev_h2.get("id") != target_lang and target_lang not in prev_h2.get_text()
        ):
            break
        ipa_li = span.find_parent("li")  # 寻找其上层无序列表项
        if ipa_li:
            break  # 查找成功即跳出
    if not ipa_li:
        print("所有域名均查找失败！")
        user_choice = input("是否返回空值？(y/N)").strip().upper()
        ipa_list = [] if user_choice == "Y" else None
        if ipa_list is None:
            print(traceback.format_exc())
            raise ValueError(
                "完蛋了喵。"
            )  # 手动抛出异常，避免无音标且用户不想手动输入的情况下继续执行程序
        else:
            return ipa_list  # 直接返回
    ipa_list = [
        span.get_text(strip=True) for span in ipa_li.find_all("span", class_="IPA")
    ]  # 寻找无序列表项下的所有音标
    return ipa_list
