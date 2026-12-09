def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_version(client, monkeypatch):
    monkeypatch.setenv("GIT_SHA", "abc123")
    r = client.get("/version")
    assert r.status_code == 200
    assert r.json() == {"sha": "abc123"}


def test_root_serves_index_html(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "test-index" in r.text


def test_static_files_and_spa_fallback(client):
    r = client.get("/assets/app.js")
    assert r.status_code == 200
    assert "console.log" in r.text
    # SPA 경로는 index.html 로 대체 응답
    r = client.get("/books")
    assert r.status_code == 200
    assert "test-index" in r.text
    # 경로 이탈 시도는 정적 파일로 제공하지 않는다
    r = client.get("/..%2f..%2fetc/passwd")
    assert "root:" not in r.text


def test_unknown_api_path_is_404_json(client):
    r = client.get("/api/unknown")
    assert r.status_code == 404
    assert "test-index" not in r.text


def test_AC_002_03_books_require_login(client):
    # AC-002-03
    assert client.get("/api/books").status_code == 401
