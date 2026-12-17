from langgraph.graph import StateGraph , START , END 

from .pipeline_state import PipelineState 
from .pdf_loader_validater import pdf_loader


from .nodes.stage1A import details_node 
from .nodes.stage1B import refining_node 
from .nodes.stage2 import report_node 
from .nodes.stage3 import final_node 
from .nodes.stage4 import pydantic_node  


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

def extract_pydantic_output(path) : 
   response = app.invoke( {"raw_input" : pdf_loader(path)})
   pydantic_output  = response['pydantic_text']
   return pydantic_output 