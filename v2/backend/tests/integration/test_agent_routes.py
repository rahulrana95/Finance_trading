"""The options agent's API: its snapshot and the kill switch."""

from tests.conftest import ClientFactory

SWITCH = "/api/agent/kill-switch"
TOKEN = "owner-secret"  # noqa: S105 - a test value
OWNER = {"X-Steady-Admin": TOKEN}


def test_before_the_first_run_the_agent_is_starting(make_client: ClientFactory):
    client = make_client(None)
    assert client.get("/api/agent").json() == {"status": "starting", "killSwitch": False}


def test_after_a_run_the_snapshot_is_served(make_client: ClientFactory):
    client = make_client(None)
    client.app.state.agent.cycle()  # type: ignore[attr-defined]
    body = client.get("/api/agent").json()
    assert body["status"] == "waiting"
    assert body["killSwitch"] is False
    assert body["startDay"] == "2026-12-07"


def test_anyone_may_stop_new_trades_but_only_the_owner_may_resume(make_client: ClientFactory):
    client = make_client(None, admin_token=TOKEN)
    assert client.post(SWITCH, json={"on": True}).json() == {"on": True}
    refused = client.post(SWITCH, json={"on": False})
    assert (refused.status_code, refused.json()["detail"]) == (
        403,
        "Only the owner can turn the kill switch off",
    )
    wrong = client.post(SWITCH, json={"on": False}, headers={"X-Steady-Admin": "guess"})
    assert wrong.status_code == 403
    assert client.get("/api/agent").json()["killSwitch"] is True
    assert client.post(SWITCH, json={"on": False}, headers=OWNER).json() == {"on": False}


def test_without_an_owner_token_set_the_switch_cannot_be_turned_off(make_client: ClientFactory):
    client = make_client(None)
    assert client.post(SWITCH, json={"on": False}, headers=OWNER).status_code == 403
    assert client.post(SWITCH, json={"on": "maybe"}).status_code == 422
