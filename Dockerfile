FROM --platform=linux/amd64 python:3.9-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libffi-dev \
    libjpeg-dev \
    libpng-dev \
    libfreetype6-dev \
    zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY config/ ./config/
COPY utils/ ./utils/
COPY models/ ./models/
COPY *.py ./
COPY ["output_schema.json", "./"]

RUN mkdir -p /app/input /app/output

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONPATH=/app

RUN python -c "import fitz; print('✅ PyMuPDF ready')"
RUN python -c "import spacy; print('✅ spaCy ready')"
RUN python -c "import spacy; nlp = spacy.load('models/en_core_web_sm'); print('✅ Local spaCy model loaded')"
RUN python -c "from pdf_processor import PDFProcessor; print('✅ PDF processor ready')"

CMD ["python", "process_pdfs.py"]
