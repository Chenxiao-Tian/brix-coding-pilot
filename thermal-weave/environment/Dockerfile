FROM python:3.12.12-slim-bookworm
ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
RUN apt-get update && apt-get install -y --no-install-recommends bash ca-certificates curl git xz-utils procps && rm -rf /var/lib/apt/lists/*
RUN python -m pip install --no-cache-dir --only-binary=:all: numpy==2.3.5 scipy==1.17.0 mpmath==1.3.0 sympy==1.14.0
WORKDIR /app
RUN mkdir -p /app/output /app/work
COPY data/ /app/data/
RUN chmod -R a-w /app/data
