"""
Student storage backed by MongoDB, an optional alternative to the TinyDB backend.

Select it by setting STUDENT_SERVICE_BACKEND=mongodb; it requires the pymongo package. The connection is configured
with MONGO_URI (default mongodb://localhost:27017/) and MONGO_DB (default studentsdb), and is opened on first use.

Every function returns a ``(body, status)`` tuple that Connexion turns into the HTTP response.
"""

import os
from functools import lru_cache
from typing import Tuple, Union

import pymongo
from pymongo.collection import Collection
from pymongo.database import Database

from swagger_server.models import Student

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
MONGO_DB = os.environ.get("MONGO_DB", "studentsdb")
NOT_FOUND = ("Not Found", 404)
# Documents are returned without MongoDB's own _id; the API uses the integer student_id instead.
PROJECTION = {"_id": False}


@lru_cache(maxsize=None)
def _database() -> Database:
    """Connect to the database on first use and reuse the connection afterwards."""
    return pymongo.MongoClient(MONGO_URI)[MONGO_DB]


def _students() -> Collection:
    """Return the students collection."""
    return _database()["students"]


def _next_student_id() -> int:
    """Return the next integer student id, using an atomically incremented counter document.

    Returns:
        A student id that has not been used before.
    """
    counter = _database()["counters"].find_one_and_update(
        {"_id": "student_id"},
        {"$inc": {"value": 1}},
        upsert=True,
        return_document=pymongo.ReturnDocument.AFTER,
    )
    return counter["value"]


def add_student(student: Student) -> Tuple[Union[str, int], int]:
    """Store a new student.

    Args:
        student: The student to add; first and last name are required.

    Returns:
        The new student id and 200, 405 if a name is missing, or 409 if a student with the same name exists.
    """
    if student.first_name is None or student.last_name is None:
        return "invalid input", 405

    if _students().find_one({"first_name": student.first_name, "last_name": student.last_name}) is not None:
        return "already exists", 409

    student.student_id = _next_student_id()
    _students().insert_one(student.to_dict())
    return student.student_id, 200


def get_student_by_id(student_id: int, subject: Union[str, None]) -> Tuple[Union[str, Student], int]:
    """Find a student by id, optionally requiring a grade for a subject.

    Args:
        student_id: The id of the student.
        subject: If given, the student must have a grade for this subject.

    Returns:
        The student and 200, or 404 if there is no such student or it has no grade for the subject.
    """
    document = _students().find_one({"student_id": int(student_id)}, PROJECTION)
    if document is None:
        return NOT_FOUND

    student = Student.from_dict(document)
    if subject and subject not in (student.grades or {}):
        return NOT_FOUND
    return student, 200


def get_student_by_last_name(last_name: str) -> Tuple[Union[str, Student], int]:
    """Find a student by last name.

    Args:
        last_name: The last name of the student.

    Returns:
        The first matching student and 200, or 404 if there is none.
    """
    document = _students().find_one({"last_name": last_name}, PROJECTION)
    if document is None:
        return NOT_FOUND
    return Student.from_dict(document), 200


def delete_student(student_id: int) -> Tuple[Union[str, int], int]:
    """Delete a student.

    Args:
        student_id: The id of the student.

    Returns:
        The id of the deleted student and 200, or 404 if there is no such student.
    """
    if _students().delete_one({"student_id": int(student_id)}).deleted_count == 0:
        return NOT_FOUND
    return student_id, 200
