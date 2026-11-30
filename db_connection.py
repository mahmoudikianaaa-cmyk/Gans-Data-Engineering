from pathlib import Path
from dotenv import dotenv_values
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

config = dotenv_values(Path(__file__).parent / ".env")

connection_url = URL.create(
    drivername="mysql+pymysql",
    username=config["DB_USER"],
    password=config["DB_PASSWORD"],
    host=config["DB_HOST"],
    port=int(config["DB_PORT"]),
    database=config["DB_NAME"]
)

engine = create_engine(connection_url)