# 🔐 Secure Transaction API

A secure transaction processing API built using **FastAPI** and **PostgreSQL**.

## 🚀 Features

- User Authentication (JWT)
- Secure Transaction Handling
- Database Integration with PostgreSQL
- Modular Project Structure
- RESTful API Design

## 🛠 Tech Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- JWT Authentication

## 📂 Project Structure

secure-transaction-api/
│
├── app/
│   ├── auth.py
│   ├── database.py
│   ├── models.py
│   ├── routes.py
│   └── schemas.py
│
├── main.py
└── README.md

## ▶️ How to Run

```bash
pip install -r requirements.txt
uvicorn main:app --reload
