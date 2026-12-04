# ManimPlugin-Bench render environment.
# Every score in this benchmark comes from rendering inside this image,
# so results do not depend on the machine running the eval.
FROM python:3.13-slim

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MPLBACKEND=Agg

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential pkg-config \
        libcairo2-dev libpango1.0-dev \
        ffmpeg sox \
        texlive texlive-latex-extra texlive-fonts-extra texlive-science \
        dvisvgm ghostscript \
        fonts-dejavu fonts-cascadia-code \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /bench
COPY docker/requirements.lock.txt /tmp/requirements.lock.txt
RUN pip install --no-cache-dir -r /tmp/requirements.lock.txt

COPY harness/ /bench/harness/
COPY tasks/ /bench/tasks/
COPY solutions/ /bench/solutions/
COPY smoke/ /bench/smoke/

# Default: verify every reference solution.
CMD ["python", "-m", "harness.evaluate", "verify", "--tasks", "tasks", "--solutions", "solutions"]
