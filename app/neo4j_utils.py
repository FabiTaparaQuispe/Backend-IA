from settings import get_settings
from neo4j import GraphDatabase
from typing import List, Dict, Optional, Any

from common.formatter import format_table_from_node_class
from schemas.node import Node
from schemas.edge import Edge
from schemas.filtered_node import FilteredNode, FilteredNodeList
from langchain_core.prompts import PromptTemplate

settings = get_settings()
driver = GraphDatabase.driver(settings.NEO4J_URI, auth=(settings.NEO4J_USERNAME, settings.NEO4J_PASSWORD))

def get_neo4j_session():
    try:
        return driver.session()
    except Exception as e:
        print(f"Error creating Neo4j session: {e}")
        raise Exception("Failed to create Neo4j session")

def close_neo4j_driver():
    try:
        driver.close()
    except Exception as e:
        print(f"Error closing Neo4j driver: {e}")

def fetch_nodes_by_categories(session, categories: List[str]) -> List[Dict]:
    try:
        nodes = []
        
        for idx, category in enumerate(categories):
            # Capitalize first letter for Neo4j label convention
            label = category.capitalize()
            
            # Cypher query to fetch nodes by label
            cypher_query = f"""
            MATCH (n:{label})
            RETURN id(n) as internal_id, 
                labels(n) as labels, 
                properties(n) as properties
            LIMIT {settings.NEO4J_LIMIT}
            """
            
            result = session.run(cypher_query)
            
            for record in result:
                nodes.append({
                    "internal_id": record["internal_id"],
                    "labels": record["labels"],
                    "properties": record["properties"],
                    "category": category
                })
        
        return nodes
    except Exception as e:
        print(f"Error fetching nodes: {e}")
        raise Exception("Failed to fetch nodes from Neo4j")

def fetch_edges_between_nodes(session, node_ids: List[int]) -> List[Dict]:
    try:
        if not node_ids:
            return []
        
        # Cypher query to fetch relationships between nodes
        cypher_query = """
        MATCH (source)-[r]->(target)
        WHERE id(source) IN $node_ids AND id(target) IN $node_ids
        RETURN id(r) as edge_id,
            id(source) as source_id,
            id(target) as target_id,
            type(r) as relationship_type,
            properties(r) as properties
        """
        
        result = session.run(cypher_query, node_ids=node_ids)
        
        edges = []
        for record in result:
            edges.append({
                "edge_id": record["edge_id"],
                "source_id": record["source_id"],
                "target_id": record["target_id"],
                "relationship_type": record["relationship_type"],
                "properties": record["properties"]
            })
        
        return edges
    except Exception as e:
        print(f"Error fetching edges: {e}")
        raise Exception("Failed to fetch edges from Neo4j")

def create_node_label(category: str, properties: Dict[str, Any]) -> str:
    try:
        # Common property names that might contain meaningful labels
        label_properties = ["name", "title", "label", "id", "identifier"]
        
        for prop in label_properties:
            if prop in properties:
                return f"{properties[prop]}"
                #return f"{category.capitalize()}: {properties[prop]}"
        
        # Fallback: use first available property or just the category
        if properties:
            first_key = list(properties.keys())[0]
            return f"{category.capitalize()}: {properties[first_key]}"
        
        return f"{category.capitalize()}"
    except Exception as e:
        print(f"Error creating node label: {e}")
        return category.capitalize()

async def transform_nodes_and_filter_by_query(nodes_data: List[Dict], query: str, llm) -> tuple[List[Node], str]:
    try:
        nodes = []
        
        for node in nodes_data:
            # Create a label from the category and properties
            properties = node.get("properties", {})
            category = node.get("category", "unknown")
            
            # Try to create a meaningful label
            label = create_node_label(category, properties)
            
            nodes.append(Node(
                id=node["internal_id"],
                type=category,
                label=label,
                data=properties,
                related=True
            ))

        if not query:
            return nodes, ""

        # Filtering using AI
        summary = format_table_from_node_class(nodes)
        instructions = PromptTemplate.from_template("""
        You are an expert research assistant specializing in semantic filtering and contextual summarization.

        Your task is to analyze the following table of contents and identify which nodes are **relevant** to the user's query or input. 
        A node can represent a paper, author, or journal.

        You must:
        1. Return only the IDs of the relevant nodes.
        2. Write a short, natural-language summary explaining what you found — e.g., how many papers, authors, or journals are related and what kind of relationship they have with the query.
        3. Make the response engaging, as if you're reporting insights to the user (not listing raw data or describing your process).
        4. Never mention the “table of contents,” “nodes,” “IDs,” or “filtering steps.”

        Query/input:
        {query}

        Table of contents:
        {summary}
        """)
        structured_llm = llm.with_structured_output(FilteredNodeList)
        chain = instructions | structured_llm
        result = await chain.ainvoke({ "query": query, "summary": summary })

        if result:
            print(f"Filtered nodes: {result}")
            filtered_nodes = []
            for filtered in result.nodes:
                for node in nodes:
                    if node.id == filtered.id:
                        filtered_nodes.append(node)
                        break
            return filtered_nodes, result.response
        return nodes, ""
    except Exception as e:
        print(f"Error transforming nodes: {e}")
        return [], "Could not filter nodes due to an error"

def transform_edges(edges_data: List[Dict]) -> List[Edge]:
    try:
        edges = []
        
        for edge in edges_data:
            edges.append(Edge(
                id=edge["edge_id"],
                source=edge["source_id"],
                target=edge["target_id"],
                label=edge["relationship_type"]
            ))
        
        return edges
    except Exception as e:
        print(f"Error transforming edges: {e}")
        raise Exception("Failed to transform edges data")

def get_contents(session, node_ids: List[int]) -> List[str]:
    try:
        contents = []
        cypher_query = """
        MATCH (n)
        WHERE id(n) IN $node_ids
        RETURN id(n) as internal_id, 
            labels(n) as labels, 
            properties(n) as properties
        """
        result = session.run(cypher_query, node_ids=node_ids)
        
        for record in result:
            contents.append(f"Node ID: {record['internal_id']}, Labels: {record['labels']}, Properties: {record['properties']}")

        return contents if contents else ["No matching nodes found."]
    except Exception as e:
        print(f"Error getting contents: {e}")
        return ["Error retrieving node contents."]

async def analyze(contents: list[str], llm) -> tuple[List[Node], str]:
    try:
        if not contents or len(contents) < 2:
            return [], "Not enough contents to analyze."
        instructions = PromptTemplate.from_template("""
        You are an expert comparing and analyzing relationships between contents/nodes. You need to explain formally the relationship between the following contents/nodes.

        Node 1:

        {node1}

        Node 2:

        {node2}

        Make the analysis engaging and insightful, as if you're reporting to a user.
        """)
        chain = instructions | llm
        result = await chain.ainvoke({ "node1": contents[0], "node2": contents[1] })

        if result:
            return result.content
        return "Could not analyze the contents."
    except Exception as e:
        print(f"Error transforming nodes: {e}")
        return "Could not analyze the nodes due to an error"