from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import AsyncSessionLocal
from app.models import Transaction
from app.schemas import TransactionCreate

router = APIRouter()


# DB Dependency
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


@router.post("/transaction")
async def create_transaction(
    data: TransactionCreate,
    db: AsyncSession = Depends(get_db)
):
    new_txn = Transaction(
        user_id=data.user_id,
        amount=data.amount,
        location=data.location
    )

    db.add(new_txn)
    await db.commit()
    await db.refresh(new_txn)

    return {
        "message": "Transaction Created Successfully",
        "id": new_txn.id
    }
