from pydantic_settings import BaseSettings,SettingsConfigDict
class Settings(BaseSettings):
    app_name:str="LitScope"; host:str="127.0.0.1"; port:int=8000
    database_path:str="data/litscope.db"; tavily_api_key:str=""
    llm_api_key:str=""; llm_base_url:str="https://api.openai.com/v1"
    llm_model:str=""; contact_email:str=""
    model_config=SettingsConfigDict(env_file=".env",extra="ignore")
settings=Settings()
