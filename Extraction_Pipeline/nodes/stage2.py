from ..pipeline_state import PipelineState , model 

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