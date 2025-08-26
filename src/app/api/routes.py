from __future__ import annotations
import uuid
from typing import Any

from fastapi import APIRouter, File, UploadFile, HTTPException
from app.api.dependencies import DBSessionDep
from app.api.utils import (
    get_file, 
    validate_input_file_size, 
    save_raw_file_to_db,
    save_file_obj_to_db, 
    encrypt_file, 
    decrypt_file
    )
from app.models import (
    ReturnFile,
    ResponseID,
    ResponseIDWithKey,
    KeyAndBase64Key
)
from http import HTTPStatus

router = APIRouter(prefix="/files", tags=["Files"])


@router.get("/{file_id}", response_model=ReturnFile)
def get_unencrypted_file(session: DBSessionDep, file_id: uuid.UUID) -> ReturnFile:
    """
    Retrieve a decrypted file by ID
    """
    file = get_file(session=session, file_id=file_id)
    return file


@router.get("/{file_id}/decrypt", response_model=ReturnFile)
def get_decrypted_file(session: DBSessionDep, file_id: uuid.UUID, decryption_key_base64: str) -> ReturnFile:
    """
    Retrieve a decrypted file by ID
    """
    file = get_file(session=session, file_id=file_id)

    try:
        key_obj = KeyAndBase64Key(key_base64=decryption_key_base64)
        decrypted_file = decrypt_file(
            encrypted_file_obj=file, key=key_obj.key
        )
    except ValueError:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail='Invalid key submited. Please verify that the key is the exact Base64 string obtaind when uploading the file!'
        )

    return decrypted_file


@router.post("/encrypt/", response_model=ResponseIDWithKey)
def upload_and_encrypt_file(
    *, session: DBSessionDep, input_file: UploadFile = File(...),
) -> Any:
    """
    Uploads a file to the server.
    Only the encrypted file is stored.
    """
    validate_input_file_size(input_file)

    original_bytes = input_file.file.read()
    encrypted_file, key = encrypt_file(file_bytes=original_bytes,
                                   filename=input_file.filename)
    
    file_obj = save_file_obj_to_db(file_obj=encrypted_file, db_session=session)

    response = ResponseIDWithKey(data_id=file_obj.data_id,
                                 key=key)
    return response

@router.post("/", response_model=ResponseID)
def upload_file(
    *, session: DBSessionDep, input_file: UploadFile = File(...),
) -> Any:
    """
    Uploads a file to the server.
    Only the encrypted file is stored.
    """
    validate_input_file_size(input_file)

    data_bytes = input_file.file.read()

    file_obj = save_raw_file_to_db(
        data_bytes=data_bytes, 
        filename=input_file.filename,
        db_session=session
    )

    response = ResponseID(data_id=file_obj.data_id)
    return response
