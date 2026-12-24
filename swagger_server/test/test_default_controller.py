"""
Integration tests for the student API, run against the TinyDB backend through the Flask test client.
"""

import unittest
import uuid
from typing import Optional

import names
from flask import json

from swagger_server.models.student import Student
from swagger_server.test import BaseTestCase

BASE_URL = "/service-api"
GRADES = {"math": 8, "history": 9}
UNKNOWN_STUDENT_ID = 9999999


class TestDefaultController(BaseTestCase):
    """Tests for every operation of the default controller."""

    def add_student(self, first_name: Optional[str] = None, last_name: Optional[str] = None, grades: Optional[dict] = None):
        """Post a student and return the response.

        The last name gets a random suffix, so repeated test runs against the same database never collide.

        Args:
            first_name: The first name; a random name if not given.
            last_name: The last name; a random, unique name if not given.
            grades: The grades; GRADES if not given.

        Returns:
            The response of the POST request.
        """
        body = Student(
            first_name=first_name or names.get_first_name(),
            last_name=last_name or f"{names.get_last_name()}-{uuid.uuid4().hex[:8]}",
            grades=GRADES if grades is None else grades,
        )
        return self.client.open(f"{BASE_URL}/student", method="POST", data=json.dumps(body), content_type="application/json")

    def assert_status(self, response, status: int) -> None:
        """Assert the status code of a response, showing the body on failure."""
        self.assertStatus(response, status, "Response body is : " + response.data.decode("utf-8"))

    def test_add_student(self):
        """Adding a student returns its integer id."""
        response = self.add_student()
        self.assert_status(response, 200)
        self.assertTrue(response.is_json)
        self.assertIsInstance(response.json, int)

    def test_add_student_without_last_name(self):
        """A student without a last name is rejected."""
        body = Student(first_name=names.get_first_name(), grades=GRADES)
        response = self.client.open(f"{BASE_URL}/student", method="POST", data=json.dumps(body), content_type="application/json")
        self.assert_status(response, 405)

    def test_add_existing_student(self):
        """Adding a student with the same first and last name twice is a conflict."""
        last_name = f"Lovelace-{uuid.uuid4().hex[:8]}"
        self.assert_status(self.add_student(first_name="Ada", last_name=last_name), 200)
        self.assert_status(self.add_student(first_name="Ada", last_name=last_name), 409)

    def test_get_student_by_id(self):
        """A stored student is returned with its id, names and grades."""
        response = self.add_student()
        student_id = response.json

        response = self.client.open(f"{BASE_URL}/student/{student_id}", method="GET")
        self.assert_status(response, 200)
        self.assertTrue(response.is_json)
        self.assertEqual(response.json["student_id"], student_id)
        self.assertEqual(response.json["grades"], GRADES)

    def test_get_student_by_id_and_subject(self):
        """Filtering on a subject only returns the student when it has a grade for that subject."""
        student_id = self.add_student().json

        response = self.client.open(f"{BASE_URL}/student/{student_id}", method="GET", query_string=[("subject", "math")])
        self.assert_status(response, 200)

        response = self.client.open(f"{BASE_URL}/student/{student_id}", method="GET", query_string=[("subject", "bending")])
        self.assert_status(response, 404)

    def test_get_unknown_student_by_id(self):
        """An unknown id is not found."""
        response = self.client.open(f"{BASE_URL}/student/{UNKNOWN_STUDENT_ID}", method="GET")
        self.assert_status(response, 404)

    def test_get_student_by_last_name(self):
        """A student can be found by its last name."""
        last_name = f"{names.get_last_name()}-{uuid.uuid4().hex[:8]}"
        student_id = self.add_student(last_name=last_name).json

        response = self.client.open(f"{BASE_URL}/student/", method="GET", query_string=[("last_name", last_name)])
        self.assert_status(response, 200)
        self.assertEqual(response.json["student_id"], student_id)
        self.assertEqual(response.json["last_name"], last_name)

    def test_delete_student(self):
        """A deleted student is gone, and deleting it again is not found."""
        student_id = self.add_student().json

        response = self.client.open(f"{BASE_URL}/student/{student_id}", method="DELETE")
        self.assert_status(response, 200)

        response = self.client.open(f"{BASE_URL}/student/{student_id}", method="GET")
        self.assert_status(response, 404)

        response = self.client.open(f"{BASE_URL}/student/{student_id}", method="DELETE")
        self.assert_status(response, 404)


if __name__ == "__main__":
    unittest.main()
