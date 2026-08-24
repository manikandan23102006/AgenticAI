"""Backend HTTP server for the Amazon Packing Exception Assistant Agent Showcase Application."""
from __future__ import annotations

import sys
import json
import urllib.parse
from datetime import datetime, timezone
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path

# Setup import path
SRC_DIR = Path(__file__).resolve().parent
RESOURCE_DIR = SRC_DIR.parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from providers import ProviderRouter
from tools import retrieve_packing_exceptions
from packing_exception_agent import build_packing_exception_agent

# Initialize ProviderRouter and LangGraph Agent once globally
router = ProviderRouter(verbose=False)
agent = build_packing_exception_agent(router)


# Global memory for human review statuses
review_decisions: Dict[str, Dict[str, Any]] = {}


class ShowcaseHTTPHandler(BaseHTTPRequestHandler):

    def _send_json(self, data: Any, status_code: int = 200) -> None:
        body = json.dumps(data).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def _send_html(self, html_content: str, status_code: int = 200) -> None:
        body = html_content.encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self) -> None:
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path

        if path == "/api/cases":
            cases = retrieve_packing_exceptions()
            for c in cases:
                sp00 = c.get("sp00_id")
                if sp00 in review_decisions:
                    c["review_status"] = review_decisions[sp00]["action"]
                else:
                    c["review_status"] = "Needs Review" if c.get("hazmat_flag") == "True" else "Auto-Cleared"
            self._send_json(cases)

        elif path == "/api/status":
            diag = router.diagnose()
            active = [p for p, d in diag.items() if d.get("available")]
            self._send_json({"status": "active", "providers": active})

        else:
            # Serve index.html
            html_file = RESOURCE_DIR / "templates" / "index.html"
            if html_file.exists():
                self._send_html(html_file.read_text(encoding="utf-8"))
            else:
                self._send_json({"error": "index.html template not found"}, 404)

    def do_POST(self) -> None:
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path

        if path == "/api/process_exception":
            content_length = int(self.headers.get("Content-Length", 0))
            raw_body = self.rfile.read(content_length).decode("utf-8")

            try:
                data = json.loads(raw_body)
                manifest = data.get("items_manifest", [])
                if isinstance(manifest, str):
                    manifest = [i.strip() for i in manifest.split("|")]

                initial_state = {
                    "sp00_id": str(data.get("sp00_id", "SP0098412")),
                    "actual_weight_g": float(data.get("actual_weight_g", 0.0)),
                    "expected_weight_g": float(data.get("expected_weight_g", 0.0)),
                    "box_type": str(data.get("box_type", "Standard")),
                    "items_manifest": manifest,
                    "hazmat_flag": bool(data.get("hazmat_flag", False)),
                    "exception_type": str(data.get("exception_type", "weight_discrepancy")),
                    "observed_issue": str(data.get("observed_issue", "Manual process trigger")),
                    "diagnosis": None,
                    "risk_evaluation": None,
                    "human_review_required": False,
                    "review_packet": None,
                    "final_recommendation": None,
                }

                # Invoke LangGraph Agent
                result = agent.invoke(initial_state)
                sp00 = result.get("sp00_id")
                if sp00 in review_decisions:
                    result["review_status"] = review_decisions[sp00]["action"]
                self._send_json(result)

            except Exception as exc:
                self._send_json({"error": str(exc)}, 500)

        elif path == "/api/review_action":
            content_length = int(self.headers.get("Content-Length", 0))
            raw_body = self.rfile.read(content_length).decode("utf-8")
            try:
                data = json.loads(raw_body)
                sp00 = str(data.get("sp00_id"))
                action = str(data.get("action", "Approved"))
                note = str(data.get("reviewer_note", "Action approved by supervisor"))
                review_decisions[sp00] = {
                    "action": action,
                    "reviewer_note": note,
                    "timestamp": datetime.now(timezone.utc).isoformat()
                }
                self._send_json({"status": "success", "sp00_id": sp00, "action": action, "reviewer_note": note})
            except Exception as exc:
                self._send_json({"error": str(exc)}, 500)

        else:
            self._send_json({"error": "Endpoint not found"}, 404)



def run_server(port: int = 5050) -> None:
    server_address = ("", port)
    httpd = HTTPServer(server_address, ShowcaseHTTPHandler)
    print("=" * 70)
    print(f"  AMAZON SLAM EXCEPTION AGENT SHOWCASE APP RUNNING  ")
    print(f"  Access Dashboard Live at: http://localhost:{port}")
    print("=" * 70)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down showcase server...")
        httpd.server_close()


if __name__ == "__main__":
    run_server(5050)
