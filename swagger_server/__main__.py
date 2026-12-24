#!/usr/bin/env python3
"""
Entry point: serve the student API on port 8080 with ``python -m swagger_server``.
"""

import connexion

from swagger_server import encoder

PORT = 8080


def main() -> None:
    """Create the Connexion app from the OpenAPI specification and run it."""
    app = connexion.App(__name__, specification_dir="./swagger/")
    app.app.json_encoder = encoder.JSONEncoder
    app.add_api("swagger.yaml", arguments={"title": "Swagger tutorial"})
    app.run(port=PORT)


if __name__ == "__main__":
    main()
