"""
Request handlers for the student API, referenced by operationId in swagger/swagger.yaml.

The handlers only translate the request; the storage backend decides the response. The backend is TinyDB unless
the STUDENT_SERVICE_BACKEND environment variable is set to "mongodb".
"""

import os
from typing import Tuple, Union

import connexion

from swagger_server.models.student import Student

if os.environ.get("STUDENT_SERVICE_BACKEND", "").lower() == "mongodb":
    from swagger_server.service import student_service_mongodb as student_service
else:
    from swagger_server.service import student_service


def add_student(body: Union[dict, bytes]) -> Tuple[Union[str, int], int]:
    """Add a new student.

    Args:
        body: The student that needs to be added.

    Returns:
        The id of the new student, or an error message, with the HTTP status.
    """
    if connexion.request.is_json:
        body = Student.from_dict(connexion.request.get_json())
    return student_service.add_student(body)


def delete_student(student_id: int) -> Tuple[Union[str, int], int]:
    """Delete a student.

    Args:
        student_id: The id of the student to delete.

    Returns:
        The id of the deleted student, or an error message, with the HTTP status.
    """
    return student_service.delete_student(student_id)


def get_student_by_id(student_id: int, subject: Union[str, None] = None) -> Tuple[Union[str, Student], int]:
    """Find a student by id.

    Args:
        student_id: The id of the student to return.
        subject: If given, only return the student when it has a grade for this subject.

    Returns:
        The student, or an error message, with the HTTP status.
    """
    return student_service.get_student_by_id(student_id, subject=subject)


def get_student_by_last_name(last_name: str) -> Tuple[Union[str, Student], int]:
    """Find a student by last name.

    Args:
        last_name: The last name of the student to return.

    Returns:
        The student, or an error message, with the HTTP status.
    """
    return student_service.get_student_by_last_name(last_name)
