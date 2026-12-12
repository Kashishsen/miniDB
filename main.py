"""
MiniDB - Mini Database Management System
Main Application Entry Point

Educational Academic DBMS Project for BCA 2nd Year.
Run with:
    python main.py
Or in CLI mode:
    python main.py --cli
"""

import sys
import argparse
from app.controller import AppController


def run_gui():
    """Initializes and runs the CustomTkinter desktop GUI."""
    try:
        from gui.main_window import MainWindow

        controller = AppController()

        # If no databases exist on disk on initial run, automatically generate CollegeDB sample
        existing_dbs = controller.list_databases()
        if not existing_dbs:
            controller.create_sample_database()
        else:
            # Auto-open first database
            controller.open_database(existing_dbs[0]["name"])

        app = MainWindow(controller)
        app.mainloop()

    except Exception as e:
        print(f"[MiniDB Launch Error] {e}")
        import traceback
        traceback.print_exc()
        print("\nFalling back to CLI mode...")
        run_cli()


def run_cli():
    """Fallback interactive CLI console for testing and headless environments."""
    print("=" * 65)
    print("MiniDB — Mini Database Management System (Interactive CLI Console)")
    print("Type SQL queries, or 'EXIT' to quit, 'SAMPLE' to load CollegeDB.")
    print("=" * 65)

    controller = AppController()
    dbs = controller.list_databases()
    if dbs:
        controller.open_database(dbs[0]["name"])
        print(f"Connected to database: {controller.active_db.name}")
    else:
        controller.create_sample_database()
        print(f"Generated and opened: {controller.active_db.name}")

    while True:
        try:
            db_name = controller.active_db.name if controller.active_db else "None"
            prompt = input(f"\nMiniDB [{db_name}]> ").strip()

            if not prompt:
                continue

            upper = prompt.upper()
            if upper in ("EXIT", "QUIT"):
                print("Exiting MiniDB. Goodbye!")
                break

            if upper == "SAMPLE":
                controller.create_sample_database()
                print("CollegeDB sample created/opened successfully.")
                continue

            if upper == "HELP":
                print("Available Commands:")
                print("  SELECT * FROM <table_name>;")
                print("  INSERT INTO <table_name> VALUES (...);")
                print("  CREATE TABLE <table_name> (col1 TYPE, ...);")
                print("  CREATE INDEX ON <table_name> (col) USING HASH|BST;")
                print("  UPDATE <table_name> SET col = val WHERE ...;")
                print("  DELETE FROM <table_name> WHERE ...;")
                print("  SAMPLE - reload demo CollegeDB")
                print("  EXIT - close application")
                continue

            # Execute Query
            result = controller.execute_query(prompt)
            if result.success:
                print(f"✅ {result.message} (Time: {result.execution_time_ms:.3f} ms)")
                if result.rows:
                    # Print formatted table
                    col_widths = [max(len(str(c)), 10) for c in result.columns]
                    header_str = " | ".join(f"{c:<{w}}" for c, w in zip(result.columns, col_widths))
                    sep_str = "-+-".join("-" * w for w in col_widths)
                    print(header_str)
                    print(sep_str)
                    for r in result.rows:
                        row_str = " | ".join(f"{str(v):<{w}}" for v, w in zip(r, col_widths))
                        print(row_str)
            else:
                print(f"❌ {result.message}")

        except (KeyboardInterrupt, EOFError):
            print("\nExiting MiniDB.")
            break
        except Exception as e:
            print(f"Error: {e}")


def main():
    parser = argparse.ArgumentParser(description="MiniDB DBMS Desktop Application")
    parser.add_argument("--cli", action="store_true", help="Launch in interactive command-line mode")
    parser.add_argument("--sample", action="store_true", help="Generate sample CollegeDB database")
    args = parser.parse_args()

    if args.sample:
        c = AppController()
        c.create_sample_database()
        print("Sample database CollegeDB created successfully.")
        return

    if args.cli:
        run_cli()
    else:
        run_gui()


if __name__ == "__main__":
    main()
