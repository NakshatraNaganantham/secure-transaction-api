from pydantic import BaseModel


class TransactionCreate(BaseModel):
    user_id: int
    amount: float
    location: str


class TransactionResponse(BaseModel):
    id: int
    user_id: int
    amount: float
    location: str
    is_suspicious: int

    class Config:
        orm_mode = True
