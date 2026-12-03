"""Offline checks for the README assets. Run: python3 -m pytest tests (needs fonttools, pytest)."""
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ET

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import plancha  # noqa: E402


def test_svgs_wellformed_selfcontained_reduced_motion():
    for f in (ROOT / "assets").glob("*.svg"):
        s = f.read_text(encoding="utf-8")
        ET.fromstring(s)
        assert set(re.findall(r"https?://[^\s\"')<]+", s)) <= {"http://www.w3.org/2000/svg"}, f
        for bad in ("<script", "@import", "@font-face", "<image", "<foreignObject"):
            assert bad not in s, (f, bad)
        assert "@media (prefers-reduced-motion:reduce){*{animation:none!important}}" in s, f


def test_readme_imgs_and_single_stl_block():
    r = (ROOT / "README.md").read_text(encoding="utf-8")
    assert r.count("<!-- stl:start -->") == r.count("<!-- stl:end -->") == r.count("```stl") == 1
    for tag in re.findall(r"<img\b[^>]*>", r):
        assert re.search(r'alt="[^"]+"', tag), tag
        assert (ROOT / re.search(r'src="([^"]+)"', tag).group(1)).exists(), tag


def test_build_is_deterministic(tmp_path):
    ws = tmp_path / "ws"
    ws.mkdir()
    for p in ("README.md", "assets", "fonts", "scripts"):
        (shutil.copytree if (ROOT / p).is_dir() else shutil.copy2)(ROOT / p, ws / p)
    subprocess.run([sys.executable, "scripts/build.py"], cwd=ws, check=True, capture_output=True,
                   env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    for f in ["README.md"] + [f"assets/{p.name}" for p in (ROOT / "assets").glob("*.svg") if p.name != "plancha.svg"]:
        assert (ws / f).read_bytes() == (ROOT / f).read_bytes(), f


class _Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass


@pytest.mark.parametrize("payload, message", [
    ({"errors": [{"message": "Bad credentials"}]}, "GraphQL error"),
    ({"data": {"user": None}}, "not found"),
    ({"data": {"user": {"contributionsCollection": {"contributionCalendar": {"totalContributions": 0, "weeks": []}}}}}, "empty"),
])
def test_plancha_fails_loudly_without_writing(payload, message, monkeypatch, capsys):
    svg = ROOT / "assets" / "plancha.svg"
    before = svg.read_bytes()
    monkeypatch.setenv("GITHUB_TOKEN", "ghp_SECRETPROBE")
    monkeypatch.setattr(urllib.request, "urlopen", lambda req, timeout=None: _Resp(json.dumps(payload).encode()))
    with pytest.raises(SystemExit) as e:
        plancha.draw(plancha.fetch())
    assert message in str(e.value)
    assert "SECRETPROBE" not in str(e.value) + capsys.readouterr().out
    assert svg.read_bytes() == before


def test_plancha_requires_token():
    env = {k: v for k, v in os.environ.items() if k not in ("GITHUB_TOKEN", "GH_TOKEN")}
    p = subprocess.run([sys.executable, "scripts/plancha.py"], cwd=ROOT, env=env, capture_output=True, text=True)
    assert p.returncode == 1 and "Set GITHUB_TOKEN (or GH_TOKEN)" in p.stderr


@pytest.mark.parametrize("best_week, best_day", [(0, 0), (0, 6), (52, 3)])
def test_record_label_stays_in_header(best_week, best_day, tmp_path, monkeypatch):
    weeks = [{"contributionDays": [{"contributionCount": 1, "date": f"2026-01-0{1 + d}"} for d in range(7)]} for _ in range(53)]
    weeks[best_week]["contributionDays"][best_day]["contributionCount"] = 50
    monkeypatch.setattr(plancha, "ASSETS", tmp_path)
    monkeypatch.setattr(plancha, "svg", lambda name, w, h, title, body, css="": (tmp_path / name).write_text(body))
    plancha.draw({"totalContributions": 420, "weeks": weeks})
    body = (tmp_path / "plancha.svg").read_text()
    assert '<rect x="646" y="30" width="178" height="28"' in body  # header strip, right of the title
    assert "récord: 50 en un día" in body
