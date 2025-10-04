from fastapi import FastAPI
from settings import get_settings

from langchain_neo4j import GraphCypherQAChain, Neo4jGraph
from langchain_google_genai import ChatGoogleGenerativeAI

app = FastAPI(title="Neo4j retriever", version="1.0.0")
settings = get_settings()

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