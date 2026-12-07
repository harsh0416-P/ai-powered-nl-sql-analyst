
import json
from contextvars import ContextVar
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

import pandas as pd


SQL_RESULTS = ContextVar('sql_results', default=None)

class AuditedSqlRunner:

    def __init__(self, database_path):
        self.database_path = Path(database_path).resolve()
        self.log_file = Path(__file__).resolve().parent / "sql_audit.jsonl"

    async def run_sql(self, args, context):

        sql = args.sql.strip()

        entry = {
            "timestamp": datetime.now().isoformat(),
            "sql": sql,
            "status": "executing"
        }

        try:
            # Open SQLite in genuine read-only mode.
            uri = f"{self.database_path.as_uri()}?mode=ro"

            with closing(sqlite3.connect(uri, uri=True)) as connection:
                connection.execute("PRAGMA query_only = ON")

                allowed_actions = {
                    sqlite3.SQLITE_SELECT,
                    sqlite3.SQLITE_READ,
                    sqlite3.SQLITE_FUNCTION,
                    sqlite3.SQLITE_RECURSIVE
                }

                def authorize(action, arg1, arg2, db_name, trigger):
                    if action in allowed_actions:
                        return sqlite3.SQLITE_OK

                    return sqlite3.SQLITE_DENY

                connection.set_authorizer(authorize)

                result = pd.read_sql_query(sql, connection)

            entry["status"] = "success"
            entry["row_count"] = len(result)

            captured = SQL_RESULTS.get()

            if captured is not None:
                captured.append({
                    "sql": sql,
                    "row_count": len(result),
                    "columns": list(result.columns),
                    "rows": json.loads(
                        result.to_json(orient="records")
                    )
                })

            return result

        except Exception as error:
            entry["status"] = "failed"
            entry["error"] = str(error)
            raise

        finally:
            with self.log_file.open("a", encoding="utf-8") as file:
                file.write(json.dumps(entry) + "\n")



