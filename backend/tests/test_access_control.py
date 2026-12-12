def test_regular_user_cannot_list_users(client, verified_tokens, auth_header):
    response = client.get("/api/v1/users", headers=auth_header(verified_tokens["access_token"]))

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "forbidden"


def test_admin_can_list_users_with_pagination(client, admin_tokens, register, auth_header):
    register(email="a@example.com")
    register(email="b@example.com")

    response = client.get(
        "/api/v1/users?limit=2&offset=0", headers=auth_header(admin_tokens["access_token"])
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 3
    assert len(body["items"]) == 2
    assert all("password_hash" not in item for item in body["items"])


def test_user_listing_validates_pagination_parameters(client, admin_tokens, auth_header):
    response = client.get(
        "/api/v1/users?limit=1000", headers=auth_header(admin_tokens["access_token"])
    )

    assert response.status_code == 422


def test_unverified_account_has_limited_access(client, tokens, auth_header, outbox):
    headers = auth_header(tokens["access_token"])

    assert client.get("/api/v1/users/me", headers=headers).status_code == 200

    dashboard = client.get("/api/v1/dashboard", headers=headers)
    assert dashboard.status_code == 403
    assert dashboard.json()["error"]["code"] == "email_not_verified"

    verify = client.post("/api/v1/auth/verify-email", json={"token": outbox.last_token()})
    assert verify.status_code == 200

    dashboard = client.get("/api/v1/dashboard", headers=headers)
    assert dashboard.status_code == 200
    assert dashboard.json()["active_sessions"] == 1


def test_verification_token_is_single_use(client, tokens, outbox):
    token = outbox.last_token()

    assert client.post("/api/v1/auth/verify-email", json={"token": token}).status_code == 200
    assert client.post("/api/v1/auth/verify-email", json={"token": token}).status_code == 401


def test_resend_verification_issues_a_new_working_link(client, tokens, outbox, auth_header):
    first = outbox.last_token()

    response = client.post(
        "/api/v1/auth/resend-verification", headers=auth_header(tokens["access_token"])
    )

    assert response.status_code == 202
    assert len(outbox.messages) == 2
    assert client.post("/api/v1/auth/verify-email", json={"token": first}).status_code == 401
    ok = client.post("/api/v1/auth/verify-email", json={"token": outbox.last_token()})
    assert ok.status_code == 200
