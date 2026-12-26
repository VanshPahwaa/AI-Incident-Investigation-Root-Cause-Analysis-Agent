
from pathlib import Path

def load_documents(file_path: str | Path) -> str:
    with open(file_path,"r",encoding="utf-8") as file:
        return file.read()
    
def chunk_text(text:str,chunksize:int=40,overlap:int=10):
    if(chunksize<=0 or overlap<0 or overlap>chunksize):
        raise ValueError("Invalid value for chunk or overlap")
    chunks=[]
    words=text.split()
    start=0

    while(start<len(words)):
        end=start+chunksize
        chunk=" ".join(words[start:end])
        chunks.append(chunk)
        if( end > len(words)):
            break
        start = end - overlap
    
    return chunks

# BASE_DIR = Path(__file__).resolve().parent.parent
# text = load_documents(BASE_DIR / "data" / "company_policy.txt")

# chunks = chunk_text(
#     text,
#     chunksize=40,
#     overlap=10
# )

# for index, chunk in enumerate(chunks):
#     print(f"Chunk {index + 1}: {chunk}\n")

