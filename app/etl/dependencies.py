from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.etl.repository import EtlRepository
from app.etl.service import EtlService


def create_repo(db: Annotated[Session, Depends(get_db)]):
    return EtlRepository(db)


EtlRepositoryDep = Annotated[EtlRepository, Depends(create_repo)]


def create_service(repo: EtlRepositoryDep):
    return EtlService(repo)


EtlServiceDep = Annotated[EtlService, Depends(create_service)]
