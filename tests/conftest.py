import pytest
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app
from httpx import AsyncClient


# Тестовая база данных в памяти
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestSessionLocal = async_sessionmaker(
    test_engine, class_=AsyncSession, expire_on_commit=False
)


@pytest.fixture(scope="function")
async def db_session():
    """Создает тестовую сессию БД"""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with TestSessionLocal() as session:
        yield session
    
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture(scope="function")
async def client(db_session):
    """Создает тестовый async клиент"""
    async def override_get_db():
        yield db_session
    
    app.dependency_overrides[get_db] = override_get_db
    
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
    
    app.dependency_overrides.clear()


@pytest.fixture
async def sample_user(db_session):
    """Создает тестового пользователя"""
    from app.models.user import User
    user = User(id=1, preferred_currency="RUB")
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest.fixture
async def sample_fx_rate(db_session):
    """Создает тестовый валютный курс"""
    from app.models.fx_rate import FxRate
    from datetime import date
    import uuid
    
    fx_rate = FxRate(
        id=uuid.uuid4(),
        base_currency="USD",
        quote_currency="RUB",
        rate=85.0,
        as_of_date=date.today(),
        source="test",
    )
    db_session.add(fx_rate)
    await db_session.commit()
    await db_session.refresh(fx_rate)
    return fx_rate
