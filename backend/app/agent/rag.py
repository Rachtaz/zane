from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
import jieba
from app.errors import BusinessError

from langchain_core.documents import Document

MAX_BYTES = 256 * 1024

splitter=RecursiveCharacterTextSplitter(
    chunk_size=400,
    chunk_overlap=60,
    separators=[
    "\n\n",      # 段落
    "\n",        # 换行
    "。", "！", "？", "；",
    ". ", "! ", "? ", "; ",
    "，", "、",
    ", ",
    " ",
    ""
    ],
    keep_separator="end"
)
# 读文档之后分割
def read_chunks(path:Path,filename:str):
    if path.suffix.lower() not in {".txt",".md"}:
        raise BusinessError("文件不对只能是txt和md",400)
    try:
        with path.open("rb") as file:
            raw=file.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES:
            raise BusinessError("文件太大",400)
        text=raw.decode("utf-8-sig").strip()

    except UnicodeDecodeError as e:
        raise BusinessError("编码错误",400)
    except OSError  as e:
            raise BusinessError("io问题",400)

    if not text:
         raise BusinessError("没内容",400)
    return [Document(page_content=part, metadata={"filename": filename, "part": i}) for i, part in enumerate(splitter.split_text(text), start=1)]

def terms(text: str) -> set[str]:
    return  {w for w in jieba.cut(text.lower()) if w.strip()}

def search(question:str,chunks:list[Document]):
    keywords=terms(question)
    matchs=[]
    for c in chunks:
          score=len(keywords&terms(c.page_content))
          if score>0:
               matchs.append((score,c))
    matchs.sort(key=lambda x:x[0],reverse=True)
    return [j for i,j in matchs[:3]]

def retrieve(question: str, files: list[tuple[Path, str]]):
    chunks=[]
    for i,j in files:
        chunks.extend(read_chunks(i,j))
    return search(question,chunks)