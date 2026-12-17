from final_structure import FinalReport 

from langchain.chat_models import init_chat_model 


model = init_chat_model(
        "groq:openai/gpt-oss-20b" ,
        max_retries=10, 
        timeout=120,
    )


from typing import TypedDict 

class StatePipeline(TypedDict) : 
    pydantic_report : FinalReport 
    


from pdf_generater import generate_pdf

def report_lab_node(state : StatePipeline) : 
    report = state["pydantic_report"].model_dump()
    print(report)
    pdf_path = generate_pdf(
        report,
        "generated_reports/blood_report.pdf"
    )
    return {
        "pdf_path": pdf_path
    }



from langgraph.graph import StateGraph , START , END 

graph = StateGraph(StatePipeline) 

graph.add_node("report" , report_lab_node) 
graph.add_edge(START , "report") 
graph.add_edge("report" , END) 


from pdf_loader_validater import pdf_loader 

app = graph.compile() 


from main import pydantic_output 

response = app.invoke( {"pydantic_report" : pydantic_output }) 

print(response)