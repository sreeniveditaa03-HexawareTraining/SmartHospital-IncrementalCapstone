"""Configuration reader and SQL Server connection helper."""

from __future__ import annotations

import configparser
from pathlib import Path
import pyodbc


class PropertyUtil:
    """Reads database properties and builds a SQL Server ODBC connection string."""

    DEFAULT_PATH = Path(__file__).resolve().parents[2] / "config" / "db.properties"

    @staticmethod
    def get_property_string(file_path: str | Path | None = None) -> str:
        path = Path(file_path) if file_path else PropertyUtil.DEFAULT_PATH
        parser = configparser.ConfigParser()
        parser.read(path, encoding="utf-8")

        section = parser["database"]
        driver = section.get("driver", "ODBC Driver 18 for SQL Server")
        host = section.get("host", "localhost")
        port = section.get("port", "")
        database = section.get("database", "SmartHospitalDB")
        trust_cert = section.get("trust_server_certificate", "yes")
        use_windows_auth = section.get("trusted_connection", "yes").lower() in {
            "yes", "true", "1"
        }

        server = f"{host},{port}" if port and "," not in host else host
        connection_string = (
            f"DRIVER={{{driver}}};"
            f"SERVER={server};"
            f"DATABASE={database};"
        )

        if use_windows_auth:
            connection_string += "Trusted_Connection=yes;"
        else:
            user = section.get("user", "")
            password = section.get("password", "")
            connection_string += f"UID={user};PWD={password};"

        return connection_string + f"TrustServerCertificate={trust_cert};"


class DBConnection:
    """Manages a static SQL Server connection."""

    connection: pyodbc.Connection | None = None

    @staticmethod
    def get_connection(file_path: str | Path | None = None) -> pyodbc.Connection:
        if DBConnection.connection is None:
            conn_str = PropertyUtil.get_property_string(file_path)
            DBConnection.connection = pyodbc.connect(conn_str, autocommit=False)
        return DBConnection.connection

    @staticmethod
    def close_connection() -> None:
        if DBConnection.connection is not None:
            DBConnection.connection.close()
            DBConnection.connection = None
