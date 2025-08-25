from __future__ import annotations
import uuid
from typing import Any

from fastapi import APIRouter, HTTPException, File, UploadFile
from typing import TYPE_CHECKING
from app.api.dependencies import DBSessionDep
from app.models import (
    EncryptedFile,
    UnencryptedFile,
    ResponseID,
    ReturnEncryptedFile,
    ReturnDecryptedFile,
    ReturnUnencryptedFile,
    ResponseIDWithKey,
)

from http import HTTPStatus
from app.config import settings

if TYPE_CHECKING:
    from sqlmodel import SQLModel

router = APIRouter(prefix="/files", tags=["items"])


def _get_file(session: DBSessionDep, file_id: uuid.UUID, entity: type[SQLModel]):
    print(f'{type(entity)=}')
    print(f'{entity=}')
    print(f'{entity.__name__=}')
    file = session.get(entity=entity, ident=file_id)
    if not file:
        raise HTTPException(status_code=HTTPStatus.NOT_FOUND, detail="File not found")
    return file

def _validate_input_file_size(input_file: UploadFile):
    file_size = input_file.size
    if not file_size:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail=f"Input file is empty",
        )
    elif file_size > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
            detail=f"Input file too large. Max allowed size: {settings.MAX_FILE_SIZE} bytes.",
        )
    
@router.get("/unencrypted/{file_id}", response_model=ReturnUnencryptedFile)
def get_unencrypted_file(session: DBSessionDep, file_id: uuid.UUID) -> Any:
    """
    Retrieve a decrypted file by ID
    """
    print('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa')
    file = _get_file(session=session, file_id=file_id, entity=UnencryptedFile)
    print('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa')
    return file


@router.get("/{file_id}/encrypted", response_model=ReturnEncryptedFile)
def get_encrypted_file(session: DBSessionDep, file_id: uuid.UUID) -> Any:
    """
    Retrieve a decrypted file by ID
    """
    file = _get_file(session=session, file_id=file_id, entity=EncryptedFile)
    return file


@router.post("/encrypted/", response_model=ResponseID)
def upload_and_encrypt_file(
    *, session: DBSessionDep, input_file: UploadFile = File(...),
) -> Any:
    """
    Uploads a file to the server.
    Only the encrypted file is stored.
    """
    _validate_input_file_size(input_file)
    # TODO encryption logic
    encrypted_bytes = input_file.file.read()

    file_model = EncryptedFile(encrypted_data=encrypted_bytes, filename=input_file.filename)
    file_for_db = EncryptedFile.model_validate(file_model)
    session.add(file_for_db)
    session.commit()
    session.refresh(file_for_db)

    response = ResponseIDWithKey(data_id=file_for_db.data_id,
                                 key=b'todo')
    return response

@router.post("/unencrypted/", response_model=ResponseID)
def upload_file(
    *, session: DBSessionDep, input_file: UploadFile = File(...),
) -> Any:
    """
    Uploads a file to the server.
    Only the encrypted file is stored.
    """
    _validate_input_file_size(input_file)
    # TODO encryption logic
    data_bytes = input_file.file.read()

    print('----------------------------------------------------------')
    print(f'{data_bytes=}')
    print(f'{type(data_bytes)=}')
    print(f'{input_file.file=}')
    print(f'{input_file.file.read()=}')
    print(f'{input_file.size=}')
    print(f'{input_file.filename=}')
    print('----------------------------------------------------------')
    file_model = UnencryptedFile(data=data_bytes, filename=input_file.filename)
    file_for_db = UnencryptedFile.model_validate(file_model)
    session.add(file_for_db)
    session.commit()
    session.refresh(file_for_db)

    response = ResponseID(data_id=file_for_db.data_id)
    return response
