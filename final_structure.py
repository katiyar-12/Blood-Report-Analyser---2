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
