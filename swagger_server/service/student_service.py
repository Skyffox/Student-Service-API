"""
Student storage backed by TinyDB, a JSON file in the system's temporary directory.

Every function returns a ``(body, status)`` tuple that Connexion turns into the HTTP response.
"""

import os
import tempfile
from typing import Tuple, Union

from tinydb import Query, TinyDB

from swagger_server.models import Student

DB_FILE_PATH = os.path.join(tempfile.gettempdir(), "students.json")
NOT_FOUND = ("Not Found", 404)

student_db = TinyDB(DB_FILE_PATH)


def _to_student(document: dict, doc_id: int) -> Student:
    """Build a Student from a stored document.

    The student id is TinyDB's document id, which is not part of the stored document itself.

    Args:
        document: The stored student document.
        doc_id: The TinyDB document id.

    Returns:
        The student, including its id.
    """
    student = Student.from_dict(document)
    student.student_id = doc_id
    return student


def add_student(student: Student) -> Tuple[Union[str, int], int]:
    """Store a new student.

    Args:
        student: The student to add; first and last name are required.

    Returns:
        The new student id and 200, 405 if a name is missing, or 409 if a student with the same name exists.
    """
    if student.first_name is None or student.last_name is None:
        return "invalid input", 405

    query = Query()
    if student_db.search((query.first_name == student.first_name) & (query.last_name == student.last_name)):
        return "already exists", 409

    student.student_id = student_db.insert(student.to_dict())
    return student.student_id, 200


def get_student_by_id(student_id: int, subject: Union[str, None]) -> Tuple[Union[str, Student], int]:
    """Find a student by id, optionally requiring a grade for a subject.

    Args:
        student_id: The id of the student.
        subject: If given, the student must have a grade for this subject.

    Returns:
        The student and 200, or 404 if there is no such student or it has no grade for the subject.
    """
    document = student_db.get(doc_id=int(student_id))
    if not document:
        return NOT_FOUND

    student = _to_student(document, document.doc_id)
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
    document = student_db.get(Query().last_name == last_name)
    if not document:
        return NOT_FOUND
    return _to_student(document, document.doc_id), 200


def delete_student(student_id: int) -> Tuple[Union[str, int], int]:
    """Delete a student.

    Args:
        student_id: The id of the student.

    Returns:
        The id of the deleted student and 200, or 404 if there is no such student.
    """
    if not student_db.get(doc_id=int(student_id)):
        return NOT_FOUND
    student_db.remove(doc_ids=[int(student_id)])
    return student_id, 200
