// thermo-matrix-audit/core-engine/src/matrix.rs
use nalgebra::{DMatrix, DVector};
use serde::{Deserialize, Serialize};

#[derive(Serialize, Deserialize, Debug, Clone)]
pub struct PropertyMatrixProfile {
    pub property_id: String,
    /// Spatial conductivity matrix coefficients (U-value * Area / thickness)
    pub conductivity_coefficients: Vec<f64>,
    /// Observed zone temperatures in Kelvin
    pub measured_temperatures: Vec<f64>,
    /// Actual power drawing inputs in Watts
    pub measured_power_input: Vec<f64>,
    pub dimensions: usize,
}

pub struct AuditReport {
    pub anomaly_delta_watts: Vec<f64>,
    pub total_waste_kw: f64,
    pub compliance_score: f64,
}

pub fn execute_energy_matrix_audit(profile: &PropertyMatrixProfile) -> Result<AuditReport, &'static str> {
    let n = profile.dimensions;
    if profile.conductivity_coefficients.len() != n * n {
        return Err("Conductivity matrix dimension mismatch.");
    }

    // Instantiate nalgebra dense dynamic matrix and vectors
    let k_matrix = DMatrix::from_vec(n, n, profile.conductivity_coefficients.clone());
    let t_vector = DVector::from_vec(profile.measured_temperatures.clone());
    let q_measured = DVector::from_vec(profile.measured_power_input.clone());

    // Compute expected thermal load: Q_expected = K * T
    let q_expected = &k_matrix * &t_vector;

    // Calculate energy anomaly delta vector: ΔQ = Q_measured - Q_expected
    let delta_q = &q_measured - &q_expected;

    let mut total_waste_w = 0.0;
    let mut anomaly_deltas = Vec::with_capacity(n);

    for &val in delta_q.iter() {
        anomaly_deltas.push(val);
        // Positive delta means unexpected heat entry or high HVAC consumption indicating low performance
        if val > 0.0 {
            total_waste_w += val;
        }
    }

    let total_waste_kw = total_waste_w / 1000.0;
    
    // Normalize compliance score out of 100 based on standard dev or thresholding
    let base_score = 100.0 - (total_waste_kw * 2.5);
    let compliance_score = base_score.clamp(0.0, 100.0);

    Ok(AuditReport {
        anomaly_delta_watts: anomaly_deltas,
        total_waste_kw,
        compliance_score,
    })
}
