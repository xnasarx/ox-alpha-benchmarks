import pytest

from oxbench.config import load_settings


def test_defaults_point_to_openrouter_ox_alpha():
    s = load_settings({})
    assert s.model == "stealth/ox-alpha"
    assert s.base_url == "https://openrouter.ai/api/v1"


def test_api_key_from_env_wins(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "k-env")
    assert load_settings({}).api_key == "k-env"


def test_api_key_falls_back_to_dotenv(monkeypatch, tmp_path):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    (tmp_path / ".env").write_text("OPENROUTER_API_KEY=k-file\n", encoding="utf-8")
    assert load_settings({}, env_file=tmp_path / ".env").api_key == "k-file"


def test_missing_key_raises_clear_error(monkeypatch, tmp_path):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="OPENROUTER_API_KEY"):
        load_settings({}, env_file=tmp_path / ".env")
