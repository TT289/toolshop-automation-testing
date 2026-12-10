# Toolshop Self-Hosted Docker Setup (CI / Local)

Because the public hosted Toolshop website (`practicesoftwaretesting.com`) is protected by Cloudflare and blocks automated browsers running on GitHub Actions runners, CI spins up a local Toolshop instance using Docker Compose.

## Usage

### Start PROD (Sprint 5)
```bash
SPRINT=sprint5 docker compose -f toolshop/docker-compose.yml up -d
```

### Start BUGGY (Sprint 5 with Bugs)
```bash
SPRINT=sprint5-with-bugs docker compose -f toolshop/docker-compose.yml up -d
```

### Seed Database
```bash
docker compose -f toolshop/docker-compose.yml exec -T laravel-api php artisan migrate:fresh --seed
```

### Endpoints
- Web UI: `http://localhost:4200`
- REST API: `http://localhost:8091`
- Health Check: `http://localhost:8091/status`
