from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import init_db
from app.api import operators, sources, contacts, leads, stats


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler for database initialization."""
    init_db()
    yield


app = FastAPI(
    title="CRM Lead Distribution System",
    description="Mini-CRM system for distributing leads among operators by sources",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(operators.router)
app.include_router(sources.router)
app.include_router(contacts.router)
app.include_router(leads.router)
app.include_router(stats.router)


@app.get("/")
def root():
    """Root endpoint with API documentation links."""
    return {
        "message": "CRM Lead Distribution System API",
        "docs": "/docs",
        "redoc": "/redoc"
    }

