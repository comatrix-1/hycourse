import os
from fastapi import FastAPI, HTTPException
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from shared_protocol.schemas import AgentRequest, AgentResponse

app = FastAPI(title="Creator Service")

llm = ChatOpenAI(
    model="openai/gpt-oss-20b:free",
    openai_api_key=os.getenv("OPENROUTER_API_KEY"),
    openai_api_base="https://openrouter.ai/api/v1",
    temperature=0.7
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a Course Creator. Take research notes and critiques to synthesize a professional Markdown course module."),
    ("human", "Instructions: {task}\nResearch/Context: {context}")
])

chain = prompt | llm

@app.get("/health")
async def health_check():
    """Health check endpoint for Docker Compose healthcheck"""
    return {"status": "healthy"}

@app.post("/process", response_model=AgentResponse)
async def process(request: AgentRequest):
    try:
        response = await chain.ainvoke({"task": request.task, "context": request.context})
        return AgentResponse(result=response.content, metadata={"source": "creator_agent"})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))