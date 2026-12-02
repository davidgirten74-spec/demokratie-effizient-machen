from scripts.audit_neighborhood_assignments import EXPECTED_NEIGHBORHOODS, MISSING_LABEL


def test_expected_neighborhood_catalog_has_18_unique_names():
    assert len(EXPECTED_NEIGHBORHOODS) == 18
    assert len({name.casefold() for name in EXPECTED_NEIGHBORHOODS}) == 18
    assert MISSING_LABEL not in EXPECTED_NEIGHBORHOODS
