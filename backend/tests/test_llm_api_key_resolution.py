import os
import subprocess
from unittest.mock import patch
from app.config import Config, _resolve_llm_api_key


def test_resolve_llm_api_key_env_precedence():
    # 1. LLM_API_KEY takes precedence over everything
    with patch.dict(os.environ, {"LLM_API_KEY": "key-direct", "DASHSCOPE_API_KEY": "key-ds", "OPENAI_API_KEY": "key-oa"}):
        assert _resolve_llm_api_key() == "key-direct"

    # 2. DASHSCOPE_API_KEY is used if LLM_API_KEY is missing
    with patch.dict(os.environ, {"DASHSCOPE_API_KEY": "key-ds", "OPENAI_API_KEY": "key-oa"}, clear=True):
        assert _resolve_llm_api_key() == "key-ds"

    # 3. OPENAI_API_KEY is used if both LLM_API_KEY and DASHSCOPE_API_KEY are missing
    with patch.dict(os.environ, {"OPENAI_API_KEY": "key-oa"}, clear=True):
        assert _resolve_llm_api_key() == "key-oa"


def test_resolve_llm_api_key_keychain_fallback():
    # When no env var is present, falls back to macOS Keychain
    def mock_run(cmd, *args, **kwargs):
        if "dashscope-api-key" in cmd:
            return subprocess.CompletedProcess(cmd, returncode=0, stdout="sk-keychain-ds\n", stderr="")
        return subprocess.CompletedProcess(cmd, returncode=1, stdout="", stderr="")

    with patch.dict(os.environ, {}, clear=True):
        with patch("subprocess.run", side_effect=mock_run):
            resolved = _resolve_llm_api_key()
            assert resolved == "sk-keychain-ds"
            # It also populates os.environ['LLM_API_KEY'] for subprocesses
            assert os.environ.get("LLM_API_KEY") == "sk-keychain-ds"


def test_resolve_llm_api_key_not_found():
    def mock_run(cmd, *args, **kwargs):
        return subprocess.CompletedProcess(cmd, returncode=1, stdout="", stderr="")

    with patch.dict(os.environ, {}, clear=True):
        with patch("subprocess.run", side_effect=mock_run):
            assert _resolve_llm_api_key() == ""


def test_config_validate_with_resolved_key():
    with patch.object(Config, "LLM_API_KEY", "sk-valid-key"):
        with patch.object(Config, "ZEP_API_KEY", "zep-valid-key"):
            with patch.dict(os.environ, {}, clear=True):
                errors = Config.validate()
                assert errors == []

    with patch.object(Config, "LLM_API_KEY", ""):
        with patch.object(Config, "ZEP_API_KEY", "zep-valid-key"):
            errors = Config.validate()
            assert "LLM_API_KEY 未配置" in errors
