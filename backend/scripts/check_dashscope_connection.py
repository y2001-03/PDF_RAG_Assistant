import json
import socket
import ssl
import sys
from pathlib import Path
from urllib import error, request


PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.services.settings import get_settings  # noqa: E402


def read_http_error_body(exc: error.HTTPError) -> str:
    try:
        return exc.read().decode("utf-8", errors="ignore")
    except Exception:
        return ""


def classify_exception(exc: Exception, body: str = "") -> str:
    if isinstance(exc, socket.gaierror):
        return "DNS / 网络连接失败"
    if isinstance(exc, TimeoutError):
        return "timeout"
    if isinstance(exc, ssl.SSLError):
        return "SSL 错误"
    if isinstance(exc, error.HTTPError):
        if exc.code == 401:
            return "401 key 错误"
        if exc.code == 403:
            return "403 权限错误"
        if exc.code == 429:
            return "429 额度错误"
        body_lower = body.lower()
        if "allocationquota" in body_lower or "free quota" in body_lower:
            return "429 额度错误"
        if "model" in body_lower and "not" in body_lower:
            return "模型不存在"
        return f"HTTP {exc.code}"
    if isinstance(exc, error.URLError):
        reason = exc.reason
        if isinstance(reason, socket.timeout):
            return "timeout"
        if isinstance(reason, socket.gaierror):
            return "DNS / 网络连接失败"
        if isinstance(reason, ssl.SSLError):
            return "SSL 错误"
        return f"网络错误: {reason}"
    return f"其他错误: {type(exc).__name__}"


def print_section(title: str) -> None:
    print(f"\n=== {title} ===")


def fetch(url: str, method: str = "GET", headers: dict | None = None, payload: dict | None = None) -> None:
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")

    req = request.Request(url=url, method=method, data=data)
    for key, value in (headers or {}).items():
        req.add_header(key, value)

    print(f"URL: {url}")
    print(f"Method: {method}")

    try:
        with request.urlopen(req, timeout=20) as resp:
            body = resp.read().decode("utf-8", errors="ignore")
            print(f"HTTP status code: {resp.status}")
            print("Result: success")
            print(f"Response preview: {body[:500]}")
    except Exception as exc:
        status = getattr(exc, "code", "N/A")
        body = read_http_error_body(exc) if isinstance(exc, error.HTTPError) else ""
        print(f"HTTP status code: {status}")
        print(f"Error type: {type(exc).__name__}")
        print(f"Error category: {classify_exception(exc, body=body)}")
        print(f"Error message: {exc}")
        if body:
            print(f"Response preview: {body[:500]}")


def main() -> None:
    settings = get_settings()
    api_key_exists = bool(settings.dashscope_api_key)
    base_url = settings.dashscope_base_url.rstrip("/")
    chat_endpoint = f"{base_url}/chat/completions"
    embeddings_endpoint = f"{base_url}/embeddings"

    print_section("Configuration")
    print(f"DASHSCOPE_BASE_URL: {base_url}")
    print(f"LLM_MODEL: {settings.llm_model}")
    print(f"EMBEDDING_MODEL: {settings.embedding_model}")
    print(f"API key exists: {api_key_exists}")
    print(f"Chat endpoint: {chat_endpoint}")
    print(f"Embeddings endpoint: {embeddings_endpoint}")

    host = base_url.split("://", 1)[-1].split("/", 1)[0]
    print_section("DNS Check")
    try:
        resolved = socket.getaddrinfo(host, 443)
        unique_ips = sorted({item[4][0] for item in resolved})
        print(f"Host: {host}")
        print(f"Resolved IPs: {unique_ips}")
    except Exception as exc:
        print(f"Host: {host}")
        print(f"Error type: {type(exc).__name__}")
        print(f"Error category: {classify_exception(exc)}")
        print(f"Error message: {exc}")

    print_section("Base URL GET")
    fetch(base_url, method="GET")

    print_section("Base URL POST")
    fetch(base_url, method="POST", headers={"Content-Type": "application/json"}, payload={})

    auth_headers = {
        "Authorization": f"Bearer {settings.dashscope_api_key or ''}",
        "Content-Type": "application/json",
    }

    print_section("Embeddings Test")
    fetch(
        embeddings_endpoint,
        method="POST",
        headers=auth_headers,
        payload={
            "model": settings.embedding_model,
            "input": ["DashScope embedding connectivity test"],
        },
    )

    print_section("Chat Completions Test")
    fetch(
        chat_endpoint,
        method="POST",
        headers=auth_headers,
        payload={
            "model": settings.llm_model,
            "messages": [
                {"role": "system", "content": "You are a connectivity test assistant."},
                {"role": "user", "content": "Reply with OK only."},
            ],
            "temperature": 0,
        },
    )


if __name__ == "__main__":
    main()
