import httpx

from .lang_object import French, German, Latin


def combine_payload(deckName: str, word: French | German | Latin):
    # 标准 Anki Connect 载荷
    payload = {
        "action": "addNote",  # 操作
        "version": 6,  # 版本号
        "params": {
            "note": {
                "deckName": deckName,  # 卡组名
                "modelName": word.modelName,  # 模板名
                "fields": word.field,  # 字段
                "options": {
                    "allowDuplicate": False,  # 是否允许重复卡片
                    "duplicateScope": "deck",
                },
                # "tags": ["自动化"],
            }
        },
    }
    return payload


def push_remote(website: str, headers, payload) -> bool:
    with httpx.Client(
        base_url=website, headers=headers, timeout=5.0, follow_redirects=True
    ) as client:
        try:
            resp = client.post(website, json=payload)  # 向 Anki Connect 推送卡片
            data = resp.json()  # 获取返回的 JSON 值
            if data.get("error"):
                if data["error"] == "cannot create note because it is a duplicate":
                    deck = payload["params"]["note"]["deckName"]
                    lemma = payload["params"]["note"]["fields"]["Lemma"].split("[sound:")[0].strip()
                    find_payload = {
                        "action": "findNotes",
                        "version": 6,
                        "params": {"query": f'deck:"{deck}" "Lemma:{lemma}"'},
                    }
                    find_resp = client.post(website, json=find_payload).json()
                    note_ids = find_resp.get("result", [])
                    if note_ids:
                        update_payload = {
                            "action": "updateNoteFields",
                            "version": 6,
                            "params": {
                                "note": {
                                    "id": note_ids[0],
                                    "fields": payload["params"]["note"]["fields"],
                                }
                            },
                        }
                        up_resp = client.post(website, json=update_payload).json()
                        if not up_resp.get("error"):
                            print(f"推送成功喵！已更新重复卡片 ID: {note_ids[0]}")
                            return True
                print(f"推送失败，Anki 报错: {data['error']}")
                return False
            print(f"推送成功喵！新建卡片 ID: {data.get('result')}")
            return True
        except httpx.ConnectError:
            print("推送失败：未检测到 Anki。")
            return False
        except Exception as e:
            print(f"推送异常：{e}")
            return False
