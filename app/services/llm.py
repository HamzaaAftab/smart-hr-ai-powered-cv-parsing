import os
import json
from openai import AsyncOpenAI
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()

# Hum default 'groq' use kar rahe hain kyunke ye bohat fast hai, 
# lekin env variable se change kar sakte hain
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq").lower()

# Client setup depending on the provider
if LLM_PROVIDER == "groq":
    client = AsyncOpenAI(
        api_key=os.getenv("GROQ_API_KEY"),
        base_url="https://api.groq.com/openai/v1"
    )
    # Groq ka Llama 3 model
    MODEL_NAME = "llama3-70b-8192"
    
elif LLM_PROVIDER == "nvidia":
    client = AsyncOpenAI(
        api_key=os.getenv("NVIDIA_API_KEY"),
        base_url="https://integrate.api.nvidia.com/v1"
    )
    # NVIDIA Nim ka Llama 3 model
    MODEL_NAME = "meta/llama3-70b-instruct"
else:
    raise ValueError("Unsupported LLM Provider. Please use 'groq' or 'nvidia'.")

# Pydantic Model for Schema Definition (Ye LLM ko batayega ke output kaisa hona chahiye)
class ExtractedCVData(BaseModel):
    name: str = Field(description="Full name of the candidate")
    email: str = Field(description="Email address of the candidate")
    phone: str = Field(description="Phone number of the candidate")
    skills: list[str] = Field(description="List of technical and soft skills")
    experience_years: float = Field(description="Total years of professional experience as a number")
    summary: str = Field(description="Brief summary of the candidate's profile")

async def extract_cv_data(cv_text: str) -> dict:
    """
    Takes raw CV text and extracts structured data using LLM.
    Returns a dictionary matching the ExtractedCVData schema.
    """
    system_prompt = f"""
    You are an expert HR AI assistant. Your task is to extract structured information from the provided CV text.
    Please output the extracted data strictly in JSON format matching the following schema:
    {ExtractedCVData.model_json_schema()}
    
    If any field is not found in the CV, use null, 0, or an empty list where appropriate.
    """
    
    try:
        response = await client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Here is the CV text:\n{cv_text}"}
            ],
            response_format={"type": "json_object"},
            temperature=0.1
        )
        
        # LLM se jo JSON string return hoti hai, usko Python dictionary mein convert kar rahe hain
        extracted_data = json.loads(response.choices[0].message.content)
        return extracted_data
        
    except Exception as e:
        print(f"Error extracting data from CV: {e}")
        return {}
