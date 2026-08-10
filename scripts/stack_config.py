"""
Wire Cognee to the local FalkorDB (graph) + Postgres/pgvector + Redis stack.

Same backends as cognee_falkordb — reuse that project's docker-compose; do not
duplicate compose here. Call ``configure_stack()`` before remember/recall.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]


def load_env() -> None:
    """Load project .env (LLM_API_KEY, optional overrides)."""
    load_dotenv(ROOT / ".env", override=False)


def configure_stack(
    *,
    use_redis_cache: bool = True,
    enable_access_control: bool = False,
) -> dict:
    """
    Register FalkorDB (graph) and configure relational / vector / cache backends.

    Returns a small dict describing the active stack (for banners).
    """
    load_env()

    # Set before any Cognee import — multi-user mode pairs Falkor with
    # unsupported handlers (ladybug) and breaks remember.
    os.environ["ENABLE_BACKEND_ACCESS_CONTROL"] = (
        "true" if enable_access_control else "false"
    )
    os.environ["REQUIRE_AUTHENTICATION"] = "true" if enable_access_control else "false"
    os.environ["CACHING"] = "true"

    # Import register first so Falkor is a known graph provider.
    from cognee_community_hybrid_adapter_falkor import register  # noqa: F401

    if use_redis_cache:
        os.environ["CACHE_BACKEND"] = "redis"
        os.environ["CACHE_HOST"] = os.getenv("CACHE_HOST", "localhost")
        os.environ["CACHE_PORT"] = os.getenv("CACHE_PORT", "6379")
    else:
        os.environ["CACHE_BACKEND"] = "fs"

    from cognee import config

    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "5432")
    db_username = os.getenv("DB_USERNAME", "cognee")
    db_password = os.getenv("DB_PASSWORD", "cognee")
    db_name = os.getenv("DB_NAME", "cognee")

    config.set_relational_db_config(
        {
            "db_provider": os.getenv("DB_PROVIDER", "postgres"),
            "db_host": db_host,
            "db_port": db_port,
            "db_username": db_username,
            "db_password": db_password,
            "db_name": db_name,
        }
    )

    # Host publish 6380 → Falkor container 6379 (sibling docker-compose).
    falkor_host = os.getenv("GRAPH_DATABASE_URL", "localhost")
    falkor_port = int(os.getenv("GRAPH_DATABASE_PORT", "6380"))

    config.set_graph_db_config(
        {
            "graph_database_provider": "falkor",
            "graph_database_url": falkor_host,
            "graph_database_port": falkor_port,
        }
    )

    vector_host = os.getenv("VECTOR_DB_HOST", db_host)
    vector_port = os.getenv("VECTOR_DB_PORT", db_port)
    vector_name = os.getenv("VECTOR_DB_NAME", db_name)
    vector_user = os.getenv("VECTOR_DB_USERNAME", db_username)
    vector_password = os.getenv("VECTOR_DB_PASSWORD", db_password)

    os.environ.setdefault("VECTOR_DB_PROVIDER", "pgvector")
    os.environ.setdefault("VECTOR_DB_HOST", vector_host)
    os.environ.setdefault("VECTOR_DB_PORT", str(vector_port))
    os.environ.setdefault("VECTOR_DB_NAME", vector_name)
    os.environ.setdefault("VECTOR_DB_USERNAME", vector_user)
    os.environ.setdefault("VECTOR_DB_PASSWORD", vector_password)

    config.set_vector_db_config(
        {
            "vector_db_provider": "pgvector",
            "vector_db_url": vector_host,
            "vector_db_port": int(vector_port),
            "vector_db_name": vector_name,
            "vector_db_username": vector_user,
            "vector_db_password": vector_password,
        }
    )

    return {
        "graph": f"FalkorDB @ {falkor_host}:{falkor_port}",
        "vector": f"pgvector @ {vector_host}:{vector_port}/{vector_name}",
        "relational": f"Postgres @ {db_host}:{db_port}/{db_name}",
        "cache": (
            f"Redis @ {os.getenv('CACHE_HOST', 'localhost')}:"
            f"{os.getenv('CACHE_PORT', '6379')}"
            if use_redis_cache
            else "filesystem"
        ),
        "ui": "http://localhost:3000  (FalkorDB Browser)",
    }


def print_stack_banner(stack: dict) -> None:
    print("\n=== Cognee stack ===", flush=True)
    for layer, target in stack.items():
        print(f"  {layer:11} {target}", flush=True)
    print(flush=True)
