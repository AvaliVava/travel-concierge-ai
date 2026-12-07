"""Export the installed API's existing OpenAPI contract without starting it.

This is development tooling, not a server entrypoint or runtime configuration.
Synthetic settings are constructed explicitly without environment discovery.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import secrets
from unittest.mock import patch


def export_document() -> dict:
    from pydantic import SecretStr
    from sqlalchemy.engine import URL
    from travel_concierge_api.main import create_app
    from travel_concierge_shared.config import Settings

    # No supplied or inherited credentials are needed for schema metadata. This
    # deliberately bypasses BaseSettings discovery, not the factory validation.
    synthetic_settings = Settings.model_construct(
        app_env="test",
        database_url=SecretStr(URL.create(
            "postgresql+psycopg", username="schema_export",
            password=secrets.token_urlsafe(24), host="127.0.0.1",
            database="travel_concierge_test",
        ).render_as_string(hide_password=False)),
    )
    # The factory revalidates BaseSettings. This standalone, single-threaded
    # metadata tool supplies an empty environment rather than reading local
    # credentials. Restore the original mapping immediately; never do this in
    # application request handling or at import time.
    with patch.object(os, "environ", {}):
        app = create_app(synthetic_settings)
    assert app.state.resources is None and not app.state.started
    return app.openapi()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    document = export_document()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
