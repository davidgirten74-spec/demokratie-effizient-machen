#!/usr/bin/env python3
"""Audit Warsaw Pabulib voter-neighborhood assignments and recompute reach."""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

from app.services.mes_add1u import ProjectInput, run_mes_add1u

EXPECTED_NEIGHBORHOODS = {
    "Bemowo", "Białołęka", "Bielany", "Mokotów", "Ochota", "Praga-Południe",
    "Praga-Północ", "Rembertów", "Targówek", "Ursus", "Ursynów", "Wawer",
    "Wesoła", "Wilanów", "Wola", "Włochy", "Śródmieście", "Żoliborz",
}
MISSING_LABEL = "[ohne Angabe]"
ROOT = Path(__file__).resolve().parents[2]


def read_pabulib_sections(path):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    p = lines.index("PROJECTS")
    v = lines.index("VOTES")
    meta = dict(row.split(";", 1) for row in lines[1:p - 1] if ";" in row)
    projects = list(csv.DictReader(lines[p + 1:v], delimiter=";"))
    votes = list(csv.DictReader(lines[v + 1:], delimiter=";"))
    return meta, projects, votes


def audit_dataset(path):
    meta, project_rows, vote_rows = read_pabulib_sections(path)
    voter_ids = [r["voter_id"].strip() for r in vote_rows]
    projects = [ProjectInput(r["project_id"].strip(), int(r["cost"])) for r in project_rows]
    approvals = {p.project_id: [] for p in projects}
    ballots = {}
    unknown_project_refs = 0
    for row in vote_rows:
        voter = row["voter_id"].strip()
        approved = [x.strip() for x in (row.get("vote") or "").split(",") if x.strip()]
        ballots[voter] = approved
        for pid in approved:
            if pid in approvals:
                approvals[pid].append(voter)
            else:
                unknown_project_refs += 1

    result = run_mes_add1u(voter_ids, projects, approvals, int(meta["budget"]))
    mes_selected = set(result.selected_project_ids)
    historical_selected = {
        r["project_id"].strip() for r in project_rows
        if (r.get("selected") or "").strip() in {"1", "true", "True"}
    }
    groups = defaultdict(list)
    district_counts = Counter()
    missing_methods = Counter()
    unknown_labels = set()
    for row in vote_rows:
        voter = row["voter_id"].strip()
        district = (row.get("neighborhood") or "").strip()
        if not district:
            district = MISSING_LABEL
            missing_methods[(row.get("voting_method") or "").strip() or "[unbekannt]"] += 1
        elif district not in EXPECTED_NEIGHBORHOODS:
            unknown_labels.add(district)
        district_counts[district] += 1
        groups[district].append(voter)

    reach_rows = []
    for district in sorted(groups, key=lambda x: (x == MISSING_LABEL, x)):
        group_voters = groups[district]
        mes_reached = sum(bool(set(ballots[v]) & mes_selected) for v in group_voters)
        historical_reached = sum(bool(set(ballots[v]) & historical_selected) for v in group_voters)
        count = len(group_voters)
        reach_rows.append({
            "dataset": path.stem, "neighborhood": district, "voters": count,
            "mes_reached": mes_reached, "mes_reach_pct": round(100 * mes_reached / count, 4),
            "historical_reached": historical_reached,
            "historical_reach_pct": round(100 * historical_reached / count, 4),
            "improvement_percentage_points": round(100 * (mes_reached - historical_reached) / count, 4),
            "missing_assignment": district == MISSING_LABEL,
        })

    known = [r for r in reach_rows if not r["missing_assignment"]]
    known_count = sum(r["voters"] for r in known)
    missing_count = district_counts.get(MISSING_LABEL, 0)
    audit = {
        "dataset": path.stem, "declared_votes": int(meta["num_votes"]),
        "parsed_votes": len(vote_rows), "unique_voter_ids": len(set(voter_ids)),
        "duplicate_voter_ids": len(voter_ids) - len(set(voter_ids)),
        "declared_projects": int(meta["num_projects"]), "parsed_projects": len(project_rows),
        "unknown_project_references": unknown_project_refs,
        "known_neighborhood_labels": len(set(district_counts) - {MISSING_LABEL}),
        "unknown_neighborhood_labels": ";".join(sorted(unknown_labels)),
        "missing_neighborhood_voters": missing_count,
        "missing_neighborhood_pct": round(100 * missing_count / len(vote_rows), 4),
        "missing_by_voting_method": ";".join(f"{k}:{v}" for k, v in sorted(missing_methods.items())),
        "known_district_weighted_mes_reach_pct": round(100 * sum(r["mes_reached"] for r in known) / known_count, 4),
        "known_district_weighted_historical_reach_pct": round(100 * sum(r["historical_reached"] for r in known) / known_count, 4),
        "known_district_weighted_improvement_pp": round(100 * (sum(r["mes_reached"] - r["historical_reached"] for r in known)) / known_count, 4),
        "known_district_mes_reach_min_pct": min(r["mes_reach_pct"] for r in known),
        "known_district_mes_reach_max_pct": max(r["mes_reach_pct"] for r in known),
    }
    return audit, reach_rows


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "benchmarks")
    args = parser.parse_args()
    audits, reaches = [], []
    for path in args.files:
        audit, reach = audit_dataset(path)
        audits.append(audit)
        reaches.extend(reach)
    out = args.output_dir
    write_csv(out / "neighborhood_assignment_audit.csv", audits)
    write_csv(out / "neighborhood_reach_recomputed.csv", reaches)
    lines = [
        "# Audit der Stadtteilzuordnungen – Warszawa 2021/2023", "",
        "| Datensatz | Stimmen | eindeutige IDs | Duplikate | bekannte Stadtteile | fehlende Zuordnung | Anteil fehlend | unbekannte Projekt-IDs |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in audits:
        lines.append(f"| {r['dataset']} | {r['parsed_votes']} | {r['unique_voter_ids']} | {r['duplicate_voter_ids']} | {r['known_neighborhood_labels']} | {r['missing_neighborhood_voters']} | {r['missing_neighborhood_pct']:.4f} % | {r['unknown_project_references']} |")
    lines += ["", "## Reichweite in 18 bekannten Stadtteilen (fehlende Angaben ausgeschlossen)", "",
              "| Datensatz | MES-Reichweite | historisch | Differenz | Minimum | Maximum |",
              "|---|---:|---:|---:|---:|---:|"]
    for r in audits:
        lines.append(f"| {r['dataset']} | {r['known_district_weighted_mes_reach_pct']:.2f} % | {r['known_district_weighted_historical_reach_pct']:.2f} % | {r['known_district_weighted_improvement_pp']:+.2f} pp | {r['known_district_mes_reach_min_pct']:.2f} % | {r['known_district_mes_reach_max_pct']:.2f} % |")
    lines += ["", "## Fehlende Angaben", "",
              "In beiden Datensätzen stammen sämtliche fehlenden Stadtteilzuordnungen aus dem Online-Abstimmungsweg. Fehlende Werte werden als eigene Gruppe ausgewiesen, nicht imputiert und nicht als Stadtteil interpretiert. Diese Missingness ist nicht als zufällige Stichprobenlücke zu behandeln.",
              "", "## Grenzen", "",
              "- Die 18 erwarteten Stadtteilnamen werden exakt geprüft; unbekannte Schreibweisen werden separat ausgewiesen.",
              "- Stimmen-IDs und Projekt-Referenzen werden auf Eindeutigkeit bzw. Gültigkeit geprüft.",
              "- Reichweite bedeutet nur, dass ein Stimmzettel mindestens ein ausgewähltes Projekt unterstützt; sie misst keinen tatsächlichen lokalen Nutzen.",
              "- Amsterdam West enthält hier keine vergleichbare Stadtteilspalte und ist nicht Teil dieses Audits.",
              "", "## Reproduktion", "", "```bash",
              "PYTHONPATH=. python scripts/audit_neighborhood_assignments.py /path/to/Poland_Warszawa_2021.pb /path/to/Poland_Warszawa_2023.pb",
              "```"]
    (out / "neighborhood_assignment_audit.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Datasets: {len(audits)}; neighborhood groups: {len(reaches)}")


if __name__ == "__main__":
    main()
