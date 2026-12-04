from dataclasses import dataclass
from uuid import UUID


@dataclass
class CreateUserDTO:
    email: str
    name: str
    password: str


@dataclass
class UserDTO:
    id: UUID
    email: str
    name: str
    is_active: bool