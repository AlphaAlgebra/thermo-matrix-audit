# thermo-matrix-audit/execute_optimization_pipeline.py
import json
import core_engine

def run_gradient_descent_tuning(property_id, initial_k, measured_t, observed_q, dimensions, learning_rate=0.01, epochs=50):
    print(f"🚀 Initializing Optimization Matrix for {property_id}...")
    
    current_k = list(initial_k)
    
    for epoch in range(epochs):
        # Format profile packet for native Rust calculation
        payload = {
            "property_id": property_id,
            "conductivity_coefficients": current_k,
            "measured_temperatures": measured_t,
            "measured_power_input": observed_q,
            "dimensions": dimensions
        }
        
        # Stream down to Rust at C-speed to compute current waste and anomaly vectors
        rust_response = json.loads(core_engine.audit_property_matrix_json(json.dumps(payload)))
        anomalies = rust_response["anomaly_delta_watts"]
        waste = rust_response["total_waste_kw"]
        
        # Top 1% Optimization Rule: Tune conductivity based on directional thermal error
        # Update rule: K_new = K_old + learning_rate * (Anomaly_i * Temp_j)
        for i in range(dimensions):
            for j in range(dimensions):
                idx = i * dimensions + j
                # Backpropagate error gradient into the thermal conductivity matrix
                gradient = anomalies[i] * measured_t[j]
                current_k[idx] += learning_rate * (gradient / 10000.0) # Scaled step
                
        if epoch % 10 == 0 or epoch == epochs - 1:
            print(f"  └─ Epoch {epoch:02d} | System Waste: {waste:.4f} kW | Compliance Score: {rust_response['compliance_score']:.2f}/100")
            
    return current_k

if __name__ == "__main__":
    # Highly flawed initial conductivity estimate (causing structural waste)
    faulty_k_matrix = [1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0]
    temperatures = [294.15, 291.15, 288.15]
    real_power_draw = [3800.0, 2900.0, 1500.0]
    
    optimized_matrix = run_gradient_descent_tuning(
        property_id="PROP-OPTIMIZER-DEMO",
        initial_k=faulty_k_matrix,
        measured_t=temperatures,
        observed_q=real_power_draw,
        dimensions=3
    )
    
    print("\n✅ Matrix Tuning Complete!")
    print(f"Optimized Conductivity Matrix Array: {[round(x, 2) for x in optimized_matrix]}")
