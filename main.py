from fastapi import FastAPI
from app import router

app = FastAPI()

app.include_router(router)

import os
import sys
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import inspect, text
from starlette.exceptions import HTTPException as StarletteHTTPException
from app.database_models import engine
from app.router import router

load_dotenv()

def check_database():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
            if not inspect(conn).has_table("articles"):
                raise RuntimeError("Table 'articles' not found. Check DATABASE_URL.")
    except Exception as e:
        print(f"Database connection failed: {e}")
        sys.exit(1)
    print("Database connected")


check_database()

app = FastAPI()

origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["GET"],
    allow_headers=["*"],
)

app.include_router(router)

def error_response(status: int, message: str):
    return JSONResponse(
        status_code=status,
        content={"success": False, "message": message, "data": None},
    )

@app.exception_handler(StarletteHTTPException)
def http_error(request: Request, exc: StarletteHTTPException):
    return error_response(exc.status_code, str(exc.detail))


@app.exception_handler(RequestValidationError)
def validation_error(request: Request, exc: RequestValidationError):
    first = exc.errors()[0]
    field = ".".join(str(p) for p in first["loc"] if p != "query")
    return error_response(422, f"Invalid parameter '{field}': {first['msg']}")


@app.exception_handler(Exception)
def server_error(request: Request, exc: Exception):
    return error_response(500, "Internal server error")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=int(os.getenv("PORT", 8000)), reload=True)