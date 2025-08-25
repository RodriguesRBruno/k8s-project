from sqlmodel import Field, SQLModel
import uuid

class EncryptedFile(SQLModel, table=True):
    data_id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    filename: str = Field(max_length=255)
    encrypted_data: bytes

class UnencryptedFile(SQLModel, table=True):
    data_id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    filename: str = Field(max_length=255)
    data: bytes

class ReturnEncryptedFile(SQLModel):
    data_id: uuid.UUID
    filename: str = Field(max_length=255)
    encrypted_data: bytes

class ReturnUnencryptedFile(SQLModel):
    data_id: uuid.UUID
    filename: str = Field(max_length=255)
    data: bytes

class ReturnDecryptedFile(SQLModel):
    data_id: uuid.UUID
    filename: str = Field(max_length=255)
    decrypted_data: bytes

class ResponseIDWithKey(SQLModel):
    data_id: uuid.UUID
    key: bytes

class ResponseID(SQLModel):
    data_id: uuid.UUID
