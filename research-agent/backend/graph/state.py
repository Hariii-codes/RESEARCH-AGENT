from typing import TypedDict, Annotated, List, Optional
from pydantic import BaseModel
import operator

class SearchResult(BaseModel):
    url: str
    title: str
    content: str
    sub_question: str

class ExtractedFact(BaseModel):
    fact: str
    source_url: str
    confidence: float
    quote: Optional[str] = None

class Contradiction(BaseModel):
    claim_a: str
    source_a: str
    claim_b: str
    source_b: str
    confidence: float

class ReportSection(BaseModel):
    heading: str
    content: str
    confidence: float
    citations: List[str]

class AgentState(TypedDict):
    user_query: str
    sub_questions: List[str]
    search_results: Annotated[List[SearchResult], operator.add]
    extracted_facts: List[ExtractedFact]
    synthesis: str
    contradictions: List[Contradiction]
    confidence_score: float
    coverage_gaps: List[str]
    needs_replan: bool
    replan_count: int
    report: List[ReportSection]
    overall_confidence: float
    events: Annotated[List[dict], operator.add]
