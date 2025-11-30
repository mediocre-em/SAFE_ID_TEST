# =============================================================================
# SAFE Intelligence Engine - Makefile
# =============================================================================

.PHONY: help eval eval-doc eval-dry install db-up db-down workers api frontend clean

# Default target
help:
	@echo "SAFE Intelligence Engine - Available commands:"
	@echo ""
	@echo "  make eval            Run evaluation harness on all gold documents"
	@echo "  make eval-doc DOC=X  Run evaluation on specific gold doc (e.g., make eval-doc DOC=gold_001)"
	@echo "  make eval-dry        Dry run - show gold documents without running eval"
	@echo ""
	@echo "  make install         Install Python dependencies"
	@echo "  make db-up           Start PostgreSQL, Redis, and MinIO"
	@echo "  make db-down         Stop all containers"
	@echo ""
	@echo "  make workers         Start all worker processes"
	@echo "  make api             Start FastAPI server"
	@echo "  make frontend        Start React frontend"
	@echo ""
	@echo "  make clean           Clean up eval data and temp files"

# =============================================================================
# EVALUATION HARNESS
# =============================================================================

# Run full evaluation on all gold documents
eval:
	@echo "Running SAFE Evaluation Harness..."
	@python eval.py

# Run evaluation on specific gold document
eval-doc:
	@if [ -z "$(DOC)" ]; then \
		echo "ERROR: Please specify DOC=gold_xxx (e.g., make eval-doc DOC=gold_001)"; \
		exit 1; \
	fi
	@echo "Running evaluation for $(DOC)..."
	@python eval.py --doc=$(DOC) --verbose

# Dry run - show available gold documents
eval-dry:
	@python eval.py --dry-run

# =============================================================================
# INFRASTRUCTURE
# =============================================================================

# Install dependencies
install:
	pip install -r requirements.txt
	cd frontend && npm install

# Start database and services
db-up:
	docker-compose up -d postgres redis minio
	@echo "Waiting for services to be ready..."
	@sleep 5
	@docker-compose ps

# Stop services
db-down:
	docker-compose down

# =============================================================================
# WORKERS
# =============================================================================

# Start all workers (in background)
workers:
	@echo "Starting extract worker..."
	@python -m backend.workers.extract_worker &
	@echo "Starting unitise worker..."
	@python -m backend.workers.unitise_worker &
	@echo "Starting signal worker..."
	@python -m backend.workers.signal_worker &
	@echo "Starting silo worker..."
	@python -m backend.workers.silo_worker &
	@echo "Starting TTP worker..."
	@python -m backend.workers.ttp_worker &
	@echo "Starting pattern worker..."
	@python -m backend.workers.pattern_worker &
	@echo "All workers started."

# =============================================================================
# SERVERS
# =============================================================================

# Start FastAPI server
api:
	uvicorn backend.api.main:app --reload --port 8000

# Start frontend
frontend:
	cd frontend && npm run dev

# =============================================================================
# CLEANUP
# =============================================================================

# Clean up eval data
clean:
	@echo "Cleaning up temporary eval data..."
	@python -c "from backend.database import get_cursor; from backend.database.connection import init_connection_pool; init_connection_pool(); \
		cur = get_cursor(); cur.__enter__(); cur.execute(\"DELETE FROM documents WHERE external_ref LIKE 'eval_%'\"); print(f'Cleaned {cur.rowcount} eval documents')"

# =============================================================================
# DATABASE MIGRATIONS
# =============================================================================

migrate:
	@echo "Running database migrations..."
	@for f in backend/database/migrations/*.sql; do \
		echo "Applying $$f..."; \
		cat "$$f" | docker exec -i safe-postgres psql -U safe -d safe; \
	done
	@echo "Migrations complete."
