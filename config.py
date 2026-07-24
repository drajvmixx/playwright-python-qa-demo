"""Test configuration.

The demo credentials are public in the assignment brief; env overrides exist so
the same suite could run against another deployment or pull secrets in CI.
"""

import os

VALID_EMAIL = os.getenv("APP_EMAIL", "")
VALID_PASSWORD = os.getenv("APP_PASSWORD", "")

# The app seeds exactly 8 products into a fresh session (see app.js seed block).
# Every test gets a fresh browser context, so this count is deterministic.
SEEDED_PRODUCT_COUNT = 8
