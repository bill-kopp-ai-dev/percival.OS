from pathlib import Path
import importlib.util
import sys


_SCRIPT_PATH = (
    Path(__file__).resolve().parents[1] / "scripts" / "secret_scan.py"
)
_SPEC = importlib.util.spec_from_file_location("secret_scan_module", _SCRIPT_PATH)
assert _SPEC is not None and _SPEC.loader is not None
secret_scan = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = secret_scan
_SPEC.loader.exec_module(secret_scan)


def test_secret_scan_flags_high_risk_token(tmp_path: Path) -> None:
    sample = tmp_path / "sample.env"
    venice_key = "VENICE_INFERENCE_KEY_" + "supersecretvalue"
    sample.write_text("API_KEY=" + venice_key + "\n", encoding="utf-8")

    findings = secret_scan.scan_repo(tmp_path)
    assert findings
    assert any("venice_key" == item.rule for item in findings)


def test_secret_scan_ignores_placeholders(tmp_path: Path) -> None:
    sample = tmp_path / "sample.env"
    sample.write_text("api_key=your-placeholder-key\n", encoding="utf-8")

    findings = secret_scan.scan_repo(tmp_path)
    assert findings == []
