import os
os.environ["DATABASE_URL"] = "sqlite:///./test_demokratie.db"

import hashlib
import json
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

    manual = client.post(f"/processes/{pid}/ballots", json={
        "voter_key": "manual-test-0001", "approved_project_ids": [p1]
    })
    assert manual.status_code == 201
    assert client.post(f"/processes/{pid}/ballots", json={
        "voter_key": "SIM-forbidden-manual", "approved_project_ids": [p1]
    }).status_code == 422

    dashboard = client.get(f"/processes/{pid}/results").json()
    assert dashboard["total_ballots"] == 251
    assert dashboard["simulated_ballots"] == 250
    assert dashboard["real_ballots"] == 1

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
    assert result["result"]["voters"] == 251

    again = client.post(f"/processes/{pid}/result").json()
    assert again["reused_existing_run"] is True
    assert again["audit_run_id"] == result["audit_run_id"]

    audit = client.get(f"/processes/{pid}/audit").json()
    canonical = json.dumps(audit["snapshot"], ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    assert hashlib.sha256(canonical.encode()).hexdigest() == audit["snapshot_sha256"]
    assert audit["integrity"] == {"snapshot_hash_valid": True, "result_hash_valid": True}
    assert audit["snapshot"]["algorithm"]["parameters"]["tie_break_rule"] == "stable_input_order"
    assert audit["snapshot"]["algorithm"]["parameters"]["money_unit"] if "money_unit" in audit["snapshot"]["algorithm"]["parameters"] else audit["snapshot"]["algorithm"]["parameters"]["budget_currency_units"] == 10000


def test_fractional_currency_values_are_rejected_at_input():
    process = client.post("/processes", json={"title": "Fractional budget", "budget": "100.50"})
    assert process.status_code == 422
    process = client.post("/processes", json={"title": "Whole budget", "budget": "100"})
    pid = process.json()["id"]
    fractional_project = client.post(
        f"/processes/{pid}/projects", json={"title": "Fractional cost", "cost": "10.25"}
    )
    assert fractional_project.status_code == 422
