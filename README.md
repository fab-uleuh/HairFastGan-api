# HairFastGAN API

Dockerized REST API for [HairFastGAN](https://github.com/AIRI-Institute/HairFastGAN) - realistic hair style transfer powered by StyleGAN.

## Quick Start

### With GPU (recommended)

```bash
docker compose up --build
```

### Without GPU (CPU only — slower)

```bash
docker compose -f docker-compose.cpu.yml up --build
```

The API will be available at `http://localhost:8000`.

- Swagger docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/api/v1/health`

### Local development (without Docker)

```bash
# 1. Download HairFastGAN + pretrained models
python scripts/download_models.py

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run
HAIRFASTGAN_DIR=./HairFastGAN uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The API auto-detects GPU/CPU — no configuration needed.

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

### E2E Tests

Tests run against the live API. Start the server first, then:

```bash
pip install -r requirements-test.txt

# Validation tests only (no model needed)
API_BASE_URL=http://localhost:8000 pytest -m "not model" -v

# Full e2e including image generation (model must be loaded)
API_BASE_URL=http://localhost:8000 pytest -v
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
