# 吕正旗策划制作，grok负责实现


from diffquill import config as cfgmod


def test_load_and_save(tmp_path, monkeypatch):
    path = tmp_path / "config.toml"
    monkeypatch.setenv("DIFFQUILL_CONFIG", str(path))
    monkeypatch.delenv("DIFFQUILL_PROVIDER", raising=False)
    monkeypatch.delenv("DIFFQUILL_MODEL", raising=False)
    monkeypatch.delenv("DIFFQUILL_LANGUAGE", raising=False)

    saved = cfgmod.save_config({"provider": "ollama", "model": "llama3.2", "language": "zh"})
    assert saved == path
    loaded = cfgmod.load_config()
    assert loaded["provider"] == "ollama"
    assert loaded["model"] == "llama3.2"
    assert loaded["language"] == "zh"


def test_env_overrides(tmp_path, monkeypatch):
    path = tmp_path / "config.toml"
    path.write_text('provider = "openai"\nmodel = "gpt-4o-mini"\n', encoding="utf-8")
    monkeypatch.setenv("DIFFQUILL_CONFIG", str(path))
    monkeypatch.setenv("DIFFQUILL_PROVIDER", "gemini")
    monkeypatch.setenv("DIFFQUILL_MODEL", "gemini-1.5-flash")
    loaded = cfgmod.load_config()
    assert loaded["provider"] == "gemini"
    assert loaded["model"] == "gemini-1.5-flash"


def test_resolve_api_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("DIFFQUILL_API_KEY", raising=False)
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    key = cfgmod.resolve_api_key({"provider": "openai", "api_key_env": "OPENAI_API_KEY"})
    assert key == "sk-test"
