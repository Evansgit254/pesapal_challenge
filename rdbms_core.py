import json
import os
from typing import List, Dict, Any, Optional

class Table:
    def __init__(self, name: str, schema: Dict[str, str], primary_key: str):
        self.name = name
        self.schema = schema  # {column_name: type}
        self.primary_key = primary_key
        self.data: Dict[Any, Dict[str, Any]] = {}  # {pk_value: row_dict}
        self.indices: Dict[str, Dict[Any, List[Any]]] = {primary_key: {}}

    def insert(self, row: Dict[str, Any]):
        pk_val = row.get(self.primary_key)
        if pk_val is None:
            raise Exception(f"Primary key '{self.primary_key}' is required.")
        if pk_val in self.data:
            raise Exception(f"Duplicate primary key value: {pk_val}")
        
        # Simple validation
        for col, val in row.items():
            if col not in self.schema:
                raise Exception(f"Unknown column: {col}")
            # Basic type check
            expected_type = self.schema[col]
            if expected_type == "INTEGER" and not isinstance(val, int):
                raise Exception(f"Column {col} expects INTEGER, got {type(val)}")
            if expected_type == "STRING" and not isinstance(val, str):
                raise Exception(f"Column {col} expects STRING, got {type(val)}")

        self.data[pk_val] = row
        # Update indices (currently only PK index is maintained for O(1) lookups)
        self.indices[self.primary_key][pk_val] = pk_val

    def select(self, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        if not filters:
            return list(self.data.values())
        
        # Optimization: Use PK index if available in filters
        if self.primary_key in filters:
            pk_val = filters[self.primary_key]
            row = self.data.get(pk_val)
            if row:
                # Still check other filters if any
                for k, v in filters.items():
                    if row.get(k) != v:
                        return []
                return [row]
            return []

        # Sequential scan for other filters
        results = []
        for row in self.data.values():
            match = True
            for k, v in filters.items():
                if row.get(k) != v:
                    match = False
                    break
            if match:
                results.append(row)
        return results

    def update(self, filters: Dict[str, Any], new_values: Dict[str, Any]):
        rows_to_update = self.select(filters)
        for row in rows_to_update:
            pk_val = row[self.primary_key]
            # If PK is changing, ensure no collisions
            if self.primary_key in new_values:
                new_pk = new_values[self.primary_key]
                if new_pk != pk_val and new_pk in self.data:
                    raise Exception(f"Update failed: Duplicate PK {new_pk}")
                
            updated_row = {**row, **new_values}
            # Remove old PK map if PK changed
            if self.primary_key in new_values and new_values[self.primary_key] != pk_val:
                del self.data[pk_val]
                self.data[new_values[self.primary_key]] = updated_row
            else:
                self.data[pk_val] = updated_row

    def delete(self, filters: Dict[str, Any]):
        rows_to_delete = self.select(filters)
        for row in rows_to_delete:
            pk_val = row[self.primary_key]
            del self.data[pk_val]

class RDBMS:
    def __init__(self, storage_path: str = "db_storage.json"):
        self.storage_path = storage_path
        self.tables: Dict[str, Table] = {}
        self.load()

    def create_table(self, name: str, schema: Dict[str, str], primary_key: str):
        if name in self.tables:
            raise Exception(f"Table '{name}' already exists.")
        self.tables[name] = Table(name, schema, primary_key)
        self.save()

    def get_table(self, name: str) -> Table:
        if name not in self.tables:
            raise Exception(f"Table '{name}' does not exist.")
        return self.tables[name]

    def save(self):
        serialized = {}
        for name, table in self.tables.items():
            serialized[name] = {
                "schema": table.schema,
                "primary_key": table.primary_key,
                "data": list(table.data.values())
            }
        with open(self.storage_path, "w") as f:
            json.dump(serialized, f, indent=2)

    def load(self):
        if not os.path.exists(self.storage_path):
            return
        try:
            with open(self.storage_path, "r") as f:
                content = f.read()
                if not content:
                    return
                data = json.loads(content)
                for name, info in data.items():
                    table = Table(name, info["schema"], info["primary_key"])
                    for row in info["data"]:
                        table.insert(row)
                    self.tables[name] = table
        except Exception as e:
            print(f"Error loading database: {e}")

    def join(self, table1_name: str, table2_name: str, on_col1: str, on_col2: str) -> List[Dict[str, Any]]:
        t1 = self.get_table(table1_name)
        t2 = self.get_table(table2_name)
        
        results = []
        # Simple Nested Loop Join
        for row1 in t1.select():
            val1 = row1.get(on_col1)
            # Optimization: If on_col2 is primary key of t2, use O(1) lookup
            if on_col2 == t2.primary_key:
                row2 = t2.data.get(val1)
                if row2:
                    joined_row = {f"{table1_name}_{k}": v for k, v in row1.items()}
                    joined_row.update({f"{table2_name}_{k}": v for k, v in row2.items()})
                    results.append(joined_row)
            else:
                for row2 in t2.select({on_col2: val1}):
                    joined_row = {f"{table1_name}_{k}": v for k, v in row1.items()}
                    joined_row.update({f"{table2_name}_{k}": v for k, v in row2.items()})
                    results.append(joined_row)
        return results

if __name__ == "__main__":
    # Quick Test
    db = RDBMS("test_db.json")
    try:
        db.create_table("users", {"id": "INTEGER", "name": "STRING"}, "id")
        db.get_table("users").insert({"id": 1, "name": "Evans"})
        db.get_table("users").insert({"id": 2, "name": "Mumo"})
        
        db.create_table("posts", {"id": "INTEGER", "user_id": "INTEGER", "content": "STRING"}, "id")
        db.get_table("posts").insert({"id": 101, "user_id": 1, "content": "Hello RDBMS!"})
        
        print("Users:", db.get_table("users").select())
        print("Join Results:", db.join("users", "posts", "id", "user_id"))
    except Exception as e:
        print(f"Test Error: {e}")
    finally:
        if os.path.exists("test_db.json"):
            os.remove("test_db.json")
