import os
os.environ["DATABASE_URL"] = "sqlite:///./test_demokratie.db"

import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from fastapi.testclient import TestClient
from app.main import app
from app.db import Base, engine

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)
client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_full_demo_flow_with_bulk_simulation_and_audited_allocation():
    process = client.post("/processes", json={
        "title": "Bürgerbudget Test", "budget": "10000", "currency": "EUR"
    })
    assert process.status_code == 201
    pid = process.json()["id"]

    a = client.post(f"/processes/{pid}/projects", json={"title": "Radweg", "cost": "4000"})
    b = client.post(f"/processes/{pid}/projects", json={"title": "Spielplatz", "cost": "3000"})
    assert a.status_code == b.status_code == 201
    p1, p2 = a.json()["id"], b.json()["id"]

    assert client.post(f"/processes/{pid}/open").status_code == 200
    simulated = client.post(f"/processes/{pid}/simulate?count=250&approval_probability=0.25")
    assert simulated.status_code == 200
    assert simulated.json()["simulated_ballots_added"] == 250

    assert client.post(f"/processes/{pid}/ballots", json={
        "voter_key": "SIM-forbidden-manual", "approved_project_ids": [p1]
    }).status_code == 422

    dashboard = client.get(f"/processes/{pid}/results").json()
    assert dashboard["total_ballots"] == 250
    assert dashboard["simulated_ballots"] == 250
    assert dashboard["real_ballots"] == 0

    assert client.post(f"/processes/{pid}/close").status_code == 200
    calculated = client.post(f"/processes/{pid}/result")
    assert calculated.status_code == 200
    result = calculated.json()
    assert result["algorithm_id"] == "MES+ADD1U"
    assert result["result"]["execution"]["engine"] in {"native_cpp", "numpy_fallback"}
    assert result["result"]["execution"]["python_version"]
    assert result["result"]["execution"]["numpy_version"]
    assert result["result"]["parameters"]["tie_break_rule"] == "stable_input_order"
    assert result["result"]["parameters"]["money_unit"] == "integer_currency_units"
    assert result["result"]["total_cost"] <= 10000
    assert result["result"]["ballot_source"]["classification"] == "synthetic_simulation"
    assert result["result"]["ballot_source"]["manual_test_ballots"] == 0
    assert result["result"]["ballot_source"]["synthetic_simulation_ballots"] == 250
    assert result["result"]["voters"] == 250

    dashboard_after_allocation = client.get(f"/processes/{pid}/results").json()
    allocation = dashboard_after_allocation["allocation"]
    assert dashboard_after_allocation["allocation_status"] == "calculated"
    assert allocation["algorithm_id"] == "MES+ADD1U"
    assert allocation["total_cost"] == result["result"]["total_cost"]
    assert allocation["budget_left"] == result["result"]["budget_left"]
    assert allocation["voters_reached"] == result["result"]["voters_reached"]
    assert allocation["projects"] == result["result"]["projects"]
    assert dashboard_after_allocation["allocation_audit"]["result_sha256"] == result["result_sha256"]

    again = client.post(f"/processes/{pid}/result").json()
    assert again["reused_existing_run"] is True
    assert again["audit_run_id"] == result["audit_run_id"]

    audit = client.get(f"/processes/{pid}/audit").json()
    canonical = json.dumps(audit["snapshot"], ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    assert hashlib.sha256(canonical.encode()).hexdigest() == audit["snapshot_sha256"]
    assert audit["integrity"] == {"snapshot_hash_valid": True, "result_hash_valid": True}
    assert audit["snapshot"]["algorithm"]["parameters"]["tie_break_rule"] == "stable_input_order"
    assert audit["snapshot"]["algorithm"]["parameters"]["budget_currency_units"] == 10000
    assert audit["snapshot"]["projects"][0]["category"] == "other"
    assert audit["snapshot"]["projects"][0]["size_class"] == "medium"


def test_fractional_currency_values_are_rejected_at_input():
    process = client.post("/processes", json={"title": "Fractional budget", "budget": "100.50"})
    assert process.status_code == 422
    process = client.post("/processes", json={"title": "Whole budget", "budget": "100"})
    pid = process.json()["id"]
    fractional_project = client.post(
        f"/processes/{pid}/projects", json={"title": "Fractional cost", "cost": "10.25"}
    )
    assert fractional_project.status_code == 422


def test_mixed_manual_and_synthetic_ballots_are_rejected_for_allocation():
    created = client.post("/processes", json={
        "title": "Getrennte Quellen", "budget": "100", "currency": "EUR"
    })
    pid = created.json()["id"]
    project_id = client.post(
        f"/processes/{pid}/projects",
        json={"title": "Demo-Projekt", "cost": "50"},
    ).json()["id"]
    assert client.post(f"/processes/{pid}/open").status_code == 200
    assert client.post(f"/processes/{pid}/ballots", json={
        "voter_key": "manual-test-001", "approved_project_ids": [project_id]
    }).status_code == 201
    assert client.post(f"/processes/{pid}/simulate?count=3&approval_probability=0.5").status_code == 200
    assert client.post(f"/processes/{pid}/close").status_code == 200

    response = client.post(f"/processes/{pid}/result")
    assert response.status_code == 409
    assert "cannot be mixed" in response.json()["detail"]
    assert client.get(f"/processes/{pid}/audit").status_code == 404


def test_synthetic_only_allocation_is_explicitly_labelled_in_audit():
    created = client.post("/processes", json={
        "title": "Nur synthetische Demo", "budget": "100", "currency": "EUR"
    })
    pid = created.json()["id"]
    client.post(
        f"/processes/{pid}/projects",
        json={"title": "Simulations-Projekt", "cost": "50"},
    )
    assert client.post(f"/processes/{pid}/open").status_code == 200
    simulated = client.post(
        f"/processes/{pid}/simulate?count=5&approval_probability=0.5"
    )
    assert simulated.status_code == 200
    assert client.post(f"/processes/{pid}/close").status_code == 200

    result = client.post(f"/processes/{pid}/result")
    assert result.status_code == 200
    source = result.json()["result"]["ballot_source"]
    assert source == {
        "classification": "synthetic_simulation",
        "manual_test_ballots": 0,
        "synthetic_simulation_ballots": 5,
        "mixed_sources_allowed": False,
    }
    audit = client.get(f"/processes/{pid}/audit")
    assert audit.status_code == 200
    assert audit.json()["snapshot"]["ballot_source"] == source


def test_manual_only_allocation_is_successfully_calculated_and_audited():
    process = client.post("/processes", json={
        "title": "Manuelle Teststimmen", "budget": "10000", "currency": "EUR"
    })
    assert process.status_code == 201
    pid = process.json()["id"]
    project = client.post(f"/processes/{pid}/projects", json={
        "title": "Manuelles Demo-Projekt", "cost": "4000"
    })
    assert project.status_code == 201
    project_id = project.json()["id"]

    assert client.post(f"/processes/{pid}/open").status_code == 200
    ballot = client.post(f"/processes/{pid}/ballots", json={
        "voter_key": "manual-test-only-001", "approved_project_ids": [project_id]
    })
    assert ballot.status_code == 201
    assert client.post(f"/processes/{pid}/close").status_code == 200

    calculated = client.post(f"/processes/{pid}/result")
    assert calculated.status_code == 200
    payload = calculated.json()
    assert payload["algorithm_id"] == "MES+ADD1U"
    source = payload["result"]["ballot_source"]
    assert source == {
        "classification": "manual_test",
        "manual_test_ballots": 1,
        "synthetic_simulation_ballots": 0,
        "mixed_sources_allowed": False,
    }
    audit = client.get(f"/processes/{pid}/audit")
    assert audit.status_code == 200
    assert audit.json()["snapshot"]["ballot_source"] == source
    assert audit.json()["integrity"] == {
        "snapshot_hash_valid": True, "result_hash_valid": True
    }


def test_bulk_project_import_is_atomic_and_preserves_input_order():
    process = client.post("/processes", json={
        "title": "Projektpaket", "budget": "1000000", "currency": "EUR"
    })
    pid = process.json()["id"]
    payload = {"projects": [
        {"title": "Schul-Tablets", "description": "Digitale Ausstattung", "cost": "85000", "category": "education", "size_class": "medium"},
        {"title": "Radweg", "description": "Sichere Verbindung", "cost": "230000", "category": "mobility", "size_class": "large"},
        {"title": "Jugendzentrum", "description": "Offener Treffpunkt", "cost": "280000", "category": "social", "size_class": "large"},
    ]}
    response = client.post(f"/processes/{pid}/projects/bulk", json=payload)
    assert response.status_code == 201
    assert [p["title"] for p in response.json()] == [
        "Schul-Tablets", "Radweg", "Jugendzentrum"
    ]
    assert [p["cost"] for p in response.json()] == ["85000.00", "230000.00", "280000.00"]
    listed = client.get(f"/processes/{pid}/projects").json()
    assert [p["title"] for p in listed] == ["Schul-Tablets", "Radweg", "Jugendzentrum"]
    assert len(listed) == 3
    assert [(p["category"], p["size_class"]) for p in listed] == [("education", "medium"), ("mobility", "large"), ("social", "large")]


def test_bulk_project_import_rejects_duplicate_titles_without_partial_write():
    process = client.post("/processes", json={
        "title": "Duplikatprüfung", "budget": "100000", "currency": "EUR"
    })
    pid = process.json()["id"]
    client.post(f"/processes/{pid}/projects", json={"title": "Vorhanden", "cost": "1000"})
    response = client.post(f"/processes/{pid}/projects/bulk", json={"projects": [
        {"title": "Neu", "cost": "2000"},
        {"title": "vorhanden", "cost": "3000"},
    ]})
    assert response.status_code == 422
    projects = client.get(f"/processes/{pid}/projects").json()
    assert [p["title"] for p in projects] == ["Vorhanden"]


def test_bulk_project_import_rejects_invalid_batch_and_non_draft_process():
    process = client.post("/processes", json={
        "title": "Validierung", "budget": "100000", "currency": "EUR"
    })
    pid = process.json()["id"]
    invalid = client.post(f"/processes/{pid}/projects/bulk", json={"projects": [
        {"title": "Gueltig", "cost": "1000"},
        {"title": "Dezimalbetrag", "cost": "10.50"},
    ]})
    assert invalid.status_code == 422
    assert client.get(f"/processes/{pid}/projects").json() == []

    project = client.post(f"/processes/{pid}/projects", json={
        "title": "Ein Projekt", "cost": "1000"
    })
    assert project.status_code == 201
    assert client.post(f"/processes/{pid}/open").status_code == 200
    locked = client.post(f"/processes/{pid}/projects/bulk", json={"projects": [
        {"title": "Zu spaet", "cost": "1000"}
    ]})
    assert locked.status_code == 409


def test_bulk_project_import_enforces_maximum_of_100_projects():
    process = client.post("/processes", json={
        "title": "Importlimit", "budget": "1000000", "currency": "EUR"
    })
    pid = process.json()["id"]
    projects = [{"title": f"Projekt {i:03d}", "cost": "1000"} for i in range(101)]
    response = client.post(f"/processes/{pid}/projects/bulk", json={"projects": projects})
    assert response.status_code == 422
    assert client.get(f"/processes/{pid}/projects").json() == []


def test_project_title_cannot_be_only_whitespace():
    process = client.post("/processes", json={
        "title": "Leere Titel", "budget": "10000", "currency": "EUR"
    })
    pid = process.json()["id"]
    response = client.post(f"/processes/{pid}/projects/bulk", json={"projects": [
        {"title": "   ", "cost": "1000"}
    ]})
    assert response.status_code == 422
    assert client.get(f"/processes/{pid}/projects").json() == []


def test_project_taxonomy_defaults_and_invalid_values():
    process = client.post("/processes", json={"title": "Taxonomie", "budget": "100000"})
    pid = process.json()["id"]
    defaulted = client.post(f"/processes/{pid}/projects", json={"title": "Ohne Metadaten", "cost": "1000"})
    assert defaulted.status_code == 201
    assert defaulted.json()["category"] == "other"
    assert defaulted.json()["size_class"] == "medium"
    invalid_category = client.post(f"/processes/{pid}/projects", json={"title": "Falsche Kategorie", "cost": "1000", "category": "politics"})
    invalid_size = client.post(f"/processes/{pid}/projects", json={"title": "Falsche Größe", "cost": "1000", "size_class": "huge"})
    assert invalid_category.status_code == 422
    assert invalid_size.status_code == 422
    assert len(client.get(f"/processes/{pid}/projects").json()) == 1


def test_single_project_creation_rejects_case_insensitive_duplicate_title():
    process = client.post("/processes", json={
        "title": "Einzelprojekt-Duplikate", "budget": "10000", "currency": "EUR"
    })
    pid = process.json()["id"]
    first = client.post(f"/processes/{pid}/projects", json={
        "title": "Sicherer Radweg", "cost": "1000"
    })
    duplicate = client.post(f"/processes/{pid}/projects", json={
        "title": "  sicherer RADWEG  ", "cost": "2000"
    })
    assert first.status_code == 201
    assert duplicate.status_code == 422
    assert duplicate.json()["detail"] == "Project title already exists in this process"
    projects = client.get(f"/processes/{pid}/projects").json()
    assert len(projects) == 1
    assert projects[0]["title"] == "Sicherer Radweg"


def test_project_generator_returns_varied_reproducible_preview_without_persisting():
    process = client.post("/processes", json={
        "title": "Generator-Demo", "budget": "1000000", "currency": "EUR"
    })
    pid = process.json()["id"]
    first = client.post(f"/processes/{pid}/projects/generate?count=36&seed=20261203")
    second = client.post(f"/processes/{pid}/projects/generate?count=36&seed=20261203")
    assert first.status_code == second.status_code == 200
    payload = first.json()
    assert payload == second.json()
    assert payload["synthetic_suggestions"] is True
    assert payload["seed"] == 20261203
    projects = payload["projects"]
    assert len(projects) == 36
    assert len({p["title"].casefold() for p in projects}) == 36
    assert len({p["category"] for p in projects}) >= 6
    assert all(p["cost"] > 0 and p["cost"] % 1000 == 0 for p in projects)
    assert client.get(f"/processes/{pid}/projects").json() == []
    imported = client.post(f"/processes/{pid}/projects/bulk", json={"projects": projects})
    assert imported.status_code == 201
    assert len(client.get(f"/processes/{pid}/projects").json()) == 36


def test_project_generator_rejects_non_draft_process_and_respects_existing_titles():
    process = client.post("/processes", json={
        "title": "Generator-Duplikate", "budget": "1000000", "currency": "EUR"
    })
    pid = process.json()["id"]
    first = client.post(f"/processes/{pid}/projects/generate?count=1&seed=17").json()
    title = first["projects"][0]["title"]
    created = client.post(f"/processes/{pid}/projects", json={
        "title": title, "cost": "1000"
    })
    assert created.status_code == 201
    regenerated = client.post(f"/processes/{pid}/projects/generate?count=1&seed=17")
    assert regenerated.status_code == 200
    assert regenerated.json()["projects"][0]["title"] != title
    assert client.post(f"/processes/{pid}/open").status_code == 200
    assert client.post(f"/processes/{pid}/projects/generate?count=1").status_code == 409


def test_mass_simulation_accepts_more_than_5000_ballots_in_atomic_batches():
    process = client.post("/processes", json={
        "title": "Skalierungstest", "budget": "100000", "currency": "EUR"
    })
    pid = process.json()["id"]
    project = client.post(f"/processes/{pid}/projects", json={
        "title": "Skalierungsprojekt", "cost": "1000"
    })
    assert project.status_code == 201
    assert client.post(f"/processes/{pid}/open").status_code == 200
    simulated = client.post(
        f"/processes/{pid}/simulate?count=5001&approval_probability=0.5&seed=12345"
    )
    assert simulated.status_code == 200
    payload = simulated.json()
    assert payload["simulated_ballots_added"] == 5001
    assert payload["seed"] == 12345
    assert payload["batch_size"] == 250
    assert payload["total_ballots_now"] == 5001
    dashboard = client.get(f"/processes/{pid}/results").json()
    assert dashboard["total_ballots"] == 5001
    assert dashboard["simulated_ballots"] == 5001
    assert dashboard["real_ballots"] == 0



def test_seeded_mass_simulation_reproduces_approval_distribution_and_voter_order():
    def run_seeded_process(title):
        process = client.post("/processes", json={
            "title": title, "budget": "100000", "currency": "EUR"
        })
        pid = process.json()["id"]
        project_ids = []
        for title in ("Radweg", "Spielplatz", "Trinkbrunnen", "Schulhof"):
            project = client.post(f"/processes/{pid}/projects", json={
                "title": title, "cost": "1000"
            })
            project_ids.append(project.json()["id"])
        assert client.post(f"/processes/{pid}/open").status_code == 200
        response = client.post(
            f"/processes/{pid}/simulate?count=250&approval_probability=0.35&seed=8675309"
        )
        assert response.status_code == 200
        result = client.get(f"/processes/{pid}/results").json()
        return [row["approvals"] for row in result["projects"]], response.json()["approval_edges_added"]

    first = run_seeded_process("Seed-Reproduzierbarkeit A")
    second = run_seeded_process("Seed-Reproduzierbarkeit B")
    assert first == second


def test_simulation_rejects_more_than_10000_ballots_without_partial_writes():
    process = client.post("/processes", json={
        "title": "Free-Tier-Limit", "budget": "100000", "currency": "EUR"
    })
    assert process.status_code == 201
    pid = process.json()["id"]
    project = client.post(f"/processes/{pid}/projects", json={
        "title": "Limitprojekt", "cost": "1000"
    })
    assert project.status_code == 201
    assert client.post(f"/processes/{pid}/open").status_code == 200

    rejected = client.post(
        f"/processes/{pid}/simulate?count=10001&approval_probability=0.5&seed=123"
    )
    assert rejected.status_code == 422
    dashboard = client.get(f"/processes/{pid}/results").json()
    assert dashboard["total_ballots"] == 0
    assert dashboard["simulated_ballots"] == 0


def test_simulation_accepts_10000_ballots_at_free_tier_limit():
    process = client.post("/processes", json={
        "title": "Free-Tier-Maximum", "budget": "100000", "currency": "EUR"
    })
    assert process.status_code == 201
    pid = process.json()["id"]
    bulk = client.post(f"/processes/{pid}/projects/bulk", json={
        "projects": [
            {
                "title": f"Testprojekt {index:03d}",
                "description": "Speicherlast-Test",
                "cost": "1000",
                "category": "other",
                "size_class": "small",
            }
            for index in range(100)
        ]
    })
    assert bulk.status_code == 201
    assert len(bulk.json()) == 100
    assert client.post(f"/processes/{pid}/open").status_code == 200

    simulated = client.post(
        f"/processes/{pid}/simulate?count=10000&approval_probability=0.25&seed=123"
    )
    assert simulated.status_code == 200
    payload = simulated.json()
    assert payload["simulated_ballots_added"] == 10000
    assert payload["total_ballots_now"] == 10000
    assert payload["approval_edges_added"] == 249637
    assert payload["batch_size"] == 250
    dashboard = client.get(f"/processes/{pid}/results").json()
    assert dashboard["total_ballots"] == 10000
    assert dashboard["simulated_ballots"] == 10000
    assert dashboard["approval_edges"] == 249637



def test_simulation_and_close_are_serialized_without_long_sqlite_busy_wait():
    process = client.post("/processes", json={
        "title": "Concurrent write safety", "budget": "10000", "currency": "EUR"
    })
    assert process.status_code == 201
    pid = process.json()["id"]
    project = client.post(f"/processes/{pid}/projects", json={
        "title": "Concurrency project", "cost": "1000"
    })
    assert project.status_code == 201
    assert client.post(f"/processes/{pid}/open").status_code == 200

    barrier = Barrier(2)

    def simulate():
        barrier.wait()
        return client.post(f"/processes/{pid}/simulate?count=500&approval_probability=0.25&seed=123")

    def close():
        barrier.wait()
        return client.post(f"/processes/{pid}/close")

    with ThreadPoolExecutor(max_workers=2) as pool:
        simulation_future = pool.submit(simulate)
        close_future = pool.submit(close)
        simulation_response = simulation_future.result(timeout=15)
        close_response = close_future.result(timeout=15)

    assert close_response.status_code == 200
    assert simulation_response.status_code in {200, 409}
    assert simulation_response.status_code != 500

    dashboard = client.get(f"/processes/{pid}/results").json()
    if simulation_response.status_code == 200:
        assert dashboard["simulated_ballots"] == 500
    else:
        assert dashboard["simulated_ballots"] == 0

    with engine.connect() as connection:
        assert connection.exec_driver_sql("PRAGMA busy_timeout").scalar_one() == 250


def test_manual_voter_key_is_trimmed_before_reserved_prefix_and_duplicate_checks():
    process = client.post("/processes", json={
        "title": "Voter-Key-Normalisierung", "budget": "10000", "currency": "EUR"
    })
    pid = process.json()["id"]
    project = client.post(f"/processes/{pid}/projects", json={
        "title": "Testprojekt", "cost": "1000"
    })
    project_id = project.json()["id"]
    assert client.post(f"/processes/{pid}/open").status_code == 200

    accepted = client.post(f"/processes/{pid}/ballots", json={
        "voter_key": "  manual-key-001  ",
        "approved_project_ids": [project_id],
    })
    assert accepted.status_code == 201

    duplicate = client.post(f"/processes/{pid}/ballots", json={
        "voter_key": "manual-key-001",
        "approved_project_ids": [project_id],
    })
    assert duplicate.status_code == 409

    reserved = client.post(f"/processes/{pid}/ballots", json={
        "voter_key": "  SIM-manual-key-001  ",
        "approved_project_ids": [project_id],
    })
    assert reserved.status_code == 422
