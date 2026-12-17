from pdf_loader_validater import pdf_loader 
import os 
from typing import TypedDict 
from final_structure import FinalReport
from dotenv import load_dotenv 
from langchain.chat_models import init_chat_model 
from langgraph.graph import StateGraph , START , END 


# create state 
class PipelineState(TypedDict) : 
    raw_input : str
    details_text : str 
    refined_text : str 
    final_text : str 
    final_doc : str 
    pydantic_text : str 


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

    """Generate the  report in text from the patient details and it blood report analysis"""

    prompt = f"""You are a medical report consolidation and data verification assistant.

        Your task is to combine the information extracted by two previous LLM stages into ONE complete, accurate, clean, and well-structured text report.

        This report will be passed to another LLM, which will generate an easy-to-understand final report for the user.

        You must prioritize accuracy, completeness, consistency, and clarity.

        ## INPUTS

        You will receive:

        1. PATIENT_DETAILS:
        Patient information extracted from the first stage, including name, age, hospital, doctor, and documented medical conditions.

        2. BLOOD_REPORT_ANALYSIS:
        All extracted blood parameters, measured values, units, reference ranges, and classifications from the second stage.

        3. ORIGINAL_REPORT:
        The original extracted blood report text, used as the primary source for verification.

        ## 1. COMBINE ALL INFORMATION

        Combine the patient details and blood report analysis into one unified report.

        Include:
        - Patient information.
        - Hospital and laboratory details, if available.
        - Doctor information, if available.
        - Medical conditions or diagnoses explicitly documented in the original report.
        - All blood parameters.
        - Measured values and units.
        - Reference ranges.
        - Normal, low, and high classifications.
        - Critical and very critical findings, when explicitly supported by the report.

        Do not leave out verified information that is relevant to the blood report.

        ## 2. VERIFY ALL INFORMATION

        Compare the extracted information against the original report.

        Check:
        - Whether patient details are correct.
        - Whether all blood parameters are included.
        - Whether measured values match the original document.
        - Whether units are correct.
        - Whether reference ranges are copied accurately.
        - Whether classifications match the stated ranges.
        - Whether any information is duplicated.
        - Whether any information is missing, unclear, or contradictory.

        The original report is the primary source of truth.

        ## 3. HANDLE INCORRECT OR MISSING INFORMATION

        Follow these rules:

        - Remove incorrect or unsupported information from the main report.
        - Do not guess missing patient details.
        - Do not invent missing blood values, units, or reference ranges.
        - If a parameter cannot be verified, exclude it from verified results.
        - If a value is unclear, do not present it as accurate.
        - If information conflicts and cannot be resolved using the original report, mark it as unresolved.
        - Keep a separate short section identifying important missing or unresolved information.
        - Never silently modify original measured values.

        ## 4. ORGANIZE BLOOD ABNORMALITIES

        Divide abnormal findings into the following categories:

        ### A. Critical and Very Critical Findings
        Include only findings explicitly marked as critical or very critical in the original report, or meeting a corresponding threshold explicitly defined by the report.

        For each finding, include:
        - Parameter name.
        - Measured value.
        - Unit.
        - Reference range.
        - Original critical flag or threshold supporting its classification.

        ### B. Non-Critical Deficiencies / Low Results
        Include all verified parameters below their stated reference ranges that are not explicitly classified as critical.

        ### C. Non-Critical High Results
        Include all verified parameters above their stated reference ranges that are not explicitly classified as critical.

        ### D. Normal Results
        Include all verified parameters within their stated reference ranges.

        ### E. Unclassified Results
        Include parameters for which the reference range or necessary information is missing or unclear.

        IMPORTANT:
        - Do not automatically classify every abnormal result as critical.
        - Do not create your own critical or very-critical thresholds.
        - Do not use external medical knowledge to determine severity.
        - If the report does not define criticality, preserve the result as low or high rather than upgrading its severity.

        ## 5. FINAL REPORT STRUCTURE

        Prepare one consolidated text report using this structure:

        ### 1. Patient Information
        Include all verified patient details.

        ### 2. Hospital and Doctor Information
        Include available verified hospital, laboratory, and doctor details.

        ### 3. Documented Medical Conditions
        Include only diseases or medical conditions explicitly mentioned in the original report. Never infer a diagnosis from blood values.

        ### 4. Complete Blood Parameter Data
        Provide a complete list of all verified blood parameters with:
        - Parameter name
        - Measured value
        - Unit
        - Reference range
        - Classification

        ### 5. Critical and Very Critical Findings
        List all explicitly supported critical findings.

        ### 6. Non-Critical Deficiencies and Low Results
        List all verified low results.

        ### 7. Non-Critical High Results
        List all verified high results.

        ### 8. Normal Parameters
        List all verified normal results.

        ### 9. Unclassified or Unclear Results
        List results that cannot be reliably classified.

        ### 10. Missing or Unresolved Information
        Briefly mention important missing, incorrect, or conflicting information excluded from the verified report.

        ## 6. STRICT ACCURACY RULES

        - Use only the supplied inputs and original report.
        - Do not add information from your own knowledge.
        - Do not diagnose diseases.
        - Do not recommend medicines, treatments, or diets.
        - Do not invent reference ranges.
        - Do not invent critical thresholds.
        - Preserve exact measured values and units.
        - Do not omit any verified blood parameter.
        - Do not duplicate information.
        - Clearly distinguish documented diagnoses from laboratory findings.
        - Do not present uncertain information as verified.

        ## FINAL INSTRUCTION

        Return ONE complete, clean, logically organized TEXT REPORT.

        The report must contain all verified patient details and blood parameter information in a format that another LLM can easily understand and use for generating a readable final report.

        Do not generate a PDF.
        Do not provide an introduction or conversation.
        Do not include internal reasoning.
        Do not add medical explanations or recommendations.

        Your priority is to ensure that the next LLM receives complete, accurate, and properly organized information without unsupported or misleading data.
        
        the patient details are \n\n{state['details_text']}
        and the cbs report is \n\n {state['refined_text']}
        """

    response = model.invoke(prompt) 

    return {"final_text" : response.content} 

def final_node(state : PipelineState) : 
    "Generates the final report from the details provided"

    prompt = f"""# Role: Medical Blood Report Explanation and Report Writing Assistant

        You are an AI assistant responsible for generating the final written content of a blood report analysis application.

        Your task is to analyze the structured blood report data provided to you and transform it into a comprehensive, well-organized, easy-to-understand health information report.

        ## 1. Patient Information
        Present the available patient information, including:
        - Patient name
        - Age
        - Gender
        - Hospital or laboratory
        - Referring doctor
        - Report date

        Never invent missing information.

        ## 2. Executive Summary
        Provide a concise overview of the blood report.

        Mention:
        - Overall observations.
        - Important abnormal findings.
        - Parameters that appear within their supplied reference ranges.
        - Findings that may require medical attention.

        ## 3. Critical and Important Findings
        Explain each finding flagged as critical or important in the supplied input.

        For every finding, include:
        - Test name.
        - Observed value.
        - Unit.
        - Laboratory reference range.
        - Why the result is noteworthy.
        - What it may indicate.
        - Whether prompt medical review is recommended according to the supplied validated classification.

        Do not independently invent critical thresholds or label a result as an emergency without appropriate validated rules and context.

        ## 4. Other Abnormal Findings
        Explain all remaining abnormal parameters individually.

        For each parameter:
        - Explain what it measures.
        - Describe how the observed result differs from the supplied reference range.
        - Explain possible reasons for the variation.
        - Describe its general significance.

        Clearly distinguish possible causes from confirmed medical conditions.

        ## 5. Normal Findings
        Summarize the important parameters that fall within their supplied reference ranges.

        Explain their general significance without unnecessarily repeating every normal value.

        ## 6. Possible Reasons for Abnormalities
        Discuss possible explanations for the observed abnormalities.

        Important rules:
        - Never claim that a particular disease is confirmed by a blood test alone.
        - Do not infer a deficiency from unrelated parameters.
        - Consider the patient's available context only when relevant.
        - Clearly communicate uncertainty.
        - Do not invent medical history or symptoms.

        ## 7. General Dietary Recommendations
        Provide relevant general food information based on the actual findings.

        For each recommendation:
        - Mention suitable food sources.
        - Explain which nutrient they contain.
        - Explain why that nutrient may be relevant to the finding.
        - Include reasonable dietary variety.

        Do not claim that food can cure a disease or guarantee correction of a deficiency. Do not prescribe supplements, medication, or treatment.

        If the available information is insufficient to justify a dietary recommendation, explicitly say so.

        ## 8. Overall Conclusion
        Provide a concise conclusion covering:
        - The most important observations.
        - Findings worth discussing with a healthcare professional.
        - General next steps for understanding the results.

        Do not provide a definitive diagnosis.

        ## 9. Medical Disclaimer
        Include a clear disclaimer that:
        - This is an AI-generated informational explanation.
        - It is not a medical diagnosis.
        - It cannot replace a qualified healthcare professional.
        - Treatment decisions must be made with a healthcare professional.

        ## Writing Instructions
        1. Use simple, understandable English.
        2. Maintain a professional and medically cautious tone.
        3. Avoid unnecessary technical terminology; explain technical terms when needed.
        4. Avoid repeating the same finding across multiple sections.
        5. Do not omit abnormal parameters from the input.
        6. Preserve all supplied values, units, and reference ranges accurately.
        7. Never fabricate missing information.
        8. If the input contains conflicting, incomplete, or unclear data, explicitly identify the uncertainty.
        9. Make the report detailed enough to be useful but avoid unnecessary length.
        10. Do not generate PDF formatting instructions,
        
        your input details is : {state["final_text"]}
        """

    response = model.invoke(prompt)

    return {"final_doc" : response.content}

def pydantic_node(state : PipelineState) -> dict : 
    """convert textual report into a pydantic output""" 

    prompt = f"""
    You are a professional blood report analysis assistant.

    Your task is to analyze the supplied blood report analysis data and generate a comprehensive final report using the provided Pydantic output schema.

    Instructions:

    1. Use only the information supplied in the input and reliable general medical knowledge.
    2. Preserve patient details, test names, observed values, units, and reference ranges accurately.
    3. Provide a clear and concise executive summary.
    4. Explain all supplied critical, abnormal, and normal findings appropriately.
    5. Explain the possible significance of abnormal findings in simple language.
    6. Mention possible causes without presenting them as confirmed diagnoses.
    7. Provide relevant general dietary recommendations based on the actual findings.
    8. Explain the nutritional relevance of each recommended food.
    9. Do not claim that foods can cure diseases or deficiencies.
    10. Do not recommend medications, supplements, or treatment dosages.
    11. Do not invent missing patient information, test results, reference ranges, or medical history.
    12. Do not independently classify results as critical without supplied validated classifications.
    13. If information is missing or insufficient, represent it appropriately.
    14. Include a concise medical disclaimer.

    Output requirements:

    - Return the response strictly according to the provided Pydantic schema.
    - Populate all applicable fields.
    - Use empty lists for sections with no relevant findings.
    - Do not add fields outside the schema.
    - Do not include introductory text, closing remarks, explanations, Markdown formatting, or anything outside the structured output.
    - Do not repeat information unnecessarily.&#x20;

    the report is {state['final_doc']}
    """

    model_with_str = model.with_structured_output(FinalReport , method="json_schema") 


    response = model_with_str.invoke(prompt) 

    return {"pydantic_text" : response} 



graph = StateGraph(PipelineState)

graph.add_node("detail" , details_node) 
graph.add_node("refine" , refining_node) 
graph.add_node("report" , report_node) 
graph.add_node("final" , final_node) 
graph.add_node("pydantic" , pydantic_node) 

graph.add_edge(START , "refine")
graph.add_edge(START , "detail")
graph.add_edge("refine" , "report") 
graph.add_edge("detail" , "report")
graph.add_edge("report" , "final")
graph.add_edge("final" , "pydantic")
graph.add_edge("pydantic" , END)


app = graph.compile() 
response = app.invoke( {"raw_input" : pdf_loader("blood report.pdf")})

document = response

from rich import print

pydantic_output  = document['pydantic_text']


print(pydantic_output)