# Deployment Guide

## 🚀 Docker Deployment Modes

### Production Mode (Optimized)

**Size**: 220MB frontend + 434MB backend
**Use case**: Production deployment, testing final build
**Hot reload**: ❌ No
**Rebuild needed**: ✅ Yes (after code changes)

```bash
# Build images
make build

# Start services
make up

# View logs
make logs

# Stop services
make down
```

**What happens:**
- Frontend built with Next.js standalone output
- All dependencies bundled and optimized
- No source code mounted
- Fast startup, small image size
- Need to rebuild after changes

### Development Mode (Hot Reload)

**Size**: Runs from source
**Use case**: Active development
**Hot reload**: ✅ Yes
**Rebuild needed**: ❌ No (live reload on file changes)

```bash
# Start with hot reload
make up-dev

# Stop
make down
```

**What happens:**
- Source code mounted as volumes
- npm run dev for frontend
- uvicorn --reload for backend
- Changes reflected immediately
- Slower startup, larger memory usage

## 📊 Comparison

| Feature | Production | Development |
|---------|-----------|-------------|
| Image Size | 220MB (frontend) | N/A (mounts source) |
| Startup Time | Fast (~2s) | Slower (~10s) |
| Hot Reload | ❌ | ✅ |
| Optimized | ✅ | ❌ |
| Memory Usage | Low | Higher |
| Best For | Deployment, Testing | Coding, Debugging |

## 🔧 Common Commands

```bash
# Production
make build          # Build optimized images
make up             # Start production
make logs           # View logs
make restart        # Restart services
make down           # Stop everything

# Development
make up-dev         # Start with hot reload
make dev            # Run locally (no Docker)

# Both
make clean          # Clean build artifacts
make test           # Run tests
```

## 🐛 Troubleshooting

### Frontend shows "Cannot find module '/app/server.js'"

**Problem**: Volume mounts are overriding the built files
**Solution**: Use production mode without volume mounts (already fixed in docker-compose.yml)

### Changes not reflecting in production mode

**Problem**: Production mode doesn't have hot reload
**Solution**: Either:
1. Use development mode: `make up-dev`
2. Rebuild and restart: `make build && make restart`

### Docker image too large

**Already optimized!** Frontend is 220MB (was 750MB+)
See `DOCKER_OPTIMIZATION.md` for details

## 📝 Notes

- **Production mode** doesn't mount volumes to keep image size small
- **Development mode** uses `docker-compose.dev.yml`
- Both modes work the same from a user perspective
- OAuth config stored in `~/.personal-agent/config.json` (persists across restarts)
