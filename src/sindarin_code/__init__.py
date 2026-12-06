"""Canon-grounded English–Sindarin code mixing.

Only Tolkien-attested Late Sindarin is exposed. This package performs lexical
substitution, not full machine translation and never cryptographic encryption.
"""

from .translator import Translation, Translator, audit_data, load_database

__all__ = ["Translation", "Translator", "audit_data", "load_database"]
__version__ = "0.1.0"
