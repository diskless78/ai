# Web chat image. The embedding model is baked in, so pods need no model download.
FROM artifact.centralretail.com.vn:8081/docker/library/python:3.13-slim

ENV PIP_NO_CACHE_DIR=1 \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/opt/huggingface \
    DISABLE_SAFETENSORS_CONVERSION=1

WORKDIR /app

# CPU-only torch: the default wheel adds several GB of GPU libraries
RUN pip install torch==2.16.0 --index-url https://download.pytorch.org/whl/cpu

COPY requirements.txt .
RUN pip install -r requirements.txt

RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('BAAI/bge-m3')"

COPY src ./src
COPY data/sources.yaml ./data/sources.yaml

RUN useradd --create-home --uid 10001 app
USER 10001

ENV HF_HUB_OFFLINE=1
EXPOSE 8501
CMD ["python", "-m", "streamlit", "run", "src/app.py", \
     "--server.address=0.0.0.0", "--server.port=8501", \
     "--server.headless=true", "--browser.gatherUsageStats=false"]
