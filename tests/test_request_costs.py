import pytest

from request_costs import SpendLimitReached, RequestCosts


def test_reserve_settle_and_cap(tmp_path):
    led = RequestCosts(tmp_path / "request_costs.json", cap_nano=1_000)
    a = led.reserve("r", "m", "k1", 400)
    led.settle(a, 100)
    b = led.reserve("r", "m", "k2", 800)  # 100 settled + 800 reserved = 900 <= 1000
    with pytest.raises(SpendLimitReached):
        led.reserve("r", "m", "k3", 200)  # 900 + 200 > 1000
    led.settle(b, 50)
    led.reserve("r", "m", "k4", 800)       # 150 + 800 fits
    t = led.totals()
    assert t["settled_nano_usd"] == 150 and t["open_reserved_nano_usd"] == 800 and t["requests"] == 3
    with pytest.raises(ValueError):
        led.settle(a, 1)


def test_unsettled_reservations_survive_a_restart(tmp_path):
    path = tmp_path / "request_costs.json"
    RequestCosts(path, cap_nano=1_000).reserve("r", "m", "k", 900)
    with pytest.raises(SpendLimitReached):
        RequestCosts(path, cap_nano=1_000).reserve("r", "m", "k2", 200)


def test_cap_cannot_change_silently(tmp_path):
    path = tmp_path / "request_costs.json"
    RequestCosts(path, cap_nano=1_000)
    with pytest.raises(ValueError):
        RequestCosts(path, cap_nano=2_000)


def test_run_stops_at_the_cap_and_prints_spend(fixture_db, tmp_path, capsys):
    import run
    code = run.main(["--mock", "--run", "mid-c2-heldout", "--db", str(fixture_db["db"]), "--controls",
                     str(fixture_db["controls"]), "--base", str(tmp_path), "--cap-usd", "0.05",
                     "--reference-cache", str(tmp_path / "cache.json")])
    out = capsys.readouterr().out
    assert code == 3 and "STOPPED mid-c2-heldout" in out and "spend so far" in out
    t = RequestCosts(tmp_path / "request_costs.json", cap_nano=50_000_000).totals()
    assert t["settled_nano_usd"] + t["open_reserved_nano_usd"] <= 50_000_000
