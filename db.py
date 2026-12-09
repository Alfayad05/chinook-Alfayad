from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# root, sans mot de passe sous XAMPP
engine = create_engine("mysql+pymysql://root:@localhost/chinook")
SessionLocal = sessionmaker(engine)
