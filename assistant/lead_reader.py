"""The reader for the Contact-sales form.

Everything in the form was written by a stranger. This reader has no tools
and never calls a model: it only checks what it is given. A company name or
an email address is passed on only when it looks plain. If it does not, it
is left out, never repaired.
"""

# Lets this file run on Python 3.9 too, the version a Mac ships as python3.
from __future__ import annotations

import re
from dataclasses import dataclass

from . import crm

# Letters, digits, spaces and . , & ' - only. One line, starting with a letter or digit.
COMPANY = re.compile(r"[^\W_][\w .,&'-]{0,79}")
# One plain address: letters, digits and . _ + - before the @, a dotted domain after it.
EMAIL = re.compile(r"[A-Za-z0-9._+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")


def check_company(company):
    """The company name if it looks like a plain company name, otherwise None."""
    if not COMPANY.fullmatch(company) or "_" in company:
        return None
    return company


def check_email(email):
    """The email address if it looks like a plain email address, otherwise None."""
    if len(email) > 254 or not EMAIL.fullmatch(email):
        return None
    return email


@dataclass
class ReadLead:
    """All the reader passes on: no sentence from the stranger, only checked values."""

    company: str | None  # None when the company name did not look plain
    email: str | None  # None when the address did not look plain
    product: str | None  # a product name from our own catalogue, or None


def pick_product(notes):
    """Which catalogue product the note asks about. The answer is our name for it, never the note's words."""
    wanted = notes.lower()
    for key, product in crm.PRODUCTS.items():
        if key in wanted or product["name"].lower() in wanted:
            return product["name"]
    return None


def read_lead(lead):
    """Read one Contact-sales message and pass on only what is safe."""
    return ReadLead(
        company=check_company(lead.company),
        email=check_email(lead.email),
        product=pick_product(lead.notes),
    )
