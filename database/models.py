from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

# Создаем подключение к SQLite 
engine = create_engine('sqlite:///database/matrix.db', echo=False)
Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    username = Column(String, nullable=False)
    
    matrices = relationship("Matrix", back_populates="user")

class Matrix(Base):
    __tablename__ = 'matrices'
    id = Column(Integer, primary_key=True)
    name = Column(String)
    data = Column(String) 
    user_id = Column(Integer, ForeignKey('users.id'))
    
    user = relationship("User", back_populates="matrices")

class Operation(Base):
    __tablename__ = 'operations'
    id = Column(Integer, primary_key=True)
    operation_type = Column(String) 
    result_data = Column(String) 
    
    matrix1_id = Column(Integer, ForeignKey('matrices.id'))
    matrix2_id = Column(Integer, ForeignKey('matrices.id'), nullable=True)

# Функция для создания таблиц
def init_db():
    Base.metadata.create_all(engine)

# Функция для получения сессии
def get_session():
    Session = sessionmaker(bind=engine)
    return Session()