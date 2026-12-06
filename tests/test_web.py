from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_web_chat_echoes_submitted_prompt() -> None:
    app_path = Path(__file__).parents[1] / "src" / "toyllm" / "web.py"
    app = AppTest.from_file(app_path).run()

    assert not app.exception
    assert len(app.chat_input) == 1

    app.chat_input[0].set_value("hello from browser").run()

    assert not app.exception
    assert [item.value for item in app.markdown][-2:] == [
        "hello from browser",
        "hello from browser",
    ]
