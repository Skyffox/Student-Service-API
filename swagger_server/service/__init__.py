"""
Storage backends for the student API.

This file makes ``service`` a regular package, like ``controllers`` and ``models``. Running from the source tree
(``python -m swagger_server``) would also work without it, but ``find_packages()`` in setup.py
only includes folders that contain an ``__init__.py``: without this file, ``pip install .`` would leave the storage
backends out of the installed package.
"""
