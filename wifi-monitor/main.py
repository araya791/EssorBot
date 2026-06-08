import subprocess
import time
import datetime
import os

# --- 設定 ---
TARGET_IP = "100.120.187.73"          # 監視対象IPアドレス
INTERVAL_SEC = 10                     # 監視間隔（秒）

# ★コンテナ内部のパスに変更（後でラズパイの実フォルダへマウントします）
LOG_FILE = "/app/wifi-monitor/data/wifi-monitoring.log"  


class WifiMonitoring:
    def __init__(self, target_ip=TARGET_IP, interval_sec=INTERVAL_SEC, log_file=LOG_FILE):
        self.target_ip = target_ip
        self.interval_sec = interval_sec
        self.log_file = log_file
        self.previous_state = None  # True: 検出中, False: 不在, None: 初回

        os.makedirs(os.path.dirname(self.log_file), exist_ok=True)

    def check_device_presence_by_ping(self, ip_address):
        try:
            # -c 1 (1回送信), -W 1 (タイムアウト1秒)
            command = ['ping', '-c', '1', '-W', '1', ip_address]
            result = subprocess.run(command, capture_output=True, text=True, timeout=2)
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            return False
        except Exception:
            return False
        
    def log_state_change(self, current_state, message):
        current_time_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        status_icon = "接続中" if current_state else "不在"
        log_line = f"[{current_time_str}] {status_icon} - {self.target_ip} {message}\n"
        with open(self.log_file, "a") as f:
            f.write(log_line)
        # コンテナのログ(docker logs)でも進捗が見えるように標準出力にも出す
        print(log_line.strip(), flush=True)

    def run_monitoring(self):
        with open(self.log_file, "a") as f:
            f.write(f"\n[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 監視サービスを再開しました。\n")
        print("WiFi Monitoring Service Started.", flush=True)

        while True:
            is_present = self.check_device_presence_by_ping(self.target_ip)
            
            if self.previous_state is None:
                if is_present:
                    self.log_state_change(True, "(初回検出)")
                else:
                    self.log_state_change(False, "(初回不在)")
                self.previous_state = is_present

            elif is_present != self.previous_state:
                if is_present:
                    self.log_state_change(True, "(再接続)")
                else:
                    self.log_state_change(False, "(切断)")
                self.previous_state = is_present

            time.sleep(self.interval_sec)


if __name__ == "__main__":
    monitoring = WifiMonitoring()
    monitoring.run_monitoring()