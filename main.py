from fastapi import FastAPI, Depends, Header, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional

from app.database import engine, get_db
from app.models import Base, Transaction, IdempotencyKey
from app.schemas import TransactionCreate, TransactionResponse
from app.auth import authenticate_user, create_access_token, get_current_user

app = FastAPI()


# ✅ Create tables automatically on startup
@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


# ✅ Root endpoint
@app.get("/")
def read_root():
    return {"message": "SentinelStream API Running 🚀"}


# 🔐 LOGIN ENDPOINT (JWT)
@app.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token = create_access_token(data={"sub": user["username"]})
    return {"access_token": access_token, "token_type": "bearer"}


# 💳 CREATE TRANSACTION (Protected + Idempotency + Fraud Rule)
@app.post("/transaction", response_model=TransactionResponse)
async def create_transaction(
    payload: TransactionCreate,
    idempotency_key: Optional[str] = Header(None),
    current_user: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):

    if not idempotency_key:
        raise HTTPException(status_code=400, detail="Idempotency-Key header missing")

    # 🔎 Check if idempotency key already exists
    result = await db.execute(
        select(IdempotencyKey).where(IdempotencyKey.key == idempotency_key)
    )
    existing_key = result.scalar_one_or_none()

    if existing_key:
        result = await db.execute(
            select(Transaction).where(Transaction.id == existing_key.transaction_id)
        )
        transaction = result.scalar_one()
        return transaction

    # 🔥 Fraud Rule
    is_suspicious = 1 if payload.amount > 10000 else 0

    # ✅ Create new transaction
    new_transaction = Transaction(
        user_id=payload.user_id,
        amount=payload.amount,
        location=payload.location,
        is_suspicious=is_suspicious
    )

    db.add(new_transaction)
    await db.commit()
    await db.refresh(new_transaction)

    # ✅ Save idempotency key
    new_key = IdempotencyKey(
        key=idempotency_key,
        transaction_id=new_transaction.id,
    )

    db.add(new_key)
    await db.commit()

    return new_transaction


# 📋 GET ALL TRANSACTIONS
@app.get("/transactions", response_model=list[TransactionResponse])
async def get_transactions(
    current_user: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Transaction))
    transactions = result.scalars().all()
    return transactions


# 👤 GET TRANSACTIONS BY USER ID
@app.get("/transactions/{user_id}", response_model=list[TransactionResponse])
async def get_user_transactions(
    user_id: int,
    current_user: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Transaction).where(Transaction.user_id == user_id)
    )
    transactions = result.scalars().all()
    return transactions
