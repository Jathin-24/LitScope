from pydantic import BaseModel,Field
class SearchRequest(BaseModel):
    query:str=Field(min_length=2); year_from:int|None=None; year_to:int|None=None
    open_access_only:bool=False; publication_type:str|None=None; publisher:str|None=None
    min_relevance:float=0; limit:int=40; use_tavily:bool=True; expand_query:bool=False
class SaveSearch(BaseModel): query:str; filters:dict={}; result_count:int=0
class ReviewCreate(BaseModel):
    title:str; research_question:str=""; inclusion_criteria:str=""
    exclusion_criteria:str=""; protocol_notes:str=""
class Screen(BaseModel):
    paper_id:int; decision:str; reason:str=""; notes:str=""; quality_score:float|None=None
class AddPapers(BaseModel): paper_ids:list[int]
