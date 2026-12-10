FROM python:3.11-slim
WORKDIR /app
COPY pyproject.toml requirements.txt ./
COPY riise ./riise
COPY dashboard.py ./dashboard.py
RUN pip install --no-cache-dir -r requirements.txt
EXPOSE 8501
CMD ["streamlit","run","dashboard.py","--server.address=0.0.0.0"]
