from app import app


def run_tests():
    client = app.test_client()

    # 1. Перевірка захисту /admin без активної сесії
    resp = client.get("/admin")
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]

    # 2. Перевірка валідації email при підписці
    resp_bad = client.post("/subscribe", data={"email": "not-an-email"}, follow_redirects=True)
    assert "Некоректний формат email" in resp_bad.get_data(as_text=True)

    resp_ok = client.post("/subscribe", data={"email": "client@aquashine.dp.ua"}, follow_redirects=True)
    assert "client@aquashine.dp.ua" in resp_ok.get_data(as_text=True)

    # 3. Перевірка входу та створення сесії
    resp_login_bad = client.post("/login", data={"username": "ad", "password": "123"})
    assert "Логін має містити щонайменше 3 символи" in resp_login_bad.get_data(as_text=True)

    resp_login_ok = client.post(
        "/login",
        data={"username": "admin", "password": "aquashine2026"},
        follow_redirects=True,
    )
    assert "Панель керування записами" in resp_login_ok.get_data(as_text=True)

    # 4. Перевірка виходу із сесії
    client.post("/logout")
    resp_after_logout = client.get("/admin")
    assert resp_after_logout.status_code == 302
    print("ALL TESTS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    run_tests()
