from offer_map.config import settings


def send_notification(recipient: str, message: str) -> None:
    if settings.notification_backend == "log":
        with open("notifications.log", "a", encoding="utf-8") as fh:
            fh.write(f"[{recipient}] {message}\n")
        return

    print(f"\n--- NOTIFICATION to {recipient} ---\n{message}\n---\n")
