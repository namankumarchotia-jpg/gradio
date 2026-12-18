import importlib.util
import locale
import sys

from gradio.component_meta import create_or_modify_pyi


def test_create_or_modify_pyi_writes_utf8_regardless_of_locale(tmp_path, monkeypatch):
    # Simulate a Windows locale whose preferred encoding is not UTF-8.
    monkeypatch.setattr(
        locale, "getpreferredencoding", lambda do_setlocale=True: "cp1252"
    )

    source = tmp_path / "my_component.py"
    source.write_text(
        'import os\n\n\nclass MyComponent:\n    """Détection d’objets 🚀 日本語"""\n',
        encoding="utf-8",
    )
    spec = importlib.util.spec_from_file_location("my_component", source)
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "my_component", module)
    spec.loader.exec_module(module)

    create_or_modify_pyi(module.MyComponent, "MyComponent", ["change"])

    pyi = tmp_path / "my_component.pyi"
    assert "Détection d’objets 🚀 日本語" in pyi.read_text(encoding="utf-8")
