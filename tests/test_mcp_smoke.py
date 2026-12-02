"""
Kiểm thử nghiệm thu (Smoke Test) cho MCP Server 'gemini-arch-studio' (Chrome CDP Web Mode):
1. Kiểm tra import các module cốt lõi (không cần google-genai hay GEMINI_API_KEY).
2. Kiểm tra check_cdp_status() & list_workspace_files().
3. Kiểm tra giao thức MCP JSON-RPC qua stdio (initialize + tools/list):
   - Đảm bảo stdout 100% là JSON hợp lệ (không bị dính log/banner).
   - Đảm bảo đăng ký đủ 5 tools.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SERVER_SCRIPT = PROJECT_ROOT / "server.py"
EXPECTED_TOOLS = {
    "check_browser_status",
    "list_workspace_files",
    "render_arch_perspective",
    "review_arch_render",
    "generate_arch_video",
    "get_studio_dispatch",
    "complete_studio_dispatch",
}


def test_core_imports_and_status() -> None:
    sys.path.insert(0, str(PROJECT_ROOT))
    from core import browser_cdp, media

    res = media.list_workspace_files("inputs")
    assert isinstance(res, dict) and "files" in res and "folder" in res, (
        f"list_workspace_files trả về sai định dạng: {res}"
    )

    cdp = browser_cdp.check_cdp_status()
    assert isinstance(cdp, dict) and "connected" in cdp and "cdp_url" in cdp, (
        f"check_cdp_status trả về sai định dạng: {cdp}"
    )
    print(f"[PASS] Core imports, list_workspace_files & CDP check (connected={cdp['connected']})")


def test_mcp_stdio_handshake() -> None:
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env.pop("GEMINI_API_KEY", None)

    proc = subprocess.Popen(
        [sys.executable, str(SERVER_SCRIPT)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        cwd=str(PROJECT_ROOT),
        env=env,
    )

    try:
        init_req = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "smoke-test", "version": "1.0.0"},
            },
        }
        initialized_notif = {
            "jsonrpc": "2.0",
            "method": "notifications/initialized",
        }
        list_tools_req = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list",
            "params": {},
        }

        assert proc.stdin is not None and proc.stdout is not None
        proc.stdin.write(json.dumps(init_req) + "\n")
        proc.stdin.flush()

        line1 = proc.stdout.readline().strip()
        assert line1, "Không nhận được phản hồi initialize từ MCP server."
        resp1 = json.loads(line1)
        assert resp1.get("id") == 1 and "result" in resp1, f"Initialize lỗi: {resp1}"

        proc.stdin.write(json.dumps(initialized_notif) + "\n")
        proc.stdin.write(json.dumps(list_tools_req) + "\n")
        proc.stdin.flush()

        line2 = proc.stdout.readline().strip()
        assert line2, "Không nhận được phản hồi tools/list từ MCP server."
        resp2 = json.loads(line2)
        assert resp2.get("id") == 2 and "result" in resp2, f"tools/list lỗi: {resp2}"

        tools = resp2["result"].get("tools", [])
        tool_names = {t["name"] for t in tools}
        missing = EXPECTED_TOOLS - tool_names
        assert not missing, f"Thiếu MCP tools: {missing}. Hiện có: {tool_names}"

        print(f"[PASS] MCP stdio JSON-RPC handshake OK (tools: {sorted(tool_names)})")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


if __name__ == "__main__":
    test_core_imports_and_status()
    test_mcp_stdio_handshake()
    print("[ALL TESTS PASSED]")
