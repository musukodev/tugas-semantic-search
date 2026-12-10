import json
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, FieldCondition, Filter, MatchValue, PointStruct, VectorParams
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
COLLECTION_NAME = "kuliner_nusantara"
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data.json"
QDRANT_PATH = BASE_DIR / "qdrant_data"

state: dict[str, Any] = {}


def load_dataset() -> list[dict[str, str]]:
    with DATA_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    model = SentenceTransformer(MODEL_NAME)
    client = QdrantClient(path=str(QDRANT_PATH))
    state["model"] = model
    state["client"] = client
    state["vector_size"] = model.get_sentence_embedding_dimension()
    try:
        yield
    finally:
        client.close()
        state.clear()


app = FastAPI(
    title="Semantic Search Kuliner Nusantara",
    description=(
        "Aplikasi Semantic Search berbasis SentenceTransformers dan Qdrant "
        "untuk mencari informasi makanan, jajanan, minuman, dan sambal khas Nusantara berdasarkan makna."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, description="Kalimat pencarian dalam bahasa natural")
    top_k: int = Field(default=3, ge=1, le=50, description="Jumlah hasil teratas yang dikembalikan")
    category: str | None = Field(
        default=None,
        description="Opsional filter kategori (makanan_berat, jajanan, minuman, sambal)",
    )


class SearchResultItem(BaseModel):
    id: int
    name: str
    origin: str
    category: str
    text: str
    score: float


class SearchResponse(BaseModel):
    query: str
    top_k: int
    category_filter: str | None = None
    results: list[SearchResultItem]


@app.get("/health")
def health():
    client: QdrantClient = state["client"]
    collection_exists = client.collection_exists(COLLECTION_NAME)
    indexed_count = (
        client.count(collection_name=COLLECTION_NAME).count if collection_exists else 0
    )
    return {
        "status": "OK",
        "model": MODEL_NAME,
        "vector_size": state["vector_size"],
        "collection": COLLECTION_NAME,
        "collection_exists": collection_exists,
        "indexed_documents": indexed_count,
    }


@app.post("/index")
def index_documents():
    model: SentenceTransformer = state["model"]
    client: QdrantClient = state["client"]
    vector_size: int = state["vector_size"]

    documents = load_dataset()
    if not documents:
        raise HTTPException(status_code=400, detail="Dataset kosong.")

    if client.collection_exists(COLLECTION_NAME):
        client.delete_collection(COLLECTION_NAME)

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
    )

    texts = [doc["text"] for doc in documents]
    embeddings = model.encode(texts, convert_to_numpy=True)

    points = [
        PointStruct(
            id=idx,
            vector=embedding.tolist(),
            payload={
                "name": doc.get("name", ""),
                "origin": doc.get("origin", ""),
                "category": doc["category"],
                "text": doc["text"],
            },
        )
        for idx, (doc, embedding) in enumerate(zip(documents, embeddings), start=1)
    ]

    client.upsert(collection_name=COLLECTION_NAME, points=points)

    categories = sorted({doc["category"] for doc in documents})
    return {
        "status": "indexed",
        "collection": COLLECTION_NAME,
        "total_documents": len(points),
        "vector_size": vector_size,
        "categories": categories,
    }


@app.post("/search", response_model=SearchResponse)
def semantic_search(request: SearchRequest):
    model: SentenceTransformer = state["model"]
    client: QdrantClient = state["client"]

    if not client.collection_exists(COLLECTION_NAME):
        raise HTTPException(
            status_code=400,
            detail="Collection belum di-index. Jalankan POST /index terlebih dahulu.",
        )

    query_vector = model.encode(request.query, convert_to_numpy=True).tolist()

    query_filter = None
    if request.category:
        query_filter = Filter(
            must=[
                FieldCondition(
                    key="category",
                    match=MatchValue(value=request.category),
                )
            ]
        )

    response = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        query_filter=query_filter,
        limit=request.top_k,
        with_payload=True,
    )

    results = [
        SearchResultItem(
            id=int(point.id),
            name=str(point.payload.get("name", "")),
            origin=str(point.payload.get("origin", "")),
            category=str(point.payload.get("category", "")),
            text=str(point.payload.get("text", "")),
            score=round(float(point.score), 4),
        )
        for point in response.points
    ]

    return SearchResponse(
        query=request.query,
        top_k=request.top_k,
        category_filter=request.category,
        results=results,
    )
