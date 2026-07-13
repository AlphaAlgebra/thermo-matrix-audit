# --- Stage 1: Build the Rust Core Engine ---
FROM rust:1.80-bookworm AS rust-builder
WORKDIR /usr/src/app

# Install system compilation dependencies
RUN apt-get update && apt-get install -y python3-dev python3-venv python3-pip pipx && \
    pipx install maturin

# Copy project workspace configurations
COPY Cargo.toml ./
COPY core-engine/ ./core-engine/

# Compile the native Python wheel package binary
WORKDIR /usr/src/app/core-engine
ENV PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1
RUN /root/.local/bin/maturin build --release

# --- Stage 2: Final Light-Weight Execution Environment ---
FROM python:3.13-slim-bookworm
WORKDIR /app

# Install runtime dependencies for graph visualization
RUN apt-get update && apt-get install -y --no-install-recommends libgl1-mesa-glx && \
    rm -rf /var/lib/apt/lists/*

# Copy python scripts and test suites
COPY test_matrix_engine.py execute_state_compliance_dag.py ./

# Install python execution packages
RUN pip install --no-cache-dir pytest requests networkx matplotlib

# Pull the compiled native Rust library binary from Stage 1 and install it
COPY --from=rust-builder /usr/src/app/target/wheels/*.whl ./
RUN pip install *.whl && rm *.whl

# Default system action: Execute the state compliance DAG pipeline
CMD ["python", "execute_state_compliance_dag.py"]
