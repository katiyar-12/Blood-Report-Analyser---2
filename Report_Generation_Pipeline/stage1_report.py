from .input_pipeline_state import FinalReport
from langchain.chat_models import init_chat_model 
from typing import TypedDict 
from .reportLab import generate_pdf


class StatePipeline(TypedDict) : 
    pydantic_report : FinalReport 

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

app = graph.compile()



def make_pdf(pydantic_output) :  
    response = app.invoke( {"pydantic_report" : pydantic_output }) 
    return 