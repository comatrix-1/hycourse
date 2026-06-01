import os
from fastapi import FastAPI, HTTPException
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from shared_protocol.schemas import AgentRequest, AgentResponse

app = FastAPI(title="Judge Service")

llm = ChatOpenAI(
    model="openai/gpt-oss-20b:free",
    openai_api_key=os.getenv("OPENROUTER_API_KEY"),
    openai_api_base="https://openrouter.ai/api/v1",
    temperature=0.1 # Lower temp for critical analysis
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a strict Content Judge. Evaluate the input for accuracy, tone, and structure. Provide a score (0-10) and a list of required improvements."),
    ("human", "Content to evaluate: {task}\nContext: {context}")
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
        return AgentResponse(result=response.content, metadata={"source": "judge_agent"})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))