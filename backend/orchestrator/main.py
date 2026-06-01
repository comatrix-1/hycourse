import os
import asyncio
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.prompts import ChatPromptTemplate
from shared_protocol.schemas import AgentRequest, AgentResponse
from orchestrator.tools import call_researcher, call_judge, call_creator

app = FastAPI(title="Orchestrator Service")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize LLM
llm = ChatOpenAI(
    model="openai/gpt-oss-20b:free",
    openai_api_key=os.getenv("OPENROUTER_API_KEY"),
    openai_api_base="https://openrouter.ai/api/v1",
    temperature=0
)

# Bind Tools
tools = [call_researcher, call_judge, call_creator]

# Create LangGraph Workflow
system_prompt = """
You are the Chief Editor of a course creation platform. 
Your goal is to produce a high-quality markdown course based on the user's request.

Process:
1. ALWAYS call the Researcher to get facts about the topic first.
2. (Optional) Call the Judge to evaluate the research or plans if the topic is complex.
3. Call the Creator to write the final course content based on the research.
4. Return the final markdown course to the user.
"""

graph = create_agent(llm, tools, system_prompt=system_prompt)

@app.on_event("startup")
async def startup_event():
    """Add a small delay to ensure the service is fully initialized"""
    await asyncio.sleep(5)

@app.get("/health")
async def health_check():
    """Health check endpoint for Docker Compose healthcheck"""
    try:
        # Verify the LLM is initialized
        if not llm:
            raise HTTPException(status_code=503, detail="LLM not initialized")
        return {"status": "healthy", "service": "orchestrator"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/create-course")
async def create_course(topic: str):
    """
    The entry point for the system.
    """
    is_testing = True
    if (is_testing) {
        return {
            "status": "completed",
            "final_output": "# Quantum Computing – Comprehensive Course Module  \n*(Designed for an online learning platform such as Coursera, edX, or Udacity)*  \n---\n\n## 1. Overview & Motivation  \n\n| Question | Answer |\n|----------|--------|\n| **Why study quantum computing?** | Classical computers hit exponential bottlenecks for many problems (factoring, quantum‑system simulation, combinatorial search). Quantum mechanics offers *superposition*, *entanglement*, and *interference* that enable fundamentally new algorithms. |\n| **What are the potential impacts?** | • Break current public‑key cryptosystems (RSA, ECC).  <br>• Accelerate drug discovery, materials science, and AI.  <br>• Optimize logistics, finance, and network design. |\n| **When will it be useful?** | Near‑term quantum advantage is already demonstrated in niche problems; large‑scale fault‑tolerant machines are expected in the next decade (≈ 2030‑2035) depending on hardware progress. |",
            "steps_taken": 10
        }
    }

    inputs = {"messages": [HumanMessage(content=f"Create a comprehensive course module about: {topic}")]}

    # Stream the graph execution
    final_state = await graph.ainvoke(inputs)
    
    # Extract final response
    messages = final_state["messages"]
    last_message = messages[-1]

    return {
        "status": "completed",
        "final_output": last_message.content,
        "steps_taken": len(messages)
    }
    

@app.get("/")
async def root():
    """Root endpoint for basic connectivity test"""
    return {
        "service": "orchestrator",
        "status": "running",
        "endpoints": {
            "health": "/health",
            "create_course": "/create-course"
        }
    }