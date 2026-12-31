from js import Response, Headers, URL
import json
import urllib.parse
from solutions_data import DATA

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS",
    "Access-Control-Allow-Headers": "*",
}

def make_headers(content_type="application/json; charset=utf-8"):
    h = Headers.new()
    h.set("Content-Type", content_type)
    for k, v in CORS_HEADERS.items():
        h.set(k, v)
    return h

def json_response(data, status=200):
    body = json.dumps(data, indent=2)
    h = make_headers("application/json; charset=utf-8")
    return Response.new(body, status=status, headers=h)

def text_response(text, status=200, content_type="text/plain; charset=utf-8"):
    h = make_headers(content_type)
    return Response.new(text, status=status, headers=h)

def search_code(query):
    if not query or len(query.strip()) < 2:
        return []
    q_lower = query.lower().strip()
    results = []
    days = DATA["days"]
    files = DATA["files"]

    for day in days:
        for py_file in day["python_files"]:
            file_key = f"{day['id']}/{py_file['name']}"
            file_data = files.get(file_key)
            if not file_data or not file_data.get("content"):
                continue

            lines = file_data["content"].splitlines()
            for idx, line in enumerate(lines, start=1):
                if q_lower in line.lower():
                    results.append({
                        "day": day["id"],
                        "day_number": day["day_number"],
                        "filename": py_file["name"],
                        "line_number": idx,
                        "line_content": line.strip(),
                    })
                    if len(results) >= 100:
                        return results
    return results

async def on_fetch(request, env):
    # Handle CORS preflight
    if request.method == "OPTIONS":
        h = Headers.new()
        for k, v in CORS_HEADERS.items():
            h.set(k, v)
        return Response.new(None, status=204, headers=h)

    # Parse URL
    parsed_url = urllib.parse.urlparse(request.url)
    path = parsed_url.path
    params = urllib.parse.parse_qs(parsed_url.query)

    # API: list days
    if path == "/api/days":
        return json_response({
            "days": DATA["days"],
            "total_days": DATA["total_days"]
        })

    # API: single file
    if path == "/api/file":
        day = params.get("day", [None])[0]
        filename = params.get("filename", [None])[0]

        if not day or not filename:
            return json_response({"error": "Missing 'day' or 'filename' query parameter"}, 400)

        file_key = f"{day}/{filename}"
        file_data = DATA["files"].get(file_key)
        if not file_data:
            return json_response({"error": f"File '{filename}' in '{day}' not found"}, 404)

        return json_response({
            "day": file_data["day"],
            "filename": file_data["filename"],
            "content": file_data["content"],
            "line_count": file_data["line_count"],
            "size_bytes": file_data["size_bytes"],
            "extension": file_data["extension"],
            "is_python": file_data["is_python"],
        })

    # API: raw content
    if path == "/api/raw":
        day = params.get("day", [None])[0]
        filename = params.get("filename", [None])[0]

        if not day or not filename:
            return text_response("Missing 'day' or 'filename' parameter", 400)

        file_key = f"{day}/{filename}"
        file_data = DATA["files"].get(file_key)
        if not file_data:
            return text_response(f"File '{filename}' in '{day}' not found", 404)

        return text_response(file_data["content"], 200, "text/plain; charset=utf-8")

    # API: search code
    if path == "/api/search":
        q = params.get("q", [""])[0]
        results = search_code(q)
        return json_response({"query": q, "results": results, "count": len(results)})

    # Fallback to static assets
    if hasattr(env, "ASSETS"):
        return await env.ASSETS.fetch(request)

    return Response.new("Not Found", status=404)
