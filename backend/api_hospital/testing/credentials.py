"""Ephemeral credentials shared by isolated automated test fixtures only."""
import os
import secrets
from functools import lru_cache

import bcrypt

TEST_USER_PASSWORD = os.environ.setdefault(
    "INEO_TEST_USER_PASSWORD", secrets.token_urlsafe(24)
)


@lru_cache(maxsize=1)
def test_user_password_hash():
    """Hash the per-process synthetic password once with production-grade cost."""
    return bcrypt.hashpw(
        TEST_USER_PASSWORD.encode("utf-8"), bcrypt.gensalt(rounds=12)
    )
