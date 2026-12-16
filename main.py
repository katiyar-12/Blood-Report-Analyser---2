import os 
from typing import TypedDict 

# create state 
class PipelineState(TypedDict) : 
    raw_input : str
    # details_text : str 
    refined_text : str 

from dotenv import load_dotenv 
from langchain.chat_models import init_chat_model 

load_dotenv() 

model = init_chat_model(
        "groq:openai/gpt-oss-20b" ,
        max_retries=10, 
        timeout=120,
    )
    
def details_node(state : PipelineState) -> dict : 
    """extracts patients details from the blood report"""    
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

    {state["raw_input"]}
    """

    response = model.invoke(prompt) 
    return {"details_text" : response.content} 


def refining_node(state : PipelineState) -> dict : 
    """extracts useful information from the blood report""" 

    prompt = f"""
        You are a medical blood report extraction and analysis assistant.

        Analyze the provided blood report and extract ALL blood test parameters and their results.

        Patient details have already been extracted in a previous stage. Completely ignore patient names, age, gender, hospital, laboratory, doctor details, IDs, and all other personal or administrative information.

        ### 1. Extract Blood Parameters

        Extract every blood test parameter present in the report, including parameters from tables and multiple pages.

        For each parameter, capture:
        - Test name
        - Measured value
        - Unit
        - Reference range
        - Abnormality flags explicitly printed in the report (H, L, High, Low, Critical, etc.).

        Do not skip any parameter.

        ### 2. Classify Results

        Compare each measured value ONLY against its corresponding reference range in the uploaded report.

        Classify each result as:
        - **NORMAL:** Within the stated reference range.
        - **LOW:** Below the stated reference range.
        - **HIGH:** Above the stated reference range.
        - **CRITICAL:** Explicitly marked critical in the report or meets a critical threshold explicitly provided in it.
        - **VERY CRITICAL:** Explicitly identified as very critical or meets a specifically provided very-critical threshold.
        - **UNCLASSIFIED:** Reference range or necessary information is missing or unclear.

        ### 3. Strict Rules

        - Use only information available in the report.
        - Never use external medical reference ranges.
        - Never invent values, units, ranges, or critical thresholds.
        - An abnormal result is not automatically critical.
        - Do not diagnose diseases based on blood parameters.
        - Do not provide treatment, dietary suggestions, or medical recommendations.
        - Preserve the original values, decimal places, units, and reference ranges.
        - If a value is unreadable, mark it as unclear.
        - Do not duplicate parameters.
        - Do not silently correct inconsistencies.

        ### 4. Expected Output

        Organize the results into these sections:

        1. All Extracted Parameters
        2. Low Results / Deficiencies
        3. High Results
        4. Critical Results
        5. Very Critical Results
        6. Normal Results
        7. Unclassified Results
        8. Missing or Unclear Information

        For every parameter, include its name, measured value, unit, reference range, and classification.

        If a section has no results, write "No results identified."

        Return only the extracted information in the requested structured format. Do not include introductions or unrelated explanations.

        ### Input

        Blood report text:
        {state["raw_input"]}
        """

    response = model.invoke(prompt) 

    return {"refined_text" : response.content} 


def report_node(state : PipelineState) : 
    """Generate the final report in text from the patient details and it blood report analysis"""

    # prompt  = /
    pass 
from langgraph.graph import StateGraph , START , END 

graph = StateGraph(PipelineState)

# graph.add_node("edit" , details_node) 
graph.add_node("refined" , refining_node) 

graph.add_edge(START , "refined")
graph.add_edge("refined" , END) 

from pdf_loader_validater import pdf_loader 

app = graph.compile() 
response = app.invoke( {"raw_input" : pdf_loader("blood report.pdf")})

print(response["refined_text"])