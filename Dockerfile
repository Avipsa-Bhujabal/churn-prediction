FROM python:3.9-slim

WORKDIR /app

# Copy requirement files first for caching
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy all code
COPY . .

# Install the application as a package to resolve src module
RUN pip install -e .

EXPOSE 8501

CMD ["streamlit", "run", "app/streamlit_app.py"]
