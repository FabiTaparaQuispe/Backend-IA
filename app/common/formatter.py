from typing import List
from schemas.node import Node
from tabulate import tabulate

def format_table_from_node_class(objects: List[Node]):
    try:

        headers = ["ID", "type", "properties"]
        table_data = []

        for obj in objects:
            table_data.append([obj.id, obj.type, obj.data])

        return tabulate(table_data, headers, tablefmt="pipe")

    except Exception as e:
        print(f"Error formatting table: {e}")
        return "Error formatting table"