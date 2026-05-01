# Developer Guide - AI Theft Detection System

Complete guide for developing, testing, and extending the microservices.

## Table of Contents

1. [Project Structure](#project-structure)
2. [Shared Libraries](#shared-libraries)
3. [Implementing New Endpoints](#implementing-new-endpoints)
4. [Database Migrations](#database-migrations)
5. [Testing](#testing)
6. [Best Practices](#best-practices)

## Project Structure

```
theft-detection-system/
├── services/               # Microservices
│   ├── pos-integration-service/     ✅ Fully implemented
│   ├── video-retrieval-service/     ✅ Fully implemented
│   └── event-service/               📝 Template for extension
├── shared/                # Shared libraries
│   ├── database/          # Database session & base model
│   ├── models/            # Common models
│   ├── auth/              # Authentication middleware
│   └── utils/             # Logging, responses
├── infrastructure/        # Deployment configs
│   ├── docker/            # Docker Compose
│   └── kubernetes/        # K8s manifests
└── tests/                 # Integration tests
```

## Shared Libraries

### Database (`shared/database/base.py`)

```python
from shared.database.base import get_db, Base

# Use in endpoints as dependency
@router.get("/items")
async def get_items(db: AsyncSession = Depends(get_db)):
    query = select(Item)
    result = await db.execute(query)
    return result.scalars().all()
```

### Authentication (`shared/auth/`)

#### API Key Authentication

```python
from shared.auth.api_key import verify_api_key

@router.get("/protected", dependencies=[Depends(verify_api_key)])
async def protected_endpoint():
    return {"message": "Access granted"}
```

#### JWT Authentication

```python
from shared.auth.jwt import verify_jwt_token, create_jwt_token

# Create token (login endpoint)
token = create_jwt_token({"sub": "user123", "role": "admin"})

# Verify token (protected endpoints)
@router.get("/admin")
async def admin_only(token_data: dict = Depends(verify_jwt_token)):
    user_id = token_data["sub"]
    return {"user_id": user_id}
```

### Logging (`shared/utils/logger.py`)

```python
from shared.utils.logger import get_logger

logger = get_logger(__name__, service_name="my-service")

logger.info("Processing request", extra={
    "extra_fields": {
        "transaction_id": "txn_123",
        "user_id": "user_456"
    }
})
```

### Response Formatting (`shared/utils/response.py`)

```python
from shared.utils.response import success_response, error_response, paginated_response

# Success response
return success_response(data={"id": 123}, message="Created successfully")

# Error response
return error_response(
    message="Validation failed",
    error_code="VALIDATION_ERROR",
    details={"field": "email", "issue": "Invalid format"}
)

# Paginated response
return paginated_response(items=results, total=100, page=1, page_size=10)
```

## Implementing New Endpoints

### Step-by-Step Guide

#### 1. Create Database Model

`app/models/my_model.py`:

```python
from sqlalchemy import Column, String
from shared.models.base import BaseModel

class MyModel(BaseModel):
    __tablename__ = "my_table"

    name = Column(String(255), nullable=False)
    description = Column(String(1000), nullable=True)
```

#### 2. Create Pydantic Schemas

`app/schemas/my_schema.py`:

```python
from pydantic import BaseModel, Field

class MyRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = None

class MyResponse(BaseModel):
    id: str
    name: str
    description: str | None

    class Config:
        from_attributes = True
```

#### 3. Create Endpoint

`app/api/v1/endpoints/my_endpoint.py`:

```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.schemas.my_schema import MyRequest, MyResponse
from app.models.my_model import MyModel
from shared.database.base import get_db
from shared.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__, service_name="my-service")

@router.post("/items", response_model=MyResponse, status_code=status.HTTP_201_CREATED)
async def create_item(
    item: MyRequest,
    db: AsyncSession = Depends(get_db)
) -> MyResponse:
    """Create a new item."""

    # Create model instance
    new_item = MyModel(
        name=item.name,
        description=item.description
    )

    # Save to database
    db.add(new_item)
    await db.commit()
    await db.refresh(new_item)

    logger.info(f"Created item: {new_item.id}")

    return MyResponse(
        id=str(new_item.id),
        name=new_item.name,
        description=new_item.description
    )

@router.get("/items/{item_id}", response_model=MyResponse)
async def get_item(
    item_id: str,
    db: AsyncSession = Depends(get_db)
) -> MyResponse:
    """Get item by ID."""

    query = select(MyModel).where(MyModel.id == item_id)
    result = await db.execute(query)
    item = result.scalar_one_or_none()

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item {item_id} not found"
        )

    return MyResponse(
        id=str(item.id),
        name=item.name,
        description=item.description
    )
```

#### 4. Register Router

`app/main.py`:

```python
from app.api.v1.endpoints import my_endpoint

app.include_router(
    my_endpoint.router,
    prefix="/api/v1",
    tags=["My Items"]
)
```

## Database Migrations

### Using Alembic

#### Create New Migration

```bash
cd services/my-service

# Auto-generate migration from model changes
alembic revision --autogenerate -m "Add my_table"

# Edit the generated file in alembic/versions/
# Review SQL statements carefully!

# Apply migration
alembic upgrade head
```

#### Manual Migration

```bash
# Create empty migration
alembic revision -m "Add custom index"

# Edit the file and add SQL
def upgrade():
    op.execute("""
        CREATE INDEX idx_my_custom ON my_table(field1, field2);
    """)

def downgrade():
    op.execute("""
        DROP INDEX idx_my_custom;
    """)
```

#### Common Migration Operations

```python
# Add column
op.add_column('table_name',
    sa.Column('new_column', sa.String(255), nullable=True)
)

# Modify column
op.alter_column('table_name', 'column_name',
    type_=sa.String(500),
    nullable=False
)

# Add index
op.create_index('idx_column', 'table_name', ['column'])

# Add foreign key
op.create_foreign_key(
    'fk_table_ref',
    'table_name', 'ref_table',
    ['column_id'], ['id']
)
```

## Testing

### Unit Tests

`tests/unit/test_endpoints.py`:

```python
import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_create_item():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/items",
            json={"name": "Test Item", "description": "Test"}
        )

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Item"
```

### Integration Tests

```python
import pytest
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

@pytest.mark.asyncio
async def test_full_workflow():
    # Create transaction via POS service
    # Query transaction via Video service
    # Verify data consistency
    pass
```

### Run Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run all tests
pytest tests/

# Run specific test file
pytest tests/unit/test_endpoints.py -v

# Run with coverage
pytest --cov=app tests/
```

## Best Practices

### 1. Error Handling

```python
from fastapi import HTTPException, status

# Always use appropriate status codes
raise HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,  # Not 200!
    detail="Resource not found"
)

# Catch specific exceptions
try:
    result = await some_operation()
except ValueError as e:
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=str(e)
    )
except Exception as e:
    logger.error(f"Unexpected error: {e}", exc_info=True)
    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Internal server error"
    )
```

### 2. Database Queries

```python
# ✅ Good: Use async/await
result = await db.execute(query)
items = result.scalars().all()

# ❌ Bad: Blocking calls
items = db.query(Model).all()  # Don't use sync query!

# ✅ Good: Use indexes
query = select(Transaction).where(
    Transaction.transaction_id == txn_id  # Indexed field
)

# ✅ Good: Limit results
query = select(Transaction).limit(100)
```

### 3. Input Validation

```python
from pydantic import BaseModel, Field, validator

class ItemRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    quantity: int = Field(..., gt=0, le=1000)

    @validator('name')
    def name_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError('Name cannot be empty')
        return v.strip()
```

### 4. Logging

```python
# ✅ Good: Structured logging with context
logger.info(
    "Processing transaction",
    extra={"extra_fields": {
        "transaction_id": txn_id,
        "store_id": store_id,
        "amount": amount
    }}
)

# ❌ Bad: Unstructured logging
logger.info(f"Processing {txn_id} at store {store_id}")
```

### 5. API Documentation

```python
@router.get(
    "/items/{item_id}",
    response_model=ItemResponse,
    summary="Get Item by ID",
    description="Retrieve detailed information for a specific item",
    responses={
        200: {"description": "Item found"},
        404: {"description": "Item not found"},
        500: {"description": "Internal server error"}
    }
)
async def get_item(
    item_id: str = Path(..., description="Unique item identifier"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get item by ID.

    Detailed explanation here...
    """
    pass
```

### 6. Environment Variables

```python
# Use pydantic-settings for type-safe config
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"

settings = Settings()
```

### 7. Dependency Injection

```python
# Reuse dependencies
async def get_current_user(token: str = Depends(verify_jwt_token)):
    # Extract user from token
    return {"user_id": token["sub"]}

@router.get("/profile")
async def get_profile(current_user: dict = Depends(get_current_user)):
    return {"user": current_user}
```

## Common Patterns

### Pagination

```python
@router.get("/items")
async def list_items(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    # Count total
    count_query = select(func.count()).select_from(Item)
    total = (await db.execute(count_query)).scalar()

    # Query with offset/limit
    query = select(Item).offset(skip).limit(limit)
    result = await db.execute(query)
    items = result.scalars().all()

    return paginated_response(items, total, skip // limit + 1, limit)
```

### Filtering

```python
@router.get("/items")
async def list_items(
    status: Optional[str] = None,
    category: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    query = select(Item)

    conditions = []
    if status:
        conditions.append(Item.status == status)
    if category:
        conditions.append(Item.category == category)

    if conditions:
        query = query.where(and_(*conditions))

    result = await db.execute(query)
    return result.scalars().all()
```

## Troubleshooting

### Import Errors

```python
# Add parent directory to path (at top of file)
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))
```

### Database Connection Issues

```bash
# Check connection string format
postgresql+asyncpg://user:pass@host:port/dbname

# Test connection
docker-compose exec postgres psql -U theft_user -d theft_detection
```

### CORS Errors

```python
# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Async](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Alembic Tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html)
