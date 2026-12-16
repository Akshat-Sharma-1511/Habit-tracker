import datetime


def register_and_login(client, email: str, password: str = "password123") -> dict[str, str]:
    """Helper to register a user, log in, and return Authorization headers."""
    reg_res = client.post(
        "/auth/register",
        json={"email": email, "password": password, "timezone": "UTC"},
    )
    assert reg_res.status_code == 201

    login_res = client.post(
        "/auth/login",
        data={"username": email, "password": password},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_register_and_duplicate_email(client):
    res = client.post(
        "/auth/register",
        json={"email": "alice@example.com", "password": "password123"},
    )
    assert res.status_code == 201
    body = res.json()
    assert body["email"] == "alice@example.com"
    assert "password" not in body
    assert "password_hash" not in body

    dup = client.post(
        "/auth/register",
        json={"email": "ALICE@example.com", "password": "password123"},
    )
    assert dup.status_code == 409


def test_login_and_auth_me(client):
    headers = register_and_login(client, "bob@example.com")

    me_res = client.get("/auth/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "bob@example.com"

    no_auth = client.get("/auth/me")
    assert no_auth.status_code == 401

    bad_login = client.post(
        "/auth/login",
        data={"username": "bob@example.com", "password": "wrongpassword"},
    )
    assert bad_login.status_code == 401


def test_habit_crud_and_access_control(client):
    alice_headers = register_and_login(client, "alice@example.com")
    bob_headers = register_and_login(client, "bob@example.com")

    # Alice creates a habit
    create_res = client.post(
        "/habits",
        json={"name": "Read", "category": "Learning", "target_hour": 20},
        headers=alice_headers,
    )
    assert create_res.status_code == 201
    habit_id = create_res.json()["id"]

    # Bob cannot read, update, or archive Alice's habit
    assert client.get(f"/habits/{habit_id}", headers=bob_headers).status_code == 403
    assert (
        client.patch(
            f"/habits/{habit_id}", json={"name": "Hacked"}, headers=bob_headers
        ).status_code
        == 403
    )
    assert client.delete(f"/habits/{habit_id}", headers=bob_headers).status_code == 403

    # Alice updates and archives her habit
    patch_res = client.patch(
        f"/habits/{habit_id}", json={"name": "Read 20 Pages"}, headers=alice_headers
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["name"] == "Read 20 Pages"

    archive_res = client.delete(f"/habits/{habit_id}", headers=alice_headers)
    assert archive_res.status_code == 200
    assert archive_res.json()["archived"] is True

    # Archived habit is hidden by default, shown with include_archived=true
    assert client.get("/habits", headers=alice_headers).json() == []
    all_habits = client.get(
        "/habits?include_archived=true", headers=alice_headers
    ).json()
    assert len(all_habits) == 1


def test_check_ins_and_stats(client):
    alice_headers = register_and_login(client, "alice@example.com")
    bob_headers = register_and_login(client, "bob@example.com")

    habit_id = client.post(
        "/habits",
        json={"name": "Workout", "category": "Fitness"},
        headers=alice_headers,
    ).json()["id"]

    today = datetime.datetime.now(datetime.timezone.utc).date()
    yesterday = today - datetime.timedelta(days=1)
    tomorrow = today + datetime.timedelta(days=1)

    # Create check-in as missed, then update same date to done
    res1 = client.post(
        f"/habits/{habit_id}/check-ins",
        json={"date": str(today), "status": "missed"},
        headers=alice_headers,
    )
    assert res1.status_code == 200
    assert res1.json()["completed_at"] is None

    res2 = client.post(
        f"/habits/{habit_id}/check-ins",
        json={"date": str(today), "status": "done"},
        headers=alice_headers,
    )
    assert res2.status_code == 200
    assert res2.json()["status"] == "done"
    assert res2.json()["completed_at"] is not None

    # Add yesterday as done
    res_yest = client.post(
        f"/habits/{habit_id}/check-ins",
        json={"date": str(yesterday), "status": "done"},
        headers=alice_headers,
    )
    assert res_yest.status_code == 200

    # Reject future date and other user's check-in
    assert (
        client.post(
            f"/habits/{habit_id}/check-ins",
            json={"date": str(tomorrow), "status": "done"},
            headers=alice_headers,
        ).status_code
        == 400
    )
    assert (
        client.post(
            f"/habits/{habit_id}/check-ins",
            json={"date": str(today), "status": "done"},
            headers=bob_headers,
        ).status_code
        == 403
    )

    # List check-ins in date range & verify stats
    list_res = client.get(
        f"/habits/{habit_id}/check-ins?start_date={yesterday}&end_date={today}",
        headers=alice_headers,
    )
    assert list_res.status_code == 200
    assert len(list_res.json()) == 2

    stats_res = client.get(f"/habits/{habit_id}/stats", headers=alice_headers)
    assert stats_res.status_code == 200
    assert stats_res.json() == {
        "habit_id": habit_id,
        "current_streak": 2,
        "longest_streak": 2,
        "completion_rate": 1.0,
    }
