# create state 
from typing import TypedDict
from langchain.chat_models import init_chat_model 


class PipelineState(TypedDict) : 
    raw_input : str
    details_text : str 
    refined_text : str 
    final_text : str 
    final_doc : str 
    pydantic_text : str 

model = init_chat_model(
        "groq:openai/gpt-oss-20b" ,
        max_retries=10, 
        timeout=120,
    )



from reportlab.pdfgen import canvas


from pydantic import BaseModel, Field
from typing import List, Optional


class PatientInformation(BaseModel):
    name: Optional[str] = None
    age: Optional[str] = None
    gender: Optional[str] = None
    hospital: Optional[str] = None
    doctor: Optional[str] = None
    report_date: Optional[str] = None

    
class Finding(BaseModel):
    test_name: str
    observed_value: str
    unit: Optional[str] = None
    reference_range: Optional[str] = None
    status: str
    explanation: str
    possible_significance: Optional[str] = None


class DietaryRecommendation(BaseModel):
    food: str
    relevant_nutrient: str
    reason: str


class FinalReport(BaseModel):
    patient_information: PatientInformation

    executive_summary: str

    critical_findings: List[Finding] = Field(default_factory=list)

    abnormal_findings: List[Finding] = Field(default_factory=list)
    
    normal_findings: List[Finding] = Field(default_factory=list)

    possible_causes: List[str] = Field(default_factory=list)

    dietary_recommendations: List[DietaryRecommendation] = Field(
        default_factory=list
    )

    conclusion: str

    medical_disclaimer: str
