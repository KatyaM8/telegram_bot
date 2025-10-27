import os
from dotenv import load_dotenv


load_dotenv()

TG_TOKEN: str = os.getenv("TG_TOKEN","")
HF_TOKEN: str = os.getenv("HF_TOKEN","")


HF_LLAMAMODEL = os.getenv("HF_LLAMAMODEL", "IlyaGusev/saiga_llama3_8b")
HF_QWENMODEL   = os.getenv("HF_GPTMODEL",   "Qwen/Qwen2-7B-Instruct")
