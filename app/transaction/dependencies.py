from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.transaction.repository import TransactionOrmRepository
from app.transaction.service import TransactionRepo, TransactionService


def create_repo(db: Annotated[Session, Depends(get_db)]):
    return TransactionOrmRepository(db)


TransactionRepositoryDep = Annotated[TransactionRepo, Depends(create_repo)]


def create_service(repo: TransactionRepositoryDep):
    return TransactionService(repo)


TransactionServiceDep = Annotated[TransactionService, Depends(create_service)]
