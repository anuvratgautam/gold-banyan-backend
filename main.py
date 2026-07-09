from fastapi import FastAPI
from app.auth.router import router as auth_router
from app.users.router import router as users_router
from app.shared.database.db import Base, engine

# Create tables for development
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Gold Banyan API")

app.include_router(auth_router, prefix="/api/auth", tags=["Auth"])
app.include_router(users_router, prefix="/api/users", tags=["Users"])

@app.get("/health")
def health_check():
    return {"status": "ok"}
