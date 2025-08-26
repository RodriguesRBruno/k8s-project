
from __future__ import annotations
from typing import TYPE_CHECKING
from fastapi import HTTPException
from http import HTTPStatus
from cryptography.fernet import Fernet, InvalidToken
from app.api.dependencies import DBSessionDep
from app.config import settings
from app.models import SavedFile, ReturnFile

if TYPE_CHECKING:
    import uuid
    from fastapi import UploadFile
    from app.api.dependencies import DBSessionDep

def validate_input_file_size(input_file: UploadFile):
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


def get_file(session: DBSessionDep, file_id: uuid.UUID) -> ReturnFile:
    file = session.get(entity=SavedFile, ident=file_id)
    if not file:
        raise HTTPException(status_code=HTTPStatus.NOT_FOUND, detail="File not found")
    
    return_file = ReturnFile.model_validate(file)
    return return_file

def _commit_file_to_db(saved_file_obj: SavedFile, db_session: DBSessionDep) -> SavedFile:
    file_for_db = SavedFile.model_validate(saved_file_obj)
    db_session.add(file_for_db)
    db_session.commit()
    db_session.refresh(file_for_db)
    return file_for_db

def save_raw_file_to_db(data_bytes: bytes, filename: str, db_session: DBSessionDep) -> SavedFile:
    file_model = SavedFile(data=data_bytes, filename=filename)
    return _commit_file_to_db(saved_file_obj=file_model, db_session=db_session)

def save_file_obj_to_db(file_obj: SavedFile, db_session: DBSessionDep) -> SavedFile:
    return _commit_file_to_db(saved_file_obj=file_obj, db_session=db_session)

def encrypt_file(file_bytes: bytes, filename: str) -> tuple[SavedFile, bytes]:
    key = Fernet.generate_key()
    encryptor = Fernet(key)
    encrypted_data = encryptor.encrypt(data=file_bytes)
    encrypted_data_obj = SavedFile(data=encrypted_data, filename=filename)
    return encrypted_data_obj, key

def decrypt_file(encrypted_file_obj: SavedFile, key: bytes) -> SavedFile:
    decryptor = Fernet(key)
    try:
        decrypted_data = decryptor.decrypt(encrypted_file_obj.data)
        decrypted_data_obj = ReturnFile(data_id=encrypted_file_obj.data_id,
                                        filename=encrypted_file_obj.filename,
                                        data=decrypted_data)
    except InvalidToken:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail='Key does not match data present in the server!'
        )
    return decrypted_data_obj