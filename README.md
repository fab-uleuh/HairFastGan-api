# HairFastGAN API

Dockerized REST API for [HairFastGAN](https://github.com/AIRI-Institute/HairFastGAN) - realistic hair style transfer powered by StyleGAN.

## Quick Start

### Prerequisites

- Docker with [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html)
- NVIDIA GPU with CUDA support

### Run with Docker Compose

```bash
docker compose up --build
```

The API will be available at `http://localhost:8000`.

- Swagger docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/api/v1/health`

## API Endpoints

### `GET /api/v1/health`

Health check. Returns model loading status.

### `POST /api/v1/hair-swap`

Perform hair style transfer. Accepts `multipart/form-data` with three image files:

| Field   | Type | Description                              |
|---------|------|------------------------------------------|
| `face`  | file | Person whose hair will be modified       |
| `shape` | file | Reference image for desired hair shape   |
| `color` | file | Reference image for desired hair color   |

`shape` and `color` can be the same image if you want both from a single reference.

Returns the result as a PNG image.

**Example with curl:**

```bash
curl -X POST http://localhost:8000/api/v1/hair-swap \
  -F "face=@face.png" \
  -F "shape=@shape.png" \
  -F "color=@color.png" \
  --output result.png
```

## Testing

### Unit Tests

```bash
pip install -r requirements-test.txt
pytest tests/ -v
```

### Bruno Collection

Open the `bruno/` folder in [Bruno](https://www.usebruno.com/) and select the `local` environment to test the API interactively.

## Configuration

Environment variables:

| Variable          | Default           | Description                      |
|-------------------|-------------------|----------------------------------|
| `MAX_FILE_SIZE_MB`| `10`              | Maximum upload file size in MB   |
| `ALIGN_FACES`     | `true`            | Auto-crop/align faces            |
| `DEFAULT_SEED`    | `3407`            | Random seed for reproducibility  |
| `HAIRFASTGAN_DIR` | `/app/HairFastGAN`| Path to HairFastGAN code         |
| `UPLOAD_DIR`      | `/app/uploads`    | Temporary upload directory       |
| `OUTPUT_DIR`      | `/app/outputs`    | Output images directory          |
