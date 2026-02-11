# Python 3.11をベースイメージとして使用
FROM python:3.11-slim

# 作業ディレクトリを設定
WORKDIR /app

# システムパッケージの更新と必要なツールのインストール
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# requirements.txtをコピーして依存関係をインストール
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# アプリケーションファイルをコピー
COPY youtube_auto_uploader.py .
COPY config.json.sample .

# 認証情報ファイル用のディレクトリを作成
# 実行時にマウントまたはシークレットとして提供される
RUN mkdir -p /app/temp_downloads

# 非rootユーザーを作成
RUN useradd -m -u 1000 uploader && \
    chown -R uploader:uploader /app

USER uploader

# デフォルトコマンド
CMD ["python", "youtube_auto_uploader.py"]
