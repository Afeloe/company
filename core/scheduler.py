from apscheduler.schedulers.asyncio import AsyncIOScheduler
from services.db_client import get_supabase_client
from services.notification import send_notification
from core.config import settings
import datetime

scheduler = AsyncIOScheduler()

async def check_unanswered_messages():
    db = get_supabase_client()
    if not db:
        return
        
    threshold = settings.UNANSWERED_THRESHOLD_MINUTES
    threshold_time = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=threshold)
    
    threshold_iso = threshold_time.isoformat()
    
    try:
        result = db.table('unanswered_messages') \
            .select('*') \
            .eq('status', 'unanswered') \
            .lt('message_timestamp', threshold_iso) \
            .execute()
            
        for msg in result.data:
            sender_name = msg.get('sender_name') or msg.get('sender_id')
            wait_time = (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(msg['message_timestamp'])).total_seconds() // 60
            send_notification(msg['account_id'], msg['platform'], sender_name, wait_time)
            
    except Exception as e:
        print(f"Error checking unanswered messages: {e}")

def start_scheduler():
    scheduler.add_job(check_unanswered_messages, 'interval', minutes=1)
    scheduler.start()
