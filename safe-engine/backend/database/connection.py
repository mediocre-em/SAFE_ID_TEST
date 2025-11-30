"""
SAFE Constitutional AI - PostgreSQL Database Connection
Production database layer with connection pooling and multi-tenancy support.
"""

import os
from contextlib import contextmanager
from typing import Generator, Optional
from functools import wraps
import logging

import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor

logger = logging.getLogger(__name__)

# Database configuration
DATABASE_CONFIG = {
    'host': os.environ.get('SAFE_DB_HOST', 'localhost'),
    'port': int(os.environ.get('SAFE_DB_PORT', '5433')),  # Docker PostgreSQL on 5433
    'database': os.environ.get('SAFE_DB_NAME', 'safe'),
    'user': os.environ.get('SAFE_DB_USER', 'safe'),
    'password': os.environ.get('SAFE_DB_PASSWORD', 'safe'),
}

# Connection pool settings
POOL_MIN_CONNECTIONS = 2
POOL_MAX_CONNECTIONS = 10

# Global connection pool
_connection_pool: Optional[pool.ThreadedConnectionPool] = None


def init_connection_pool() -> pool.ThreadedConnectionPool:
    """Initialize the connection pool."""
    global _connection_pool

    if _connection_pool is None:
        try:
            _connection_pool = pool.ThreadedConnectionPool(
                POOL_MIN_CONNECTIONS,
                POOL_MAX_CONNECTIONS,
                **DATABASE_CONFIG
            )
            logger.info(f"Database connection pool initialized: {DATABASE_CONFIG['database']}")
        except Exception as e:
            logger.error(f"Failed to initialize connection pool: {e}")
            raise

    return _connection_pool


def get_pool() -> pool.ThreadedConnectionPool:
    """Get the connection pool, initializing if needed."""
    global _connection_pool
    if _connection_pool is None:
        return init_connection_pool()
    return _connection_pool


@contextmanager
def get_connection() -> Generator:
    """Get a connection from the pool."""
    pool = get_pool()
    conn = pool.getconn()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        pool.putconn(conn)


@contextmanager
def get_cursor(cursor_factory=RealDictCursor) -> Generator:
    """Get a cursor with automatic connection management."""
    with get_connection() as conn:
        cursor = conn.cursor(cursor_factory=cursor_factory)
        try:
            yield cursor
        finally:
            cursor.close()


def close_pool():
    """Close all connections in the pool."""
    global _connection_pool
    if _connection_pool is not None:
        _connection_pool.closeall()
        _connection_pool = None
        logger.info("Database connection pool closed")


class TenantContext:
    """Context manager for tenant-scoped database operations."""

    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id

    @contextmanager
    def get_cursor(self, cursor_factory=RealDictCursor) -> Generator:
        """Get a cursor with tenant context."""
        with get_cursor(cursor_factory) as cursor:
            # Set session variable for row-level security
            cursor.execute(
                "SET app.current_tenant = %s",
                (self.tenant_id,)
            )
            yield cursor


def get_default_tenant_id() -> str:
    """Get the default global tenant ID."""
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT id FROM tenants WHERE tenant_code = %s",
            ('safe_global',)
        )
        result = cursor.fetchone()
        if result:
            return str(result['id'])
        raise ValueError("Default tenant 'safe_global' not found")


# Database health check
def check_health() -> dict:
    """Check database connectivity and health."""
    try:
        with get_cursor() as cursor:
            cursor.execute("SELECT 1 as health_check")
            result = cursor.fetchone()

            # Count tables
            cursor.execute("""
                SELECT count(*) as table_count
                FROM information_schema.tables
                WHERE table_schema = 'public'
                AND table_type = 'BASE TABLE'
            """)
            table_count = cursor.fetchone()['table_count']

            return {
                'status': 'healthy',
                'database': DATABASE_CONFIG['database'],
                'table_count': table_count,
                'pool_size': POOL_MAX_CONNECTIONS
            }
    except Exception as e:
        return {
            'status': 'unhealthy',
            'error': str(e)
        }


# Decorator for constitutional compliance logging
def log_db_operation(operation_name: str, constitutional_article: Optional[str] = None):
    """Decorator to log database operations for audit trail."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            logger.info(f"DB Operation: {operation_name}")
            if constitutional_article:
                logger.info(f"Constitutional Article: {constitutional_article}")
            try:
                result = func(*args, **kwargs)
                logger.debug(f"DB Operation {operation_name} completed successfully")
                return result
            except Exception as e:
                logger.error(f"DB Operation {operation_name} failed: {e}")
                raise
        return wrapper
    return decorator
