import os
from fastapi import FastAPI, HTTPException
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from shared_protocol.schemas import AgentRequest, AgentResponse

app = FastAPI(title="Researcher Service")

# Initialize OpenRouter LLM
llm = ChatOpenAI(
    model="openai/gpt-oss-20b:free",
    openai_api_key=os.getenv("OPENROUTER_API_KEY"),
    openai_api_base="https://openrouter.ai/api/v1",
    temperature=0.7
)

# Define the Agent Logic
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert Web Researcher. Your job is to gather detailed facts, statistics, and sources based on a query. If you cannot search the web real-time, simulate a high-quality search result structure."),
    ("human", "{task}")
])

chain = prompt | llm

@app.get("/health")
async def health_check():
    """Health check endpoint for Docker Compose healthcheck"""
    return {"status": "healthy"}

@app.post("/process", response_model=AgentResponse)
async def process(request: AgentRequest):
    try:
        # In a real scenario, we would bind a Serper/Tavily tool here.
        # For this architecture demo, the LLM simulates the research tool execution.
        response = await chain.ainvoke({"task": request.task})
        return AgentResponse(result=response.content, metadata={"source": "researcher_agent"})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))