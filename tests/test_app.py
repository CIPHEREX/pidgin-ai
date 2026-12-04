from app import create_app

def make_client(config=None):
    app = create_app({"TESTING": True, **(config or {})})
    return app.test_client()

def test_health():
    response = make_client().get("/api/health")
    assert response.status_code == 200
    assert response.json["ok"] is True

def test_chat_requires_api_key():
    response = make_client({"GROQ_API_KEY": ""}).post(
        "/api/chat", json={"messages": [{"role": "user", "content": "Hello"}]}
    )
    assert response.status_code == 503
    assert "API key" in response.json["error"]

def test_chat_rejects_invalid_payload():
    response = make_client({"GROQ_API_KEY": "test-key"}).post("/api/chat", json={"messages": "hello"})
    assert response.status_code == 400

def test_chat_requires_latest_user_message():
    response = make_client({"GROQ_API_KEY": "test-key"}).post(
        "/api/chat", json={"messages": [{"role": "assistant", "content": "Hello"}]}
    )
    assert response.status_code == 400

def test_homepage_loads():
    response = make_client().get("/")
    assert response.status_code == 200
    assert b"PIDGIN AI" in response.data
