import os 
from typing import TypedDict 


# create state 
class PipelineState(TypedDict) : 
    raw_input : str
    edited_text : str 



from dotenv import load_dotenv 
from langchain.chat_models import init_chat_model 

load_dotenv() 

model = init_chat_model(
        "groq:openai/gpt-oss-20b" ,
        max_retries=10, 
        timeout=120,
    )



def stage1_node(state : PipelineState) -> dict : 
    "extracts usefull information from the blood report" 


    prompt = f"""
                You are a medical document information extraction assistant.

    Analyze the provided blood report and extract ONLY the following information:

    Patient Name: Full name of the patient.

    Age: Patient's age, if mentioned.

    Hospital/Laboratory: Name of the hospital, diagnostic centre, or laboratory that issued the report.

    Doctor Name: Name of the doctor, referring physician, or reporting doctor, if mentioned.

    Disease/Medical Condition: Any disease, medical condition, or clinical diagnosis explicitly mentioned in the report.

    Strict Instructions

    Extract information only from the provided document.

    Do not assume, predict, or identify a disease using blood test values.

    Include a disease only if it is explicitly documented.

    Do not confuse the patient's name with the doctor's name.

    If multiple doctors or hospitals are mentioned, include their names with their respective roles.

    If information is unavailable, return null for that field.

    If information is unclear, mark it as unclear instead of guessing.

    Information You MUST NOT Extract

    Completely ignore all blood test parameters and their results, including but not limited to:

    RBC (Red Blood Cells)

    WBC (White Blood Cells)

    Hemoglobin (Hb)

    Platelet count

    MCV, MCH, MCHC

    Neutrophils, Lymphocytes, Eosinophils

    ESR, CRP

    Any other blood component, test value, measurement, unit, or reference range.

    Do not summarize, interpret, classify, or discuss these parameters in any way.

    Additional Restrictions

    Do not provide medical analysis.

    Do not provide treatment or dietary recommendations.

    Do not add explanations or information that was not requested.

    Your task is strictly limited to extracting the five requested fields.

    Input

    Blood report text:

    {state : "raw_input" }
    """

    response = model.invoke(prompt) 

    return {"stage2_text" : response.content} 


from langgraph.graph import StateGraph , START , END 


graph = StateGraph(PipelineState) 

graph.add("stage1" , stage1_node) 


graph.add_edge(START , "stage1")
graph.add_edge("stage1" , END) 


from pdf_loader_validater import pdf_loader 

app = graph.compile() 
response = app.invoke( {"raw_input" : pdf_loader("blood report.pdf")})

print(response)
