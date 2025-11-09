from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker

# 🧠 MySQL connection string
# ⚠️ If your port is 3307, change it below. If MySQL has a password, put it after root:
# mysql://root:PASSWORD@localhost:PORT/exam_seating

DATABASE_URL = "mysql://root:@localhost:3306/exam_seating"

engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False)
Base = declarative_base()

# ---------- Student Table ----------
class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    roll = Column(String(20), unique=True)
    name = Column(String(100))
    branch = Column(String(50))
    subject = Column(String(100))

    def to_dict(self):
        return {
            "id": self.id,
            "roll": self.roll,
            "name": self.name,
            "branch": self.branch,
            "subject": self.subject
        }

# ---------- Create Tables if Not Exists ----------
def init_db():
    Base.metadata.create_all(bind=engine)
