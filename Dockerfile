FROM python:3.10-slim

LABEL org.opencontainers.image.title="Data Trust Control Tower"
LABEL org.opencontainers.image.description="Agentic customer master data quality and release-gate analytics"
LABEL org.opencontainers.image.source="https://github.com/yaswanth2512/Data_Trust_Control_Tower_Agentic_Customer360"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install Python dependencies separately so Docker can reuse this layer.
COPY requirements.txt ./
RUN python -m pip install --upgrade pip \
    && python -m pip install -r requirements.txt

COPY . .

RUN mkdir -p /app/outputs

ENTRYPOINT ["/usr/local/bin/python"]
CMD ["src/run_pipeline.py"]
