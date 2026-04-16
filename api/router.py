from fastapi import APIRouter, Request, HTTPException
from models.schema import MessageWebhook, UnansweredMessageResponse
from services.ingestion import process_incoming_webhook
from services.db_client import get_supabase_client
import datetime
import os

router = APIRouter()

@router.get("/messages")
async def get_messages(platform: str = None, status: str = None, priority: str = None):
    db = get_supabase_client()
    if not db:
        raise HTTPException(status_code=503, detail="Database unavailable")
        
    query = db.table('unanswered_messages').select('*')
    if platform:
        query = query.eq('platform', platform)
    if status:
        query = query.eq('status', status)
    if priority:
        query = query.eq('priority_level', priority)
        
    query = query.order('message_timestamp', desc=True)
    
    result = query.execute()
    return {"data": result.data}

@router.post("/webhook/{platform}")
async def receive_webhook(platform: str, request: Request):
    try:
        try:
            data = await request.json()
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid JSON payload")

        sender_id = data.get("sender_id", "unknown_sender")
        account_id = data.get("account_id", "unknown_account")
        message_text = data.get("message_text", "")
        is_from_customer = data.get("is_from_customer", True)
        sender_name = data.get("sender_name", "Unknown")

        webhook_data = MessageWebhook(
            platform=platform,
            account_id=str(account_id),
            sender_id=str(sender_id),
            sender_name=sender_name,
            message_text=message_text,
            is_from_customer=is_from_customer,
            timestamp=datetime.datetime.now(datetime.timezone.utc)
        )

        await process_incoming_webhook(webhook_data)
        
        return {"status": "received"}
    except Exception as e:
        import traceback
        trace = traceback.format_exc()
        from fastapi.responses import JSONResponse
        return JSONResponse(status_code=500, content={"error": str(e), "trace": trace})

@router.get("/webhook/{platform}")
async def verify_webhook(platform: str, request: Request):
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")
    
    valid_token = os.getenv(f"{platform.upper()}_VERIFY_TOKEN", ("default"))
    
    if mode == "subscribe" and token == valid_token:
        from fastapi.responses import PlainTextResponse
        return PlainTextResponse(challenge)
    
    raise HTTPException(status_code=403, detail="Verification failed")
