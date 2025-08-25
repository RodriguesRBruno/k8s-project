from sqlmodel import Field, SQLModel
from pydantic import model_validator
import uuid
from typing import Any
import base64


class SavedFile(SQLModel, table=True):
    data_id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    filename: str = Field(max_length=255)
    data: bytes


class ReturnFile(SQLModel):
    data_id: uuid.UUID
    filename: str = Field(max_length=255)
    data: bytes


class KeyAndBase64Key(SQLModel):
    key_base64: str = None
    key: bytes = Field(exclude=True, default=None)

    def model_post_init(self, context: Any) -> None:
        if self.key is None and self.key_base64 is None:
            raise ValueError(
                "One of key or key_base64 must be provided!"
            )

        elif self.key is not None:
            converted_key = base64.b64encode(self.key).decode("utf-8")
            if self.key_base64 is None:
                self.key_base64 = converted_key

            elif converted_key != self.key_base64:
                raise ValueError(
                    "The values provided for key and key_base64 do not match!"
                )

        elif self.key_base64 is not None:
            converted_base64 = base64.b64decode(self.key_base64)
            self.key = converted_base64


class ResponseIDWithKey(KeyAndBase64Key):
    data_id: uuid.UUID


class ResponseID(SQLModel):
    data_id: uuid.UUID
