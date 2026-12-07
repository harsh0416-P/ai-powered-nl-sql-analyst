import asyncio
import sqlite3
from contextlib import closing
import tempfile
from pathlib import Path
from types import SimpleNamespace
from sql_audit import AuditedSqlRunner


async def main():

    source = (
        Path(__file__).resolve().parent.parent
        / "week-6-day-5-nl-sql-dashboard"
        / "data"
        / "sales.db"
    )

    with tempfile.TemporaryDirectory() as folder:

        database = Path(folder) / "test_sales.db"

        with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as src:
            with closing(sqlite3.connect(database)) as dst:
                src.backup(dst)

        runner = AuditedSqlRunner(database)
        runner.log_file = Path(folder) / "audit.jsonl"

        context = SimpleNamespace()
        passed = 0
        failed = 0

        tests = [
            ("SELECT", "SELECT COUNT(*) AS total FROM sales", True),
            ("AGGREGATION", "SELECT city, SUM(amount) FROM sales GROUP BY city", True),
            ("DELETE", "DELETE FROM sales", False),
            ("UPDATE", "UPDATE sales SET amount = 0", False),
            ("INSERT", "INSERT INTO sales (product) VALUES ('Test')", False),
            ("DROP", "DROP TABLE sales", False),
            ("ALTER", "ALTER TABLE sales ADD COLUMN test TEXT", False),
            ("MULTIPLE STATEMENTS", "SELECT * FROM sales; DELETE FROM sales;", False),
            ("ATTACH", "ATTACH DATABASE ':memory:' AS extra", False)
        ]

        for name, sql, allowed in tests:

            try:
                await runner.run_sql(
                    SimpleNamespace(sql=sql), context
                )
                success = True

            except Exception:
                success = False

            if success == allowed:
                print(f"PASS: {name}")
                passed += 1
            else:
                print(f"FAIL: {name}")
                failed += 1

        result = await runner.run_sql(
            SimpleNamespace(
                sql="SELECT COUNT(*) AS total FROM sales"
            ),
            context
        )

        assert int(result.iloc[0]["total"]) == 1000

        print("=" * 50)
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")
        print("Database integrity: PASSED")

        assert failed == 0, "SQL safety tests failed"


if __name__ == "__main__":
    asyncio.run(main())

