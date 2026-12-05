# tests

`check_example.py` validates the worked example against the shapes and then corrupts it in several ways to prove that the shapes catch each violation. It needs `rdflib` and `pyshacl`.

    python tests/check_example.py
