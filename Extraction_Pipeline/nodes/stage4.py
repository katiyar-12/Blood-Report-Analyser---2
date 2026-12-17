from ..pipeline_state import PipelineState , model , FinalReport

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