FROM python:3.11-slim

# pingコマンドに必要なパッケージをインストール
RUN apt-get update && apt-get install -y \
    iputils-ping \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# ログ保存用のディレクトリをコンテナ内に作成
RUN mkdir -p /app/wifi-monitor/data

COPY main.py .

CMD ["python", "-u", "main.py"]