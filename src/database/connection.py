from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

Base = declarative_base()

def create_db_engine(database_url: str) -> Engine:
    connect_args = {'check_same_thread': False} if 'sqlite' in database_url else {}

    return create_engine(
        database_url,
        echo=False,
        connect_args=connect_args
    )

def create_session_factory(engine: Engine) -> sessionmaker:
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)
    