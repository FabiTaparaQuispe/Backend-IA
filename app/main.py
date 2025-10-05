from neo4j_utils import get_neo4j_session, fetch_nodes_by_categories, fetch_edges_between_nodes, transform_nodes_and_filter_by_query, transform_edges
from schemas.graph_query_response import GraphQueryResponse
from schemas.metadata import Metadata
from langchain_neo4j import GraphCypherQAChain, Neo4jGraph
from langchain_google_genai import ChatGoogleGenerativeAI
from fastapi import FastAPI, Query, HTTPException
from settings import get_settings
from typing import Optional

app = FastAPI(title="Neo4j retriever", version="1.0.0")
settings = get_settings()

VALID_CATEGORIES = settings.NEO4J_NODES.split(',')

@app.post("/retrieve")
async def retrieve(
    query: str
):
    graph = Neo4jGraph(url=settings.NEO4J_URI, username=settings.NEO4J_USERNAME, password=settings.NEO4J_PASSWORD)
    llm = ChatGoogleGenerativeAI(model=settings.GEMINI_MODEL, api_key=settings.GEMINI_API_KEY, max_retries=7)

    chain = GraphCypherQAChain.from_llm(
        llm, graph=graph, verbose=True, allow_dangerous_requests=True
    )

    response = await chain.ainvoke({"query": query})
    print(response)

    return {"message": "Data retrieved from Neo4j"}

@app.get("/graph/query")
async def graph_query(
    categories: str = Query(..., description="Comma-separated list of categories to query"),
    query: Optional[str] = Query(None, description="Query string for AI-based filtering")
):
    categories = categories.strip().replace(" ", "").split(",")
    valid_categories = [cat for cat in categories if cat in VALID_CATEGORIES]

    if not valid_categories:
        raise HTTPException(status_code=400, detail="No valid categories provided.")

    print(f"Querying categories: {valid_categories} with query: {query}")
    llm = ChatGoogleGenerativeAI(model=settings.GEMINI_MODEL, api_key=settings.GEMINI_API_KEY, max_retries=7)

    try:
        with get_neo4j_session() as session:
            # Nodes
            nodes_data = fetch_nodes_by_categories(session, categories)
            nodes, response = await transform_nodes_and_filter_by_query(nodes_data, query, llm)

            # Relations
            filtered_node_ids = [node.id for node in nodes]
            edges_data = fetch_edges_between_nodes(session, filtered_node_ids)
            edges = transform_edges(edges_data)
            
            # Create metadata
            metadata = Metadata(
                totalNodes=len(nodes),
                totalEdges=len(edges),
                categoriesQueried=categories
            )
            
            return GraphQueryResponse(
                nodes=nodes,
                edges=edges,
                metadata=metadata,
                ai_response=response
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error querying Neo4j: {str(e)}")