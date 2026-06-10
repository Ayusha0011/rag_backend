from sqlalchemy import create_engine, Column, String, Integer, DateTime
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from app.config import DATABASE_URL

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class DocumentMetadata(Base):
    __tablename__ = "document_metadata"

    id = Column(Integer, primary_key=True, autoincrement=True)
    file_name = Column(String)
    chunking_method = Column(String)
    embedding_model = Column(String)
    chunk_count = Column(Integer)
    uploaded_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)
    print("Database tables created.")


def save_metadata(file_name: str, chunking_method: str, embedding_model: str, chunk_count: int):
    session = SessionLocal()
    try:
        record = DocumentMetadata(
            file_name=file_name,
            chunking_method=chunking_method,
            embedding_model=embedding_model,
            chunk_count=chunk_count
        )
        session.add(record)
        session.commit()
        print(f"Metadata saved for {file_name}")
    finally:
        session.close()


def get_all_metadata():
    session = SessionLocal()
    try:
        records = session.query(DocumentMetadata).all()
        return records
    finally:
        session.close()

class BookingMetadata(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key = True, autoincrement = True)
    full_name = Column(String)
    email = Column(String)
    date = Column(String)
    time = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

def save_booking(full_name: str, email: str, date: str, time: str):
    session = SessionLocal()
    try:
        record = BookingMetadata(
            full_name=full_name,
            email=email,
            date=date,
            time=time
        )
        session.add(record)
        session.commit()
        print(f"Booking saved for {full_name}")
    finally:
        session.close()


if __name__ == "__main__":
    init_db()