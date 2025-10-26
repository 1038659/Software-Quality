import os
import datetime

class Logger:
    def __init__(self, log_file='activity.log'):
        print("Logger: Initializing...")
        self.log_file = log_file
        self.initialize_log_file()
        self.log_id = self.get_last_log_id() + 1
        print("Logger: Initialized.")

    def initialize_log_file(self):
        if not os.path.exists(self.log_file):
            with open(self.log_file, 'w') as file:
                file.write('')

    def get_last_log_id(self):
        if not os.path.exists(self.log_file):
            return 0
        with open(self.log_file, 'r') as file:
            logs = file.readlines()
        if not logs:
            return 0
        last_log = logs[-1].strip()
        if last_log:
            return int(last_log.split(' - ')[0])
        return 0

    def log_activity(self, user, activity, is_suspicious=False):
        timestamp = datetime.datetime.now().isoformat()
        log_entry = f"{self.log_id} - {timestamp} - {user} - {activity} - {'Suspicious' if is_suspicious else 'Normal'}\n"
        with open(self.log_file, 'a') as file:  # Append mode
            file.write(log_entry)
        self.log_id += 1

    def read_logs(self):
        logs = []
        with open(self.log_file, 'r') as file:
            logs = file.readlines()
        return [log.strip() for log in logs]

    def get_unread_suspicious_activities(self):
        logs = self.read_logs()
        return [log for log in logs if 'Suspicious' in log]

# Example usage
# logger = Logger()
# logger.log_activity("user1", "Logged in")
# print(logger.read_logs())
