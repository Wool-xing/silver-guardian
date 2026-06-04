"""Unit tests for medication intelligence — drug interactions, adherence."""
from app.services.medication_intelligence import check_interactions


class TestDrugInteractions:
    def test_known_interaction(self):
        warnings = check_interactions(["华法林", "阿司匹林"])
        assert len(warnings) >= 1
        assert "出血" in warnings[0]["warning"]

    def test_acei_diuretic(self):
        warnings = check_interactions(["ACEI", "保钾利尿剂"])
        assert len(warnings) >= 1

    def test_no_interaction(self):
        warnings = check_interactions(["阿司匹林", "维生素C"])
        assert len(warnings) == 0

    def test_single_drug_no_warning(self):
        warnings = check_interactions(["阿司匹林"])
        assert len(warnings) == 0

    def test_empty_list(self):
        warnings = check_interactions([])
        assert len(warnings) == 0

    def test_three_drugs(self):
        warnings = check_interactions(["华法林", "阿司匹林", "布洛芬"])
        assert len(warnings) >= 1
