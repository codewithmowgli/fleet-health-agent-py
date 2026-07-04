import json
import pytest
from app.tools.vehicle_lookup_tool import lookup_vehicle
from app.tools.warranty_check_tool import check_warranty
from app.tools.service_history_tool import get_service_history


def invoke(tool_func, **kwargs):
    return tool_func.invoke(kwargs)


class TestVehicleLookup:

    def test_known_vehicle_found(self):
        result = json.loads(invoke(lookup_vehicle, vehicle_id="LUC-001"))
        assert result["found"] is True
        assert result["model"] == "Lucid Air Grand Touring"
        assert result["year"] == 2023

    def test_unknown_vehicle_not_found(self):
        result = json.loads(invoke(lookup_vehicle, vehicle_id="LUC-999"))
        assert result["found"] is False

    def test_all_eight_vehicles_exist(self):
        for i in range(1, 9):
            result = json.loads(invoke(lookup_vehicle, vehicle_id=f"LUC-00{i}"))
            assert result["found"] is True

    def test_lucid_gravity_vehicles(self):
        for vid in ["LUC-005", "LUC-006"]:
            result = json.loads(invoke(lookup_vehicle, vehicle_id=vid))
            assert "Gravity" in result["model"]

    def test_case_insensitive(self):
        result = json.loads(invoke(lookup_vehicle, vehicle_id="luc-001"))
        assert result["found"] is True


class TestWarrantyCheck:

    def test_new_vehicle_under_warranty(self):
        result = json.loads(invoke(check_warranty, vehicle_id="LUC-004"))
        assert result["underWarranty"] is True

    def test_old_vehicle_warranty_expired(self):
        result = json.loads(invoke(check_warranty, vehicle_id="LUC-008"))
        assert result["underWarranty"] is False

    def test_warranty_has_expiry_date(self):
        result = json.loads(invoke(check_warranty, vehicle_id="LUC-001"))
        assert "warrantyExpiry" in result
        assert result["warrantyExpiry"] != ""


class TestServiceHistory:

    def test_high_mileage_vehicle_has_many_services(self):
        result = json.loads(invoke(get_service_history, vehicle_id="LUC-008"))
        assert result["totalServices"] >= 10

    def test_new_vehicle_has_few_services(self):
        result = json.loads(invoke(get_service_history, vehicle_id="LUC-004"))
        assert result["totalServices"] <= 3

    def test_recurring_issues_detected(self):
        result = json.loads(invoke(get_service_history, vehicle_id="LUC-007"))
        assert len(result["recurringIssues"]) > 0

    def test_clean_vehicle_no_recurring_issues(self):
        result = json.loads(invoke(get_service_history, vehicle_id="LUC-001"))
        assert result["recurringIssues"] == []
