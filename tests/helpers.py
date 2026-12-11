import atexit
import os
import shutil
import subprocess
import tempfile
from collections import namedtuple
from pathlib import Path

from tests import fixture_server

ROOT = Path(__file__).resolve().parent.parent
SITE_PARTS = ["hugo.toml", "assets", "content", "data", "layouts", "static"]

BuildResult = namedtuple("BuildResult", "code log public")

_server_url = None


def _server():
    global _server_url
    if _server_url is None:
        _server_url, stop = fixture_server.start()
        atexit.register(stop)
    return _server_url


def build(scenario, env=None):
    """Build the site with fixtures/sites/<scenario> overlaid; return BuildResult."""
    tmp = Path(tempfile.mkdtemp(prefix="nullopt-"))
    atexit.register(shutil.rmtree, tmp, True)
    for name in SITE_PARTS:
        src = ROOT / name
        if src.is_dir():
            shutil.copytree(src, tmp / name)
        elif src.is_file():
            shutil.copy2(src, tmp / name)
    overlay = ROOT / "tests" / "fixtures" / "sites" / scenario
    if overlay.is_dir():
        shutil.copytree(overlay, tmp, dirs_exist_ok=True)

    run_env = {k: v for k, v in os.environ.items() if k != "HUGO_GITHUB_TOKEN"}
    run_env["HUGO_PARAMS_GITHUBAPI"] = f"{_server()}/{scenario}"
    run_env.update(env or {})

    public = tmp / "public"
    proc = subprocess.run(
        ["hugo", "--source", str(tmp),
         "--config", f"hugo.toml,{ROOT / 'tests' / 'hugo.test.toml'}", "--destination", str(public),
         "--ignoreCache", "--cacheDir", str(tmp / "cache")],
        env=run_env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace",
    )
    return BuildResult(proc.returncode, proc.stdout, public)


def read(public, url_path):
    """Read a built page (<url_path>/index.html) or file (if url_path has an extension and is not a directory)."""
    p = Path(public) / url_path.strip("/")
    if p.is_dir() or not p.suffix:
        p = p / "index.html"
    return p.read_text(encoding="utf-8")


_cache = {}


def build_cached(scenario):
    """build(scenario) once per process; callers must treat the result as read-only."""
    if scenario not in _cache:
        _cache[scenario] = build(scenario)
    return _cache[scenario]
