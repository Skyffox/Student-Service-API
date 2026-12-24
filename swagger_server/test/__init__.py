"""
Shared setup for the API tests.
"""

import logging

import connexion
from flask_testing import TestCase

from swagger_server.encoder import JSONEncoder


class BaseTestCase(TestCase):
    """Test case that runs the API in a Flask test client."""

    def create_app(self):
        """Create the Flask app behind the Connexion API, as __main__ does."""
        logging.getLogger("connexion.operation").setLevel("ERROR")
        app = connexion.App(__name__, specification_dir="../swagger/")
        app.app.json_encoder = JSONEncoder
        app.add_api("swagger.yaml")
        return app.app
