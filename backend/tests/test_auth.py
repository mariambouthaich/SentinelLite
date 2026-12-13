from conftest import PASSWORD


def test_private_routes_require_login(anonymous):
    for method, url in [("get", "/me"), ("get", "/events"), ("get", "/users"),
                        ("post", "/events/import"), ("post", "/auth/logout")]:
        assert getattr(anonymous, method)(url).status_code == 401, url


def test_cookie_login_then_logout_revokes_token(analyst, anonymous):
    response = anonymous.post("/auth/login",
                              json={"email": "analyste@example.test", "password": PASSWORD})
    token = response.json()["access_token"]
    cookie = response.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=strict" in cookie
    assert anonymous.get("/me").json()["role"] == "analyst"
    # écriture avec cookie sans en-tête anti-CSRF : refusée
    assert anonymous.post("/auth/logout").status_code == 403
    assert anonymous.post("/auth/logout", headers={"X-Requested-With": "sentinellite"}).status_code == 204
    anonymous.cookies.clear()
    assert anonymous.get("/me", headers={"Authorization": f"Bearer {token}"}).status_code == 401


def test_wrong_password_then_rate_limit(analyst, anonymous):
    body = {"email": "analyste@example.test", "password": "faux"}
    codes = [anonymous.post("/auth/login", json=body).status_code for _ in range(6)]
    assert codes == [401] * 5 + [429]


def test_forged_token_rejected(anonymous):
    import jwt
    forged = jwt.encode({"sub": "1", "ver": 0, "exp": 9999999999}, "x" * 40, algorithm="HS256")
    assert anonymous.get("/me", headers={"Authorization": f"Bearer {forged}"}).status_code == 401


def test_only_admin_manages_accounts(analyst, admin):
    new = {"email": "nouveau@example.test", "password": "Un-mot-de-passe-long", "role": "analyst"}
    assert analyst.post("/users", json=new).status_code == 403
    assert analyst.get("/users").status_code == 403
    assert admin.post("/users", json=new).status_code == 201
    assert admin.post("/users", json=new).status_code == 409
    assert "password" not in admin.get("/users").text
