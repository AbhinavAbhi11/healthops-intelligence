"""Render entry point for the guarded single-owner portfolio demo.

This is not a multi-tenant production deployment. Do not use real patient data.
"""
from __future__ import annotations

import os
import sys
from http.server import ThreadingHTTPServer


def validate_bootstrap_configuration(token: str, setup_required: bool) -> None:
    """Require a strong bootstrap token only until the first owner exists."""
    if token and len(token) < 32:
        raise RuntimeError(
            "HEALTHOPS_BOOTSTRAP_TOKEN must contain at least 32 characters when set."
        )
    if setup_required and len(token) < 32:
        raise RuntimeError(
            "A random HEALTHOPS_BOOTSTRAP_TOKEN of at least 32 characters "
            "is required until the first owner account is created."
        )


def main() -> None:
    if os.environ.get("HEALTHOPS_HOSTED_DEMO", "").strip().lower() not in {"1", "true", "yes", "on"}:
        raise RuntimeError("Set HEALTHOPS_HOSTED_DEMO=true to enable this hosted demo entry point.")

    try:
        port = int(os.environ.get("PORT", "10000"))
    except ValueError as exc:
        raise RuntimeError("Render PORT must be an integer.") from exc
    if not 1 <= port <= 65535:
        raise RuntimeError("Render PORT is outside the valid TCP port range.")

    # Set hosted settings before importing application modules.
    os.environ["HEALTHOPS_ENV"] = "development"
    os.environ["HEALTHOPS_HOST"] = "0.0.0.0"
    os.environ["HEALTHOPS_PORT"] = str(port)
    os.environ.setdefault("HEALTHOPS_LLM_ENABLED", "false")
    os.environ.setdefault("HEALTHOPS_DATA_DIR", "/tmp/healthops-data")

    # The database is the source of truth for whether first-owner setup remains
    # available. Once setup is complete, the bootstrap secret is no longer needed
    # to restart the service.
    from healthops_db.auth import auth_setup_required

    token = os.environ.get("HEALTHOPS_BOOTSTRAP_TOKEN", "")
    validate_bootstrap_configuration(token, auth_setup_required())

    import server

    server.initialise_persistence()
    print(
        "HealthOps Intelligence hosted single-owner demo listening on "
        f"0.0.0.0:{port}. Use synthetic or properly de-identified data only.",
        flush=True,
    )
    ThreadingHTTPServer(("0.0.0.0", port), server.Handler).serve_forever()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"HealthOps Render startup failed: {exc}", file=sys.stderr, flush=True)
        raise
