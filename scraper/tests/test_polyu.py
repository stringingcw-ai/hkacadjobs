"""PolyU's job site since 21/22 Dec 2026: a JavaScript app that reads JSON from
/api/external-advertisements. Listings per category, job ids that stay the same, and
each new job's description from its detail feed."""
from datetime import date

import pytest

import core
from sites import polyu


def listing(*jobs, project=False):
    return {"category": "x", "showProjectTitle": project, "departments": [], "filters": [], "jobs": list(jobs)}


def job(refno, position, close, dept="Department of Applied Mathematics", **kw):
    return {"refno": refno, "reference": refno, "department": dept, "position": position + " ",
            "closeDateDescription": close, **kw}


DETAIL = {"available": True, "job": {
    "refno": "261218007", "position": "Assistant Professor", "postingDate": "18 December 2026",
    "description": "<p>The Department invites applications for <strong>Assistant Professor</strong>.</p>"
                   "<p>Applicants should have a PhD.</p>",
    "remuneration": "<p><strong>Conditions of Service</strong></p><p>A highly competitive salary.</p>",
    "extraDescription": "<p>Consideration of applications will commence on 28 December 2026.</p>",
}}


@pytest.fixture
def feed(monkeypatch):
    """PolyU's API with canned answers; records the paths asked for."""
    monkeypatch.setattr(core, "TODAY", date(2026, 12, 22))
    answers, asked = {}, []

    def get_json(path, params=None):
        key = path if not params else f"{path}?job={params['job']}"
        asked.append(key)
        answer = answers.get(key, listing())
        if isinstance(answer, Exception):
            raise answer
        return answer
    monkeypatch.setattr(polyu, "get_json", get_json)
    return answers, asked


def test_listings_become_jobs_with_the_ids_the_old_pages_gave(feed):
    answers, asked = feed
    answers["listings/academic"] = listing(job("261218007", "Assistant Professor", "28 December 2026"))
    answers["listings/research"] = listing(
        job("261221008", "Research Associate", "15 January 2027", projectTitle="Drone delivery networks"),
        job("261218007", "Assistant Professor", "28 December 2026"),        # listed twice: kept once
        project=True)
    answers["job?job=261218007"] = DETAIL
    jobs = {j["id"]: j for j in polyu.scrape_polyu()}
    assert set(jobs) == {"POLYU-261218007", "POLYU-261221008"}
    a = jobs["POLYU-261218007"]
    assert a["reference"] == "261218007" and a["title"] == "Assistant Professor"
    assert a["deadline"] == "2026-12-28" and a["date_posted"] == "2026-12-18"
    assert a["apply_url"] == "https://jobs.polyu.edu.hk/job_detail?job=261218007"
    assert a["description"].split("\n") == [
        "The Department invites applications for Assistant Professor.", "Applicants should have a PhD.", "",
        "Conditions of Service", "A highly competitive salary.", "",
        "Consideration of applications will commence on 28 December 2026."]
    # No detail feed for the research job: the listing's text stands in
    assert jobs["POLYU-261221008"]["description"] == (
        "Research Associate — Project: Drone delivery networks (Department of Applied Mathematics). "
        "See application link for full details.")
    assert [p for p in asked if p.startswith("listings/")] == [f"listings/{c}" for c in polyu.CATEGORIES]


def test_jobs_closed_more_than_14_days_ago_are_left_out(feed):
    answers, _ = feed
    answers["listings/research"] = listing(job("1", "Research Assistant", "1 December 2026"),
                                           job("2", "Research Assistant II", "10 December 2026"))
    assert [j["id"] for j in polyu.scrape_polyu()] == ["POLYU-2"]


def test_a_job_with_a_summary_keeps_it_without_reading_its_page(feed, monkeypatch):
    answers, asked = feed
    summary = "**Duties**\n• Teach applied mathematics\n• Supervise research students and publish widely"
    monkeypatch.setitem(core._existing_descriptions, "POLYU-261218007", summary)
    monkeypatch.setitem(core._previous_rows, "POLYU-261218007", {"date_posted": "2026-12-18"})
    answers["listings/academic"] = listing(job("261218007", "Assistant Professor", "28 December 2026"))
    [j] = polyu.scrape_polyu()
    assert j["description"] == summary and j["date_posted"] == "2026-12-18"
    assert not [p for p in asked if p.startswith("job?")]


def test_a_category_that_fails_doesnt_stop_the_others(feed, capsys):
    answers, _ = feed
    answers["listings/deans_heads"] = RuntimeError("503 Service Unavailable")
    answers["listings/rap"] = listing(job("261216008", "Research Assistant Professor", "11 January 2027"))
    assert [j["id"] for j in polyu.scrape_polyu()] == ["POLYU-261216008"]
    assert "PolyU deans_heads listing failed: 503 Service Unavailable" in capsys.readouterr().out


def test_an_unavailable_or_failing_detail_feed_gives_no_description(feed):
    answers, _ = feed
    answers["job?job=1"] = {"available": False, "job": None}
    answers["job?job=2"] = RuntimeError("timeout")
    assert polyu.scrape_polyu_detail("1") == ("", "")
    assert polyu.scrape_polyu_detail("2") == ("", "")


def test_get_json_raises_when_the_api_says_it_failed(monkeypatch):
    class Resp:
        def raise_for_status(self):
            pass

        def json(self):
            return {"success": False, "message": "maintenance", "data": None}
    monkeypatch.setattr(polyu.requests, "get", lambda *a, **k: Resp())
    with pytest.raises(RuntimeError, match="maintenance"):
        polyu.get_json("listings/academic")
