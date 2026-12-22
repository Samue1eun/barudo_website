"""Contact form validation, kept separate from the web layer so it's easy to test."""

import re
from dataclasses import dataclass, field

# Deliberately simple: something@something.tld, no spaces.
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

MAX_NAME = 200
MAX_MESSAGE = 5000


@dataclass
class ContactForm:
    name: str = ""
    email: str = ""
    message: str = ""
    errors: dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_input(cls, name: str, email: str, message: str) -> "ContactForm":
        return cls(name=name.strip(), email=email.strip(), message=message.strip())

    def validate(self) -> bool:
        """Fill self.errors and return True if the form is valid."""
        self.errors = {}

        if not self.name:
            self.errors["name"] = "Please tell me your name."
        elif len(self.name) > MAX_NAME:
            self.errors["name"] = "That name is a bit long."

        if not EMAIL_RE.match(self.email):
            self.errors["email"] = "Please enter a valid email address."

        if not self.message:
            self.errors["message"] = "Please write a message."
        elif len(self.message) > MAX_MESSAGE:
            self.errors["message"] = "Please keep it under 5,000 characters."

        return not self.errors
