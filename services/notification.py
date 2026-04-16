def send_notification(account_id: str, platform: str, sender_name: str, wait_time: int):
    print(f"[ALERT] {platform} account {account_id} has an unanswered message from {sender_name} for over {wait_time} minutes!")
