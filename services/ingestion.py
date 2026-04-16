from models.schema import MessageWebhook
from services.db_client import get_supabase_client
from services.ai_service import analyze_message
import datetime

async def process_incoming_webhook(webhook_data: MessageWebhook):
    db = get_supabase_client()
    if not db:
        print("Database not available. Skipping ingestion.")
        return

    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    msg_time = webhook_data.timestamp.isoformat() if webhook_data.timestamp else now_iso

    if webhook_data.is_from_customer:
        ai_analysis = analyze_message(webhook_data.message_text)
        
        result = db.table('unanswered_messages') \
            .select('*') \
            .eq('platform', webhook_data.platform) \
            .eq('account_id', webhook_data.account_id) \
            .eq('sender_id', webhook_data.sender_id) \
            .execute()
            
        record = {
            "platform": webhook_data.platform,
            "account_id": webhook_data.account_id,
            "sender_id": webhook_data.sender_id,
            "sender_name": webhook_data.sender_name,
            "last_message": webhook_data.message_text,
            "message_timestamp": msg_time,
            "status": "unanswered",
            "priority_level": ai_analysis["priority"],
            "intent": ai_analysis["intent"],
            "suggested_reply": ai_analysis["suggested_reply"]
        }
            
        if len(result.data) > 0:
            db.table('unanswered_messages').update(record).eq('id', result.data[0]['id']).execute()
        else:
            db.table('unanswered_messages').insert(record).execute()
        
    else:
        db.table('unanswered_messages') \
            .update({"status": "responded"}) \
            .eq('platform', webhook_data.platform) \
            .eq('account_id', webhook_data.account_id) \
            .eq('sender_id', webhook_data.sender_id) \
            .execute()
