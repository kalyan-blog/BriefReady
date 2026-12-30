from .conftest import signup


def test_auth(client):
    assert client.get("health").is_success
    assert client.get("auth/me").status_code == 401
    assert (
        client.post("auth/login", headers={"Origin": "https://other.example"}, json={}).status_code
        == 403
    )
    user = signup(client)
    assert client.get("auth/me").json()["email"] == user["email"]
    first = dict(client.cookies)
    response = client.post("auth/refresh")
    assert response.status_code == 204 and "HttpOnly" in response.headers["set-cookie"]
    current = dict(client.cookies)
    assert first["br_refresh"] != current["br_refresh"]
    client.cookies.clear()
    client.cookies.update(first)
    assert client.post("auth/refresh").status_code == 401
    client.cookies.clear()
    client.cookies.update(current)
    assert client.post("auth/logout").status_code == 204
    client.cookies.update(current)
    assert client.get("auth/me").status_code == 401
    assert client.post("auth/refresh").status_code == 401
    client.cookies.clear()
    assert client.post("auth/login", json=user).status_code == 200
    assert client.post("auth/forgot-password", json=user).status_code == 501
    assert client.post(
        "auth/password",
        json={"current_password": user["password"], "new_password": "new-password-123"},
    ).is_success
    assert client.post("auth/login", json=user).status_code == 401
