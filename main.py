from fastapi import FastAPI,Query
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_groq import ChatGroq
from tavily import TavilyClient
import requests
import os
from dotenv import load_dotenv

load_dotenv()
app=FastAPI()

llm=ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("Groq_api_key")
)
client=TavilyClient(api_key=os.getenv("Tavily_api_key"))
@tool
def symptom_tool(query:str):
    """
    Search possible causes of symptoms.
    """
    result=client.search(query=query,max_result=5)
    return result
@tool
def medicine_tool(problem:str):
    """
    Search medicine information for a health problem.
    """
    result = client.search(
    query=f"Common medicines for {problem}",
    max_results=5,
    search_depth="advanced"
    )
    
    return result 

@tool
def hospital_tool(query:str):
    """
    Search hospitals information.
    """

    result = client.search(
        query=query,
        max_results=5,
        search_depth="advanced"
    )

    return result

    return response.json()

agent=create_agent(
    model=llm,
    tools=[
        symptom_tool,medicine_tool,hospital_tool
    ]
)

@app.post("/symptom_tool_calling")
def symptom_api(symptom:str=Query(...),question:str=Query(...)):
    result=agent.invoke({
        "messages":[
            {
                "role":"user",
                "content":f"""
                 Symptom:{symptom}
                 Question:{question}
                 Use symptom_tool.
                 Explain possible causes.
                 Do not provide diagnosis.
                """
            }
        ]
    })
    return result 
@app.post("/medicine_tool_calling")
def medicine_api(
    problem:str=Query(...),
    question:str=Query(...)
):

    result = agent.invoke({
        "messages":[
            {
                "role":"user",
                "content":f"""
                Problem: {problem}

                Question: {question}

                Use medicine_tool with the problem.

                Search common medicines for the problem.

                Summarize:
                - Common medicines
                - Precautions
                - Doctor consultation advice
                """
            }
        ]
    })
    return result

@app.post("/hospital_tool_calling")
def hospital_api(
    problem:str=Query(...),
    city:str=Query(...),
    question:str=Query(...)
):

    result = agent.invoke({
        "messages":[
            {
                "role":"user",
                "content":f"""
                Problem: {problem}

                City: {city}

                Question: {question}

                Use hospital_tool.

                Search for:
                Best hospitals in {city} for treating {problem}.

                Provide:
                1. Hospital names
                2. Short description
                3. Why they may be suitable

                Keep the response concise.
                """
            }
        ]
    })

    return result