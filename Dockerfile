# Use Mambaforge as the base so we can consume environment.yml directly
FROM condaforge/miniforge3

# Set working dir
WORKDIR /app

# Copy only the env spec first (leverages Docker layer caching)
COPY environment.yml .

# Create the conda environment as defined in your yml, then clean up
RUN mamba env create -f environment.yml \
    && mamba clean --all --yes

# Activate the environment for all subsequent commands
SHELL ["conda", "run", "-n", "dal-tutorial", "/bin/bash", "-lc"]

# Copy your application code
COPY app/ ./app/

# Ensure this env’s bin is on PATH
ENV PATH /opt/conda/envs/dal-tutorial/bin:$PATH

# Expose the port and default command
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
