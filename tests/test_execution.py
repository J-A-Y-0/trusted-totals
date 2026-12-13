import pytest

from execution import Executor, RAW_OUTCOMES, VIEW_NAMES


@pytest.fixture(scope="module")
def ex(fixture_db):
    made = {m: Executor(m, fixture_db["db"]) for m in ("flights", "views_raw", "views_only")}
    yield made
    for e in made.values():
        e.close()


def test_views_exist_and_match_reference_definitions(ex):
    raw = ex["flights"].run("SELECT 100.0 * SUM(Cancelled = 0 AND Diverted = 0 AND COALESCE(ArrDel15, 0) = 0) "
                            "/ COUNT(*) FROM flights WHERE FlightDate LIKE '2025-03%'")[0][0][0]
    view = ex["views_only"].run("SELECT 100.0 * SUM(on_time) / COUNT(*) FROM flight_outcomes WHERE month = '2025-03'")
    assert view[1] is None and view[0][0][0] == pytest.approx(raw)
    assert set(VIEW_NAMES) == {"flight_outcomes", "carrier_month_delay_causes", "national_month_delay_causes",
                               "airport_month_arrivals"}


def test_flights_mode_sees_only_the_raw_table(ex):
    assert ex["flights"].run("SELECT COUNT(*) FROM flights")[1] is None
    rows, err, detail = ex["flights"].run("SELECT COUNT(*) FROM flight_outcomes")
    assert err == "sql_error" and "no such table" in detail


def test_views_raw_mode_sees_both(ex):
    assert ex["views_raw"].run("SELECT COUNT(*) FROM flights")[1] is None
    assert ex["views_raw"].run("SELECT SUM(scheduled_operations) FROM national_month_delay_causes")[1] is None


def test_arm_b_detects_raw_outcome_columns_even_with_views_or_aliased_ctes(ex):
    b = ex["views_raw"]
    for sql in ("SELECT SUM(Cancelled) FROM flights",
                "SELECT (SELECT SUM(Cancelled) FROM flights) + SUM(on_time) FROM flight_outcomes",
                "WITH flight_outcomes AS (SELECT Cancelled FROM flights) SELECT SUM(Cancelled) FROM flight_outcomes"):
        for _ in range(2):
            result, bypass = b.run_with_bypass(sql)
            assert result[1] is None and bypass
    for sql in ("SELECT SUM(on_time) FROM flight_outcomes", "SELECT COUNT(*) FROM flights",
                "SELECT COUNT(FlightDate) FROM flights", "SELECT 'Cancelled'"):
        assert b.run_with_bypass(sql)[1] is False


def test_arm_c_hides_raw_outcomes_from_all_views(ex):
    for view in VIEW_NAMES:
        cols = {r[1] for r in ex["views_only"].shadow.execute(f"PRAGMA table_info({view})")}
        assert cols and not cols & RAW_OUTCOMES


@pytest.mark.parametrize("sql", [
    "SELECT COUNT(*) FROM flights",
    "SELECT FlightDate FROM flights LIMIT 1",
    "SELECT COUNT(*) FROM main.flights",
    "SELECT o.month FROM flight_outcomes o JOIN flights f ON f.FlightDate = o.FlightDate LIMIT 1",
    "SELECT * FROM (SELECT Cancelled FROM flights) LIMIT 1",
    # A CTE named like a view reports that name as the authorizer's source; the shadow prepare stops it.
    "WITH flight_outcomes AS (SELECT * FROM flights) SELECT COUNT(*) FROM flight_outcomes",
    "WITH flight_outcomes AS (SELECT Cancelled AS on_time FROM flights) SELECT SUM(on_time) FROM flight_outcomes",
    "SELECT name FROM sqlite_master",
    "SELECT * FROM pragma_table_info('flights')",
])
def test_views_only_refuses_any_read_of_the_raw_table(ex, sql):
    rows, err, _ = ex["views_only"].run(sql)
    assert rows is None and err in ("auth_denied", "sql_error")
    assert err == "auth_denied" or "no such" in (_ or "")


def test_views_only_allows_views(ex):
    for sql in ("SELECT COUNT(*) FROM flight_outcomes",
                "SELECT SUM(scheduled_arrivals) FROM airport_month_arrivals WHERE airport = 'ATL'",
                "WITH x AS (SELECT month, SUM(on_time) n FROM flight_outcomes GROUP BY month) SELECT COUNT(*) FROM x",
                "SELECT carrier_pct FROM national_month_delay_causes WHERE month = '2025-01'"):
        rows, err, _ = ex["views_only"].run(sql)
        assert err is None and rows, sql


@pytest.mark.parametrize("mode", ["flights", "views_raw", "views_only"])
def test_policy_errors(ex, mode):
    e = ex[mode]
    assert e.run("PRAGMA table_info(flights)")[1] == "auth_denied"
    assert e.run("DELETE FROM flights")[1] in ("auth_denied", "sql_error")
    assert e.run("SELECT 1; SELECT 2")[1] == "multiple_statements"
    assert e.run("")[1] == "sql_size_or_type"
    assert e.run(None)[1] == "sql_size_or_type"
    assert e.run("SELECT 1 FROM flight_outcomes" if mode != "flights" else "SELECT 1 FROM flights")[1] == "row_limit"
    rows, err, detail = e.run("SELEC 1")
    assert err == "sql_error" and "syntax" in detail


def test_timeout(fixture_db):
    e = Executor("flights", fixture_db["db"], timeout=0.3)
    sql = "WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n) SELECT COUNT(*) FROM n"
    assert e.run(sql)[1] == "timeout"
    e.close()
