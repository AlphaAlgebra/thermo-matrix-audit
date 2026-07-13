// thermo-matrix-audit/core-engine/src/lib.rs
mod matrix;

use matrix::{execute_energy_matrix_audit, PropertyMatrixProfile};
use pyo3::prelude::*;
use pyo3::exceptions::PyValueError;

/// High-performance thermodynamic matrix entry point exposed directly to Python
#[pyfunction]
fn audit_property_matrix_json(json_payload: String) -> PyResult<String> {
    // Parse the data stream coming from Python's memory space
    let profile: PropertyMatrixProfile = serde_json::from_str(&json_payload)
        .map_err(|e| PyValueError::new_err(format!("JSON Deserialization failed: {}", e)))?;

    // Execute safe analytical computation loop
    match execute_energy_matrix_audit(&profile) {
        Ok(report) => {
            // Package the results back to Python as a fast structured JSON string
            let response_json = serde_json::json!({
                "status": "success",
                "property_id": profile.property_id,
                "compliance_score": report.compliance_score,
                "total_waste_kw": report.total_waste_kw,
                "anomaly_delta_watts": report.anomaly_delta_watts
            });
            Ok(response_json.to_string())
        }
        Err(e) => Err(PyValueError::new_err(e)),
    }
}

/// Define the native python module structure
#[pymodule]
fn core_engine(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(audit_property_matrix_json, m)?)?;
    Ok(())
}
