"""Comprehensive security, XSS, DoS bounds, and MCP containment tests for Cyber Turtle Studio."""

from __future__ import annotations

import http.client
import json
import os
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Generator

import pytest

from cyber_turtle_studio import __version__
from cyber_turtle_studio.exporters import export_svg
from cyber_turtle_studio.lsystem_engine import MAX_ITERATIONS, MAX_SYMBOLS, expand_lsystem
from cyber_turtle_studio.mcp_server import MCPServer
from cyber_turtle_studio.models import DrawingAST, PathSegment, PathSegmentType, Point2D
from cyber_turtle_studio.truchet_maze import MAX_GRID_DIM, generate_maze_labyrinth, generate_truchet_tiling
from cyber_turtle_studio.turtle_engine import (
    MAX_CIRCLE_STEPS,
    MAX_RECURSION_DEPTH,
    MAX_REPEAT,
    execute_logo,
)
from cyber_turtle_studio.ui_server import MAX_POST_BYTES, create_server


@pytest.fixture
def live_server(free_port: int) -> Generator[tuple[str, int], None, None]:
    host = "127.0.0.1"
    httpd = create_server(host, free_port)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.05)
    try:
        yield f"http://{host}:{free_port}", free_port
    finally:
        httpd.shutdown()
        httpd.server_close()
        thread.join(timeout=1.0)


def _raw_request(
    port: int,
    method: str,
    path: str,
    headers: dict[str, str] | None = None,
    body: bytes | None = None,
) -> tuple[int, dict[str, str], str]:
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        try:
            conn.request(method, path, body=body, headers=headers or {})
        except (BrokenPipeError, ConnectionResetError):
            pass
        resp = conn.getresponse()
        raw = resp.read().decode("utf-8", errors="replace")
        hdrs = {k.lower(): v for k, v in resp.getheaders()}
        return resp.status, hdrs, raw
    finally:
        conn.close()


def test_version_unified():
    assert __version__ == "2.7.0"


def test_security_headers_and_head_routes(live_server):
    _, port = live_server
    for method, route in [("GET", "/"), ("HEAD", "/"), ("GET", "/health"), ("HEAD", "/health")]:
        status, hdrs, body = _raw_request(port, method, route)
        assert status == 200, (method, route, status)
        assert hdrs.get("x-frame-options") == "SAMEORIGIN"
        assert hdrs.get("x-content-type-options") == "nosniff"
        assert hdrs.get("referrer-policy") == "strict-origin-when-cross-origin"
        assert "default-src 'self'" in hdrs.get("content-security-policy", "")
        assert "frame-ancestors 'self' http://127.0.0.1:3000 http://localhost:3000" in hdrs.get("content-security-policy", "")
        assert hdrs.get("vary") == "Origin"
        if method == "HEAD":
            assert body == ""


def test_host_dns_rebinding_blocked_403(live_server):
    _, port = live_server
    status, hdrs, body = _raw_request(port, "GET", "/health", headers={"Host": "evil.example.invalid"})
    assert status == 403
    assert "application/json" in hdrs.get("content-type", "")
    assert hdrs.get("x-content-type-options") == "nosniff"
    data = json.loads(body)
    assert data["success"] is False


def test_cors_exact_port_blocks_suffix_spoof_and_remote(live_server):
    base, port = live_server
    port_spoof = f"http://127.0.0.1:{port}0"
    for bad_origin in ("https://evil.example.invalid", port_spoof, "http://127.0.0.1:8080", "http://localhost:9000"):
        st_opt, hdr_opt, _ = _raw_request(port, "OPTIONS", "/api/execute-logo", headers={"Origin": bad_origin})
        assert st_opt == 403, bad_origin
        assert "access-control-allow-origin" not in hdr_opt

        st_post, hdr_post, body_post = _raw_request(
            port,
            "POST",
            "/api/execute-logo",
            headers={"Origin": bad_origin, "Content-Type": "application/json"},
            body=b'{"script":"fd 10"}',
        )
        assert st_post == 403, bad_origin
        assert json.loads(body_post)["success"] is False
        assert "access-control-allow-origin" not in hdr_post

        st_get, hdr_get, _ = _raw_request(port, "GET", "/health", headers={"Origin": bad_origin})
        assert st_get == 200
        assert "access-control-allow-origin" not in hdr_get

    # Active port and Studio :3000 allowed
    for ok_origin in (base, "http://127.0.0.1:3000", "http://localhost:3000"):
        st_opt, hdr_opt, _ = _raw_request(port, "OPTIONS", "/api/execute-logo", headers={"Origin": ok_origin})
        assert st_opt == 200
        assert hdr_opt.get("access-control-allow-origin") == ok_origin


def test_dir_listing_and_path_traversal_403_json(live_server):
    _, port = live_server
    for path in ("/assets/", "/../package.json", "/%2e%2e/package.json", "/%2e%2e%2fpackage.json"):
        status, hdrs, body = _raw_request(port, "GET", path)
        assert status == 403, (path, status, body)
        assert "application/json" in hdrs.get("content-type", "")
        assert json.loads(body)["success"] is False


def test_post_body_limit_413_and_invalid_content_length_400(live_server):
    _, port = live_server
    oversized = b" " * (MAX_POST_BYTES + 128)
    status, hdrs, body = _raw_request(
        port,
        "POST",
        "/api/execute-logo",
        headers={"Content-Type": "application/json", "Content-Length": str(len(oversized))},
        body=oversized,
    )
    assert status == 413
    assert json.loads(body)["status"] == 413

    st_bad, _, body_bad = _raw_request(
        port,
        "POST",
        "/api/execute-logo",
        headers={"Content-Type": "application/json", "Content-Length": "-5"},
        body=b"",
    )
    assert st_bad == 400
    assert json.loads(body_bad)["status"] == 400


def test_malformed_query_params_return_400_json(live_server):
    _, port = live_server
    for path in ("/api/truchet?rows=abc", "/api/maze?rows=abc", "/api/truchet?rows=999", "/api/maze?cols=500"):
        status, hdrs, body = _raw_request(port, "GET", path)
        assert status == 400, (path, status, body)
        assert "application/json" in hdrs.get("content-type", "")
        assert json.loads(body)["success"] is False


def test_empty_ast_svg_no_crash(live_server):
    _, port = live_server
    st, _, body = _raw_request(
        port,
        "POST",
        "/api/execute-logo",
        headers={"Content-Type": "application/json"},
        body=json.dumps({"script": ""}).encode("utf-8"),
    )
    assert st == 200
    data = json.loads(body)
    assert data["success"] is True
    assert "<svg" in data["svg"] and "</svg>" in data["svg"]


def test_svg_attribute_xss_neutralized(live_server):
    _, port = live_server
    evil_color = 'red"/><script>alert(1)</script><g a="'
    ast = DrawingAST(
        title='Demo"><script>alert(2)</script>',
        segments=[
            PathSegment(
                segment_type=PathSegmentType.LINE,
                start=Point2D(0.0, 0.0),
                end=Point2D(50.0, 50.0),
                points=[Point2D(0.0, 0.0), Point2D(50.0, 50.0)],
                color=evil_color,
            )
        ],
    )
    rendered = export_svg(ast)
    assert "<script>" not in rendered.lower()
    assert "alert(1)" not in rendered
    assert "alert(2)" not in rendered or "&lt;script&gt;" in rendered

    st, _, body = _raw_request(
        port,
        "POST",
        "/api/export-svg",
        headers={"Content-Type": "application/json"},
        body=json.dumps({"ast": ast.to_dict()}).encode("utf-8"),
    )
    assert st == 200
    svg_out = json.loads(body)["svg"]
    assert "<script>" not in svg_out.lower()


def test_dos_limits_across_engines_and_http(live_server):
    _, port = live_server

    # Logo recursion & repeat limits return 400 JSON
    for payload in (
        {"script": "to f f end f"},
        {"script": f"repeat {MAX_REPEAT + 5} [ fd 1 ]"},
        {"script": f"circle 20 360 {MAX_CIRCLE_STEPS + 5}"},
    ):
        st, _, body = _raw_request(
            port,
            "POST",
            "/api/execute-logo",
            headers={"Content-Type": "application/json"},
            body=json.dumps(payload).encode("utf-8"),
        )
        assert st == 400, (payload, st, body)
        assert json.loads(body)["success"] is False

    # L-System iteration & symbol blowup limits return 400 JSON
    st_ls, _, _ = _raw_request(
        port,
        "POST",
        "/api/generate-lsystem",
        headers={"Content-Type": "application/json"},
        body=json.dumps({"axiom": "F", "rules": {"F": "FF"}, "iterations": MAX_ITERATIONS + 2}).encode("utf-8"),
    )
    assert st_ls == 400

    with pytest.raises(ValueError):
        expand_lsystem("F", {"F": "FFFFFFFFFF"}, 8)

    with pytest.raises(ValueError):
        generate_truchet_tiling(rows=MAX_GRID_DIM + 1, cols=5)

    with pytest.raises(ValueError):
        generate_maze_labyrinth(rows=5, cols=MAX_GRID_DIM + 1)


def test_logo_if_koch_sample_executes_cleanly():
    koch_script = """
    to koch :len :depth
      if :depth == 0 [ fd :len stop ]
      koch :len / 3 :depth - 1
      lt 60
      koch :len / 3 :depth - 1
      rt 120
      koch :len / 3 :depth - 1
      lt 60
      koch :len / 3 :depth - 1
    end
    repeat 3 [ koch 90 2 rt 120 ]
    """
    ast = execute_logo(koch_script)
    assert ast.stats()["drawing_segments"] == 48  # 3 sides * 4^2


def test_mcp_output_path_containment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    export_root = tmp_path / "safe_exports"
    monkeypatch.setenv("CYBER_TURTLE_EXPORT_DIR", str(export_root))
    srv = MCPServer()

    # Valid relative write inside export root succeeds
    ok_res = srv.handle_tool_call(
        "turtle_execute_logo",
        {"script": "repeat 4 [ fd 20 rt 90 ]", "output_path": "square.svg"},
    )
    assert not ok_res.get("isError")
    assert (export_root / "square.svg").is_file()

    # Escape attempts rejected cleanly
    for bad_path in ("../escape.svg", "/etc/passwd", str(tmp_path / "outside.svg")):
        bad_res = srv.handle_tool_call(
            "turtle_execute_logo",
            {"script": "fd 10", "output_path": bad_path},
        )
        assert bad_res.get("isError") is True, bad_path
