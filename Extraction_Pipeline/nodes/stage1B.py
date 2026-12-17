from ..pipeline_state import PipelineState , model 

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