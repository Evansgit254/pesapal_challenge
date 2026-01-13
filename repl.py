import sys
from rdbms_core import RDBMS
from sql_parser import SQLParser

class REPL:
    def __init__(self):
        self.db = RDBMS("pesapal_db.json")
        self.parser = SQLParser()

    def run(self):
        print("Pesapal RDBMS REPL (Type '.exit' to quit)")
        while True:
            try:
                query = input("sql> ").strip()
                if not query:
                    continue
                if query.lower() == ".exit":
                    break
                if query.lower() == ".tables":
                    print("Tables:", list(self.db.tables.keys()))
                    continue

                parsed = self.parser.parse_query(query)
                if not parsed:
                    print("Error: Could not parse query.")
                    continue

                self.execute(parsed)
            except KeyboardInterrupt:
                print("\nExiting...")
                break
            except Exception as e:
                print(f"Error: {e}")

    def execute(self, parsed):
        action = parsed["action"]
        if action == "CREATE":
            self.db.create_table(parsed["table"], parsed["schema"], parsed["pk"])
            print(f"Table '{parsed['table']}' created.")
        
        elif action == "INSERT":
            table = self.db.get_table(parsed["table"])
            if parsed.get("shorthand"):
                # Map values to schema
                cols = list(table.schema.keys())
                row = {}
                for i, val in enumerate(parsed["values"]):
                    col_name = cols[i]
                    col_type = table.schema[col_name]
                    row[col_name] = int(val) if col_type == "INTEGER" else val
                table.insert(row)
            else:
                # Type conversion based on schema
                row = parsed["row"]
                for col, val in row.items():
                    col_type = table.schema[col]
                    if col_type == "INTEGER":
                        row[col] = int(val)
                table.insert(row)
            self.db.save()
            print("Row inserted successfully.")

        elif action == "SELECT":
            if parsed.get("join_table"):
                # Join logic
                # join_on = (t1_name, t1_col, t2_name, t2_col)
                t1, c1, t2, c2 = parsed["join_on"]
                results = self.db.join(t1, t2, c1, c2)
                # Apply filters if any
                filters = parsed["filters"]
                if filters:
                    results = [r for r in results if all(r.get(f"{t1}_{k}") == v or r.get(f"{t2}_{k}") == v for k, v in filters.items())]
                self.print_results(results)
            else:
                table = self.db.get_table(parsed["table"])
                # Type conversion for filters
                filters = parsed["filters"]
                for col, val in filters.items():
                    if table.schema[col] == "INTEGER":
                        filters[col] = int(val)
                
                results = table.select(filters)
                self.print_results(results)

    def print_results(self, results):
        if not results:
            print("No results found.")
            return
        
        keys = list(results[0].keys())
        # Print header
        header = " | ".join(f"{k:15}" for k in keys)
        print("-" * len(header))
        print(header)
        print("-" * len(header))
        
        for row in results:
            line = " | ".join(f"{str(row.get(k, '')):15}" for k in keys)
            print(line)
        print(f"({len(results)} rows found)")

if __name__ == "__main__":
    repl = REPL()
    repl.run()
