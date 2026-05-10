from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="Fuelix AI Engine - Core Notification Ingestion")

class NotificationEvent(BaseModel):
    user_id: str
    app_source: str
    contact_id: Optional[str]
    content: str
    timestamp: float

def nlp_priority_classifier(content: str) -> float:
    # MVP mock of NLP priority scoring
    content_lower = content.lower()
    if "emergency" in content_lower or "hospital" in content_lower or "urgent" in content_lower:
        return 0.99
    if "sale" in content_lower or "discount" in content_lower or "promo" in content_lower:
        return 0.10
    return 0.50

def get_relationship_weight(user_id: str, contact_id: str) -> float:
    # MVP mock of social graph weights
    if contact_id == "high_priority_contact":
        return 0.9
    elif contact_id == "low_priority_contact":
        return 0.2
    return 0.5

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "fuelix-ai-engine"}

@app.post("/api/v1/ingest")
async def ingest_notification(event: NotificationEvent, background_tasks: BackgroundTasks):
    # 1. Immediate NLP Classification
    semantic_urgency = nlp_priority_classifier(event.content)
    
    # 2. Relationship Weight
    rel_weight = get_relationship_weight(event.user_id, event.contact_id) if event.contact_id else 0.1
    
    # 3. Compute Priority Score
    priority_score = (rel_weight * 0.4) + (semantic_urgency * 0.6)
    
    # 4. Routing Decision
    action = "DELIVER" if priority_score > 0.75 else "BATCH"
    
    return {
        "status": "processed",
        "priority_score": round(priority_score, 3),
        "action": action
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
