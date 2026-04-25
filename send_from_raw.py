import requests
from pathlib import Path


RAW_FILE = Path(r"C:\Users\health\Desktop\ffffucked.raw")


def parse_raw_http_post(raw_text: str):
    # Normalize line endings for consistent splitting.
    text = raw_text.replace("\r\n", "\n")

    # Some captured raw files include response content after request body.
    response_marker = "HTTP/1.1 200 OK"
    if response_marker in text:
        text = text.split(response_marker, 1)[0]

    lines = text.split("\n")
    if not lines or " " not in lines[0]:
        raise ValueError("Invalid raw request: missing request line.")

    method, url, _http_version = lines[0].split(" ", 2)
    if method.upper() != "POST":
        raise ValueError(f"Expected POST request, got {method!r}")

    header_lines = []
    body_start = 0
    for i in range(1, len(lines)):
        if lines[i] == "":
            body_start = i + 1
            break
        header_lines.append(lines[i])

    headers = {}
    for line in header_lines:
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        headers[key.strip()] = value.strip()

    # requests sets this automatically and it may be wrong after edits.
    headers.pop("Content-Length", None)

    body = "\n".join(lines[body_start:]).strip()
    return url, headers, body


def main():
    raw_text = RAW_FILE.read_text(encoding="utf-8", errors="replace")
    url, headers, body = parse_raw_http_post(raw_text)

    resp = requests.post(
        url=url,
        headers=headers,
        data=body,
        timeout=60,
    )

    print("Status:", resp.status_code)
    print("Content-Type:", resp.headers.get("Content-Type", ""))
    print(resp.text)


if __name__ == "__main__":
    main()
