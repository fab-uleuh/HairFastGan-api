ARG BASE_IMAGE=nvidia/cuda:11.7.1-cudnn8-devel-ubuntu22.04
FROM ${BASE_IMAGE}

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# System dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3.10 \
    python3.10-dev \
    python3-pip \
    git \
    git-lfs \
    cmake \
    build-essential \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    wget \
    curl \
    && git lfs install \
    && rm -rf /var/lib/apt/lists/*

# Set python3.10 as default
RUN update-alternatives --install /usr/bin/python python /usr/bin/python3.10 1 && \
    update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.10 1

WORKDIR /app

# Install PyTorch — CUDA or CPU depending on build arg
ARG TORCH_INDEX_URL=https://download.pytorch.org/whl/cu117
RUN pip install --no-cache-dir \
    torch==1.13.1 \
    torchvision==0.14.1 \
    --extra-index-url ${TORCH_INDEX_URL}

# Clone HairFastGAN
RUN git clone https://github.com/AIRI-Institute/HairFastGAN.git /app/HairFastGAN

# Install HairFastGAN dependencies (skip torch/torchvision since already installed)
RUN pip install --no-cache-dir \
    $(grep -v -E '^(torch|torchvision)==' /app/HairFastGAN/requirements.txt)

# Download pretrained models
RUN git clone https://huggingface.co/AIRI-Institute/HairFastGAN /tmp/hf_models && \
    cd /tmp/hf_models && git lfs pull && \
    mv /tmp/hf_models/pretrained_models /app/HairFastGAN/pretrained_models && \
    mv /tmp/hf_models/input /app/HairFastGAN/input && \
    rm -rf /tmp/hf_models

# Install API dependencies
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy application code
COPY app/ /app/app/

# Create directories
RUN mkdir -p /app/uploads /app/outputs

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
