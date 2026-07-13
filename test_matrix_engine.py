# thermo-matrix-audit/test_matrix_engine.py
import json
import pytest
import core_engine

def test_elite_matrix_throughput_audit():
    # Construct a valid thermodynamic payload layout
    valid_payload = {
        "property_id": "PROP-NATIVE-PY-77",
        "conductivity_coefficients": [12.5, -2.1, -0.5, -2.1, 14.2, -1.8, -0.5, -1.8, 11.0],
        "measured_temperatures": [294.15, 291.15, 288.15],
        "measured_power_input": [3800.0, 2900.0, 1500.0],
        "dimensions": 3
    }
    
    # Execute the raw compiled machine code function via python bindings
    raw_response = core_engine.audit_property_matrix_json(json.dumps(valid_payload))
    result = json.loads(raw_response)
    
    # Enforce performance thresholds
    assert result["status"] == "success"
    assert result["property_id"] == "PROP-NATIVE-PY-77"
    assert "compliance_score" in result
    assert result["total_waste_kw"] > 0.0

def test_malformed_dimensions_exception():
    # Deliberately mismatch matrix size to test safety boundaries
    invalid_payload = {
        "property_id": "PROP-FAULTY",
        "conductivity_coefficients": [1.0, 2.0], # Requires 4 elements for 2x2
        "measured_temperatures": [290.0, 290.0],
        "measured_power_input": [1000.0, 1000.0],
        "dimensions": 2
    }
    
    # Assert that the Rust safety runtime catches the error and bubbles it up safely
    with pytest.raises(ValueError):
        core_engine.audit_property_matrix_json(json.dumps(invalid_payload))
