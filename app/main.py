from fastapi import FastAPI
from settings import get_settings

from langchain_neo4j import GraphCypherQAChain, Neo4jGraph
from langchain_google_genai import ChatGoogleGenerativeAI

app = FastAPI(title="Neo4j retriever", version="1.0.0")
settings = get_settings()

@app.get("/retrieve")
async def retrieve():

    graph = Neo4jGraph(url="neo4j://172.18.167.216:7687", username="recommendations", password="recommendations")
    llm = ChatGoogleGenerativeAI(model=settings.GEMINI_MODEL, api_key=settings.GEMINI_API_KEY, max_retries=7)

    print(f"GRAPH SCHEMA:\n{graph.schema}")

    return {"message": "Data retrieved from Neo4j"}