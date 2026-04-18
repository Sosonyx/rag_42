.PHONY: all up down ingest ask logs clean re reset help

# ── Couleurs ──────────────────────────────────────────────────────────────────
GREEN  = \033[0;32m
YELLOW = \033[0;33m
RESET  = \033[0m

# ── Défaut ────────────────────────────────────────────────────────────────────
all: help

# ── Infrastructure ────────────────────────────────────────────────────────────
up:
	@echo "$(GREEN)▶ Démarrage Qdrant + API...$(RESET)"
	docker compose up -d --build
	@echo "$(GREEN)✓ API disponible sur http://localhost:8000$(RESET)"

down:
	@echo "$(YELLOW)▶ Arrêt des conteneurs...$(RESET)"
	docker compose down

# ── Ingestion ─────────────────────────────────────────────────────────────────
ingest:
	@echo "$(GREEN)▶ Ingestion des PDFs depuis ./docs...$(RESET)"
	docker compose exec api python -m ingest.loader

# ── Test rapide ───────────────────────────────────────────────────────────────
ask:
	@printf "(en) $(GREEN)Question?> $(RESET)"; read Q; \
	echo ""; \
	curl -s -X POST http://localhost:8000/ask \
		-H "Content-Type: application/json" \
		-d "{\"question\": \"$$Q\"}" \
	| python3 scripts/display.py

# ── Debug ─────────────────────────────────────────────────────────────────────
logs:
	docker compose logs -f api

# ── Nettoyage ─────────────────────────────────────────────────────────────────
clean:
	docker compose down -v   # supprime aussi le volume Qdrant

re: down up

reset:
	@echo "$(YELLOW)▶ Reset complet : volumes supprimés, rebuild + ré-ingestion...$(RESET)"
	docker compose down -v
	docker compose up -d --build
	@echo "$(GREEN)▶ Ingestion des PDFs...$(RESET)"
	docker compose exec api python -m ingest.loader
	@echo "$(GREEN)✓ Prêt.$(RESET)"

# ── Aide ──────────────────────────────────────────────────────────────────────
help:
	@echo ""
	@echo "  $(GREEN)make up$(RESET)      — build + lance Qdrant & l'API"
	@echo "  $(GREEN)make ingest$(RESET)  — ingère les PDFs de ./docs dans Qdrant"
	@echo "  $(GREEN)make ask$(RESET)     — pose une question (prompt interactif)"
	@echo "  $(GREEN)make logs$(RESET)    — affiche les logs de l'API en live"
	@echo "  $(GREEN)make down$(RESET)    — arrête les conteneurs"
	@echo "  $(GREEN)make clean$(RESET)   — arrête + supprime les volumes"
	@echo "  $(GREEN)make re$(RESET)      — redémarre tout"
	@echo "  $(GREEN)make reset$(RESET)   — clean + rebuild + ingest (repart de zéro)"
	@echo ""
