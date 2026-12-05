from pathlib import Path

import pytest

import modules.anki.markdown_parser as Parser
import modules.anki.ipa_parser as HTMLParser
import modules.anki as anki


class TestMDParser:
    def test_md_parser(self):
        test_md = """- $v.$ 这是一个动词
- $n.$ 这是一个名词
- *这是斜体字*""".strip()
        assert (
            Parser.md_parser(test_md)
            == """<ul>\n<li><anki-mathjax>v.</anki-mathjax> 这是一个动词</li>\n<li><anki-mathjax>n.</anki-mathjax> 这是一个名词</li>\n<li><em>这是斜体字</em></li>\n</ul>""".strip()
        )

    # --- 边缘条件与边界条件测试 ---
    def test_empty_input(self):
        assert Parser.md_parser("") == ""

    def test_plain_markdown_without_mathjax(self):
        text = "**粗体文本**与*斜体文本*"
        assert (
            Parser.md_parser(text)
            == "<p><strong>粗体文本</strong>与<em>斜体文本</em></p>"
        )

    def test_multiple_mathjax_on_same_line(self):
        text = "- $v.$ 动词 $vt.$ 及物动词"
        assert (
            Parser.md_parser(text)
            == "<ul>\n<li><anki-mathjax>v.</anki-mathjax> 动词 <anki-mathjax>vt.</anki-mathjax> 及物动词</li>\n</ul>"
        )

    def test_unmatched_dollar_sign(self):
        text = "价格为 $100 无闭合"
        assert Parser.md_parser(text) == "<p>价格为 $100 无闭合</p>"


class TestMDReader:
    def test_md_reader(self):
        file = Path.cwd() / "tests" / "sample.txt"
        assert Parser.md_reader("parler", file, modelName="Français variable") == [
            "parle, parlai, parlerai, parle, parlé",
            "<ul>\n<li><anki-mathjax>v.</anki-mathjax> 说（某种语言）</li>\n<li><anki-mathjax>v.</anki-mathjax> 讲话</li>\n</ul>",
        ]
        assert Parser.md_reader("finir", file, modelName="Français variable") == [
            "finis, finis, finirai, finisse, fini",
            "<ul>\n<li><anki-mathjax>v.</anki-mathjax> 终结</li>\n<li><anki-mathjax>v.</anki-mathjax> 完结</li>\n</ul>",
        ]
        assert Parser.md_reader("être", file, modelName="Français variable") == []

    # 对象入参测试（英梨梨的新型面向对象调用范式）
    def test_md_reader_with_language_objects(self):
        file = Path.cwd() / "tests" / "sample.txt"
        w_var = anki.French("parler")
        assert Parser.md_reader(obj=w_var, file=file) == [
            "parle, parlai, parlerai, parle, parlé",
            "<ul>\n<li><anki-mathjax>v.</anki-mathjax> 说（某种语言）</li>\n<li><anki-mathjax>v.</anki-mathjax> 讲话</li>\n</ul>",
        ]
        w_noun = anki.French("la lune")
        assert Parser.md_reader(obj=w_noun, file=file) == [
            "la, -s",
            "<ul>\n<li>月亮</li>\n</ul>",
        ]

    # deck_selector 独立单元测试
    def test_deck_selector_direct(self):
        w_var = anki.French("parler")
        content = "parle, parlai, parlerai, parle, parlé\n- 说话"
        res = Parser.deck_selector(w_var, content)
        assert res[0] == "parle, parlai, parlerai, parle, parlé"
        assert res[1] == "<ul>\n<li>说话</li>\n</ul>"

        w_inv = anki.French("beaucoup, inv")
        res_inv = Parser.deck_selector(w_inv, "- 很多")
        assert res_inv == ["<ul>\n<li>很多</li>\n</ul>"]

    # --- 边缘条件与边界条件测试 ---
    def test_last_entry_in_file_and_noun_format(self):
        # sample.txt 中 la lune 为末尾词条（无后续 # 标题），验证文件结尾匹配与名词带冠词提取
        file = Path.cwd() / "tests" / "sample.txt"
        assert Parser.md_reader("la lune", file, modelName="Français nouns") == [
            "la, -s",
            "<ul>\n<li>月亮</li>\n</ul>",
        ]

    def test_invariable_model_no_inflection_split(self, tmp_path):
        # 不可变词模型：首行不作为屈折形式分离，直接整体解析为释义
        test_file = tmp_path / "test_invar.md"
        test_file.write_text("# 正文\n# beaucoup\n- $adv.$ 很多\n", encoding="utf-8")
        result = Parser.md_reader(
            "beaucoup", test_file, modelName="Français invariable"
        )
        assert result == [
            "<ul>\n<li><anki-mathjax>adv.</anki-mathjax> 很多</li>\n</ul>"
        ]

    def test_expressions_model_no_inflection_split(self, tmp_path):
        # 短语表达模型：以 expressions 结尾同样不剥离屈折行
        test_file = tmp_path / "test_expr.md"
        test_file.write_text(
            "# 正文\n# se parler à soi-même\n- 自言自语\n", encoding="utf-8"
        )
        result = Parser.md_reader(
            "se parler à soi-même", test_file, modelName="Français expressions"
        )
        assert result == ["<ul>\n<li>自言自语</li>\n</ul>"]

    def test_missing_header_user_aborts(self, tmp_path, monkeypatch):
        # 未检测到正文标题时用户选择退出（抛出 IndexError）
        test_file = tmp_path / "no_header.md"
        test_file.write_text("# beaucoup\n- $adv.$ 很多\n", encoding="utf-8")
        monkeypatch.setattr("builtins.input", lambda _: "Y")
        with pytest.raises(IndexError, match="重新来喵！"):
            Parser.md_reader("beaucoup", test_file, modelName="Français invariable")

    def test_missing_header_user_continues(self, tmp_path, monkeypatch):
        # 未检测到正文标题时用户选择继续（回退到全文匹配）
        test_file = tmp_path / "no_header.md"
        test_file.write_text("# beaucoup\n- $adv.$ 很多\n", encoding="utf-8")
        monkeypatch.setattr("builtins.input", lambda _: "n")
        result = Parser.md_reader(
            "beaucoup", test_file, modelName="Français invariable"
        )
        assert result == [
            "<ul>\n<li><anki-mathjax>adv.</anki-mathjax> 很多</li>\n</ul>"
        ]

    def test_non_existent_file_raises_error(self, tmp_path):
        # 异常路径：文件不存在时抛出 FileNotFoundError
        missing_file = tmp_path / "missing.txt"
        with pytest.raises(FileNotFoundError):
            Parser.md_reader("parler", missing_file, modelName="Français variable")


class TestIPAGetter:
    # 1. 异常路径测试：目标语言不存在时抛出 ValueError
    def test_no_language_section_raises_value_error(self):
        srccode = '<h2 id="Spanish">Spanish</h2><li><span class="IPA">/ola/</span></li>'
        with pytest.raises(ValueError, match="页面无French区块。"):
            HTMLParser.ipa_getter(srccode, "fr")

    # 2. 交互降级路径测试：无音标时用户选择 Y（返回空列表）
    def test_no_ipa_span_user_accepts_empty(self, monkeypatch):
        srccode = (
            '<h2 id="French">French</h2><li><span class="other">no ipa</span></li>'
        )
        monkeypatch.setattr("builtins.input", lambda _: "Y")
        result = HTMLParser.ipa_getter(srccode, "fr")
        assert result == []

    # 3. 交互降级路径测试：无音标时用户拒绝（抛出异常）
    def test_no_ipa_span_user_rejects_raises(self, monkeypatch):
        srccode = (
            '<h2 id="French">French</h2><li><span class="other">no ipa</span></li>'
        )
        monkeypatch.setattr("builtins.input", lambda _: "N")
        with pytest.raises(ValueError, match="完蛋了喵。"):
            HTMLParser.ipa_getter(srccode, "fr")

    # 4. 基础正向测试：单音标
    def test_successful_single_ipa_french(self):
        srccode = '<h2 id="French">French</h2><li><span class="IPA">/bɔ̃ʒuʁ/</span></li>'
        result = HTMLParser.ipa_getter(srccode, "fr")
        assert result == ["/bɔ̃ʒuʁ/"]

    # 5. 正向测试：同属一个语种下的多个音标
    def test_successful_multiple_ipa_german(self):
        srccode = '<h2 id="German">German</h2><li><span class="IPA">/ˈhaloː/</span> <span class="IPA">/ˈhaːloː/</span></li>'
        result = HTMLParser.ipa_getter(srccode, "de")
        assert result == ["/ˈhaloː/", "/ˈhaːloː/"]

    # 6. 复杂结构测试：嵌套列表只抓取第一个有效 li 的全部音标
    def test_successful_with_nested_structure(self):
        srccode = """
        <div>
            <h2 id="French">French</h2>
            <ul>
                <li><span class="IPA">/ʁɛ̃/</span> (France)</li>
                <li><span class="IPA">/ʁã/</span> (Canada)</li>
            </ul>
        </div>
        """
        result = HTMLParser.ipa_getter(srccode, "fr")
        assert result == ["/ʁɛ̃/"]

    # 7. 边界隔离测试：防止跨越到下一个语种区块
    def test_stop_at_next_language_section(self, monkeypatch):
        srccode = """
        <h2 id="French">French</h2>
        <div>No pronunciation here</div>
        <h2 id="German">German</h2>
        <li><span class="IPA">/ˈhaloː/</span></li>
        """
        monkeypatch.setattr("builtins.input", lambda _: "Y")
        result = HTMLParser.ipa_getter(srccode, "fr")
        assert result == []


class TestAnki:
    # 1. 语法符号清洗测试（德语语法占位符与格位标记）
    def test_grammar_symbol_clean_german_basic(self):
        word = anki.German("vorstellen sich(D) etw., e")
        cleaned = anki.grammar_symbol_clean("vorstellen sich(D) etw.", word)
        assert cleaned == "vorstellen sich etwas"

    def test_grammar_symbol_clean_german_complex(self):
        word = anki.German("jmdm. etw.(A) geben, e")
        cleaned = anki.grammar_symbol_clean("jmdm. etw.(A) geben", word)
        assert cleaned == "jemandem etwas geben"

    def test_grammar_symbol_clean_german_all_symbols(self):
        word = anki.German("test, e")
        text = "jmd. jmds. jmdm. jmdn. etw. irgw. irgwann. irgwie."
        cleaned = anki.grammar_symbol_clean(text, word)
        assert (
            cleaned
            == "jemand jemandes jemandem jemanden etwas irgendwo irgendwann irgendwie"
        )

    # 2. 语法符号清洗测试（法语语法占位符）
    def test_grammar_symbol_clean_french(self):
        word = anki.French("parler à qn., e")
        cleaned = anki.grammar_symbol_clean("parler à qn.", word)
        assert cleaned == "parler à quelqu'un"

        word2 = anki.French("penser à qch., e")
        cleaned2 = anki.grammar_symbol_clean("penser à qch.", word2)
        assert cleaned2 == "penser à quelque chose"

        word3 = anki.French("aller qp. qf., e")
        cleaned3 = anki.grammar_symbol_clean("aller qp. qf.", word3)
        assert cleaned3 == "aller quelque part quelquefois"

    # 3. 语法符号清洗测试（边缘情况）
    def test_grammar_symbol_clean_no_symbols(self):
        word = anki.German("in der Nacht, e")
        assert anki.grammar_symbol_clean("in der Nacht", word) == "in der Nacht"

    def test_grammar_symbol_clean_empty(self):
        word = anki.German("test, e")
        assert anki.grammar_symbol_clean("", word) == ""

    # 4. 德语类测试（模型选择、冠词与竖线剥离、字段选择）
    def test_german_model_and_article_deletion(self):
        w_var = anki.German("der Apfel")
        assert w_var.modelName == "Deutsch variable"
        assert w_var.article_deletion() == "Apfel"

        w_sep = anki.German("ab|lehnen")
        assert w_sep.modelName == "Deutsch variable"
        assert w_sep.article_deletion() == "ablehnen"

        w_inv = anki.German("vielleicht, inv")
        assert w_inv.modelName == "Deutsch invariable"
        assert w_inv.lemma == "vielleicht"

        w_expr = anki.German("in der Nacht, e")
        assert w_expr.modelName == "Deutsch expressions"
        assert w_expr.lemma == "in der Nacht"

    def test_german_field_selector(self):
        w_expr = anki.German("in der Nacht, e")
        w_expr.field_selector()
        assert "IPA" not in w_expr.field
        assert "Inflection" not in w_expr.field
        assert "Lemma" in w_expr.field and "Meaning" in w_expr.field

        w_inv = anki.German("vielleicht, inv")
        w_inv.field_selector()
        assert "IPA" in w_inv.field
        assert "Inflection" not in w_inv.field

        w_var = anki.German("lesen")
        w_var.field_selector()
        assert "IPA" in w_var.field
        assert "Inflection" in w_var.field

    # 5. 法语类测试（模型选择、性别判断、字段选择）
    def test_french_model_and_gender(self):
        w_noun_m = anki.French("le livre")
        assert w_noun_m.modelName == "Français nouns"
        assert w_noun_m.gender == "m"
        assert w_noun_m.article_deletion() == "livre"

        w_noun_f = anki.French("la table")
        assert w_noun_f.modelName == "Français nouns"
        assert w_noun_f.gender == "f"
        assert w_noun_f.article_deletion() == "table"

        w_noun_elided = anki.French("l'eau")
        assert w_noun_elided.modelName == "Français nouns"
        assert w_noun_elided.gender == "undefined"
        assert w_noun_elided.article_deletion() == "eau"

        w_verb = anki.French("parler")
        assert w_verb.modelName == "Français variable"
        assert w_verb.gender == "NaN"

    # 6. 载荷组装与语言选择器测试
    def test_combine_payload_and_language_selector(self):
        w_de = anki.language_selector("de", "der Apfel")
        assert isinstance(w_de, anki.German)

        w_fr = anki.language_selector("fr", "parler")
        assert isinstance(w_fr, anki.French)

        assert anki.language_selector("es", "hablar") is None

        w_de.field_selector()
        payload = anki.combine_payload("语言学习::德语", w_de)
        assert payload["action"] == "addNote"
        assert payload["params"]["note"]["deckName"] == "语言学习::德语"
        assert payload["params"]["note"]["modelName"] == "Deutsch variable"
        assert payload["params"]["note"]["fields"]["Lemma"] == "der Apfel"

    # 7. 拉丁语类测试（模型自动判断、性别提取、字段裁切）
    def test_latin_model_and_gender(self):
        # 名词：从 la_meaning.md 屈折行 m, 提取出 m.
        w_m = anki.Latin("homō")
        assert w_m.modelName == "Latin nouns"
        assert w_m.gender == "m."

        # 名词：从 la_meaning.md 屈折行 f, 提取出 f.
        w_f = anki.Latin("urbs")
        assert w_f.modelName == "Latin nouns"
        assert w_f.gender == "f."

        # 不变词：以 , inv 结尾
        w_inv = anki.Latin("non, inv")
        assert w_inv.modelName == "Latin invariable"
        assert w_inv.lemma == "non"

        # 表达短语：以 , e 结尾
        w_expr = anki.Latin("in medias res, e")
        assert w_expr.modelName == "Latin expressions"
        assert w_expr.lemma == "in medias res"

        # 可变词类（形容词）：屈折行非性别
        w_var = anki.Latin("magnus")
        assert w_var.modelName == "Latin variable"
        assert w_var.gender == ""

    # 8. 拉丁语字段选择器测试
    def test_latin_field_selector(self):
        w_noun = anki.Latin("homō")
        w_noun.field_selector()
        assert "Gender" in w_noun.field
        assert "IPA" in w_noun.field
        assert "Inflection" in w_noun.field

        w_var = anki.Latin("magnus")
        w_var.field_selector()
        assert "Gender" not in w_var.field
        assert "IPA" in w_var.field
        assert "Inflection" in w_var.field

        w_inv = anki.Latin("non, inv")
        w_inv.field_selector()
        assert "Gender" not in w_inv.field
        assert "Inflection" not in w_inv.field
        assert "IPA" in w_inv.field

        w_expr = anki.Latin("in medias res, e")
        w_expr.field_selector()
        assert "Gender" not in w_expr.field
        assert "IPA" not in w_expr.field
        assert "Inflection" not in w_expr.field

    # 9. 拉丁语载荷组装与语言选择器测试
    def test_latin_combine_payload_and_language_selector(self):
        w_la = anki.language_selector("la", "homō")
        assert isinstance(w_la, anki.Latin)

        w_la.field_selector()
        payload = anki.combine_payload("语言学习::拉丁语", w_la)
        assert payload["action"] == "addNote"
        assert payload["params"]["note"]["deckName"] == "语言学习::拉丁语"
        assert payload["params"]["note"]["modelName"] == "Latin nouns"
        assert payload["params"]["note"]["fields"]["Lemma"] == "homō"
        assert payload["params"]["note"]["fields"]["Gender"] == "m."

    # 10. 推送模块状态码与异常处理测试
    def test_push_remote_scenarios(self, monkeypatch):
        import httpx

        # 成功响应
        class MockClientSuccess:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                pass
            def post(self, *args, **kwargs):
                class MockResp:
                    def json(self):
                        return {"result": 1234567890, "error": None}
                return MockResp()

        monkeypatch.setattr(httpx, "Client", lambda **kwargs: MockClientSuccess())
        assert anki.push_remote("http://localhost:8765", {}, {}) is True

        # Anki 报错响应
        class MockClientAnkiError:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                pass
            def post(self, *args, **kwargs):
                class MockResp:
                    def json(self):
                        return {"result": None, "error": "deck was not found"}
                return MockResp()

        monkeypatch.setattr(httpx, "Client", lambda **kwargs: MockClientAnkiError())
        assert anki.push_remote("http://localhost:8765", {}, {}) is False

        # 连接失败异常
        class MockClientConnectError:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                pass
            def post(self, *args, **kwargs):
                raise httpx.ConnectError("Connection refused")

        monkeypatch.setattr(httpx, "Client", lambda **kwargs: MockClientConnectError())
        assert anki.push_remote("http://localhost:8765", {}, {}) is False
