import re
from typing import Dict, Any, List, Optional

class SQLParser:
    @staticmethod
    def parse_create_table(query: str):
        # CREATE TABLE table_name (col1 TYPE PK, col2 TYPE)
        pattern = r"CREATE\s+TABLE\s+(\w+)\s*\((.*)\)"
        match = re.search(pattern, query, re.IGNORECASE)
        if not match:
            return None
        
        table_name = match.group(1)
        columns_raw = match.group(2).split(",")
        schema = {}
        primary_key = None
        
        for col in columns_raw:
            parts = col.strip().split()
            col_name = parts[0]
            col_type = parts[1].upper()
            schema[col_name] = col_type
            if "PRIMARY" in [p.upper() for p in parts] and "KEY" in [p.upper() for p in parts]:
                primary_key = col_name
        
        return {"action": "CREATE", "table": table_name, "schema": schema, "pk": primary_key}

    @staticmethod
    def parse_insert(query: str):
        # INSERT INTO table_name (col1, col2) VALUES (val1, val2)
        pattern = r"INSERT\s+INTO\s+(\w+)\s*\((.*)\)\s*VALUES\s*\((.*)\)"
        match = re.search(pattern, query, re.IGNORECASE)
        if not match:
            # Try shorthand: INSERT INTO table_name VALUES (val1, val2)
            pattern_short = r"INSERT\s+INTO\s+(\w+)\s*VALUES\s*\((.*)\)"
            match_short = re.search(pattern_short, query, re.IGNORECASE)
            if not match_short:
                return None
            table_name = match_short.group(1)
            values = [v.strip().strip("'") for v in match_short.group(2).split(",")]
            # We'll need schema to map these correctly in the engine if shorthand is used
            return {"action": "INSERT", "table": table_name, "values": values, "shorthand": True}
        
        table_name = match.group(1)
        cols = [c.strip() for c in match.group(2).split(",")]
        vals = [v.strip().strip("'") for v in match.group(3).split(",")]
        row = dict(zip(cols, vals))
        return {"action": "INSERT", "table": table_name, "row": row, "shorthand": False}

    @staticmethod
    def parse_select(query: str):
        # SELECT * FROM table_name WHERE col = val
        # SELECT * FROM t1 JOIN t2 ON t1.id = t2.id
        pattern = r"SELECT\s+(.*)\s+FROM\s+(\w+)(?:\s+JOIN\s+(\w+)\s+ON\s+(\w+)\.(\w+)\s*=\s*(\w+)\.(\w+))?(?:\s+WHERE\s+(.*))?"
        match = re.search(pattern, query, re.IGNORECASE)
        if not match:
            return None
        
        columns = match.group(1).strip()
        table1 = match.group(2)
        table2 = match.group(3)
        join_on = None
        if table2:
            join_on = (match.group(4), match.group(5), match.group(6), match.group(7))
            
        where = match.group(8)
        filters = {}
        if where:
            # Simple col = val
            where_match = re.match(r"(\w+)\s*=\s*(.*)", where)
            if where_match:
                filters[where_match.group(1)] = where_match.group(2).strip().strip("'")
        
        return {
            "action": "SELECT", 
            "columns": columns, 
            "table": table1, 
            "join_table": table2,
            "join_on": join_on,
            "filters": filters
        }

    @staticmethod
    def parse_query(query: str):
        query = query.strip()
        if query.upper().startswith("CREATE"):
            return SQLParser.parse_create_table(query)
        if query.upper().startswith("INSERT"):
            return SQLParser.parse_insert(query)
        if query.upper().startswith("SELECT"):
            return SQLParser.parse_select(query)
        return None
