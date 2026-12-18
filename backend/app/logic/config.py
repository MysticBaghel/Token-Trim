"""Which calculation strategy powers the API.

Change DEFAULT_ENGINE here, or set the LOGIC_ENGINE environment variable (the
environment variable wins). Adding a new strategy file is enough to make it
selectable; no registry edit is needed.
"""

import os

DEFAULT_ENGINE = "benchmark_aware"
ACTIVE_ENGINE = os.getenv("LOGIC_ENGINE", DEFAULT_ENGINE).strip() or DEFAULT_ENGINE
