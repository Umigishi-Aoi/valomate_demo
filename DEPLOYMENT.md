# 常時稼働のためのデプロイメント方法

このドキュメントでは、PCを閉じてもスクリプトが動き続けるようにする方法を説明します。

---

## 稼働方法の選択肢

### 選択肢1: Google Cloud Run（推奨）
**メリット:**
- サーバーレスで管理不要
- 自動スケーリング
- 無料枠あり（月200万リクエスト）
- PCを閉じても動作し続ける

**デメリット:**
- 初期設定がやや複雑
- 長時間実行する場合、わずかにコストがかかる可能性

**月額コスト試算:**
- CPU: $0.00002400/vCPU秒
- メモリ: $0.00000250/GiB秒
- 1日24時間稼働: 約$2-3/月（無料枠利用後）

**セットアップ手順は後述**

---

### 選択肢2: Google Compute Engine（仮想マシン）
**メリット:**
- 完全な制御が可能
- 標準的なLinux環境

**デメリット:**
- 月額コストが高い（最小インスタンスでも$5-10/月）
- サーバー管理が必要

**手順:**
```bash
# 1. GCEインスタンスを作成（f1-micro または e2-micro）
# 2. SSHで接続
gcloud compute ssh your-instance-name

# 3. Pythonと依存関係をインストール
sudo apt update
sudo apt install python3-pip
pip3 install -r requirements.txt

# 4. 認証情報をアップロード
# credentials.json と config.json をインスタンスにコピー

# 5. Systemdサービスとして登録（後述）
```

---

### 選択肢3: 自宅サーバー / Raspberry Pi
**メリット:**
- ランニングコストが最小
- 完全な制御

**デメリット:**
- 電気代が発生
- ネットワーク障害に脆弱
- ハードウェア管理が必要

**手順:**
```bash
# 1. スクリプトを配置
cd /home/user/youtube-uploader

# 2. Systemdサービスとして登録（後述）
```

---

### 選択肢4: クラウドVPS（Lightsail, DigitalOcean等）
**メリット:**
- シンプルな料金体系
- 管理しやすい

**デメリット:**
- 月額$5程度のコスト

**対応VPS:**
- AWS Lightsail: $3.50/月〜
- DigitalOcean Droplet: $6/月〜
- Linode: $5/月〜

---

## 推奨: Google Cloud Run へのデプロイ

### 前提条件
- Google Cloud Platformアカウント
- gcloud CLIがインストールされていること
- Dockerがインストールされていること（ローカルでビルドする場合）

### 手順1: プロジェクトの準備

```bash
# Google Cloudプロジェクトを設定
gcloud config set project YOUR_PROJECT_ID

# 必要なAPIを有効化
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com
```

### 手順2: 認証情報の準備

認証情報をシークレットとして登録します。

```bash
# credentials.jsonをシークレットとして登録
gcloud secrets create youtube-uploader-credentials \
    --data-file=credentials.json

# config.jsonをシークレットとして登録
gcloud secrets create youtube-uploader-config \
    --data-file=config.json
```

### 手順3: Dockerイメージのビルドとプッシュ

```bash
# プロジェクトディレクトリで実行
PROJECT_ID=$(gcloud config get-value project)

# Dockerイメージをビルド
docker build -t gcr.io/${PROJECT_ID}/youtube-uploader:latest .

# Google Container Registryにプッシュ
docker push gcr.io/${PROJECT_ID}/youtube-uploader:latest
```

または、Cloud Buildを使用（推奨）:

```bash
gcloud builds submit --tag gcr.io/${PROJECT_ID}/youtube-uploader:latest
```

### 手順4: Cloud Runにデプロイ

```bash
gcloud run deploy youtube-uploader \
    --image gcr.io/${PROJECT_ID}/youtube-uploader:latest \
    --platform managed \
    --region us-central1 \
    --no-allow-unauthenticated \
    --memory 512Mi \
    --cpu 1 \
    --timeout 3600 \
    --set-secrets /app/credentials.json=youtube-uploader-credentials:latest,/app/config.json=youtube-uploader-config:latest
```

### 手順5: Cloud Schedulerで定期実行

```bash
# Cloud Schedulerを有効化
gcloud services enable cloudscheduler.googleapis.com

# 10分ごとに実行するジョブを作成
gcloud scheduler jobs create http youtube-uploader-trigger \
    --schedule="*/10 * * * *" \
    --uri="https://youtube-uploader-XXXXX-uc.a.run.app" \
    --http-method=POST \
    --oidc-service-account-email=YOUR_SERVICE_ACCOUNT@YOUR_PROJECT.iam.gserviceaccount.com \
    --location=us-central1
```

---

## 代替案: Systemdサービスとして登録（Linux）

Compute EngineやVPS、自宅サーバーで使用する場合

### 1. サービスファイルの作成

`/etc/systemd/system/youtube-uploader.service` を作成:

```ini
[Unit]
Description=YouTube Auto Uploader
After=network.target

[Service]
Type=simple
User=your-username
WorkingDirectory=/path/to/valomate_demo
ExecStart=/usr/bin/python3 /path/to/valomate_demo/youtube_auto_uploader.py
Restart=always
RestartSec=10

# 環境変数（必要に応じて）
Environment="PATH=/usr/bin:/usr/local/bin"

[Install]
WantedBy=multi-user.target
```

### 2. サービスの有効化と起動

```bash
# サービスをリロード
sudo systemctl daemon-reload

# サービスを有効化（起動時に自動起動）
sudo systemctl enable youtube-uploader

# サービスを起動
sudo systemctl start youtube-uploader

# ステータス確認
sudo systemctl status youtube-uploader

# ログ確認
sudo journalctl -u youtube-uploader -f
```

### 3. サービスの管理

```bash
# 停止
sudo systemctl stop youtube-uploader

# 再起動
sudo systemctl restart youtube-uploader

# 無効化
sudo systemctl disable youtube-uploader
```

---

## 代替案: tmux / screen を使用（簡易的）

一時的な解決策として、tmux や screen を使用してバックグラウンドで実行

```bash
# tmuxセッションを開始
tmux new -s youtube-uploader

# スクリプトを実行
python3 youtube_auto_uploader.py

# デタッチ（Ctrl+B, D）

# 後で再接続
tmux attach -t youtube-uploader
```

**注意:** サーバーが再起動すると停止します。

---

## 代替案: Docker Compose（ローカル実行）

### docker-compose.yml

```yaml
version: '3.8'

services:
  youtube-uploader:
    build: .
    container_name: youtube-uploader
    volumes:
      - ./credentials.json:/app/credentials.json:ro
      - ./config.json:/app/config.json:ro
      - ./uploaded_files.json:/app/uploaded_files.json
      - ./token.json:/app/token.json
    restart: unless-stopped
```

### 実行

```bash
# バックグラウンドで起動
docker-compose up -d

# ログ確認
docker-compose logs -f

# 停止
docker-compose down
```

---

## 監視とログ管理

### Cloud Run の場合

```bash
# ログを確認
gcloud run logs read youtube-uploader --limit 50

# リアルタイムでログを確認
gcloud run logs tail youtube-uploader
```

### Systemd の場合

```bash
# リアルタイムでログを確認
sudo journalctl -u youtube-uploader -f

# 最新100行を確認
sudo journalctl -u youtube-uploader -n 100
```

---

## トラブルシューティング

### 認証エラーが発生する場合

Cloud Runの場合、初回認証が難しいため、以下の方法を使用:

1. ローカルで一度実行して `token.json` を生成
2. `token.json` もシークレットとして登録
3. Cloud Runで使用

```bash
gcloud secrets create youtube-uploader-token \
    --data-file=token.json
```

### メモリ不足エラー

Cloud Runのメモリを増やす:

```bash
gcloud run services update youtube-uploader \
    --memory 1Gi
```

---

## コスト比較表

| 方法 | 月額コスト | 管理の手間 | 安定性 | 推奨度 |
|------|------------|------------|--------|--------|
| Google Cloud Run | $2-3 | 低 | 高 | ★★★★★ |
| GCE (f1-micro) | $5-10 | 中 | 高 | ★★★☆☆ |
| AWS Lightsail | $3.50 | 中 | 高 | ★★★★☆ |
| Raspberry Pi | ~$5（電気代） | 高 | 中 | ★★☆☆☆ |
| VPS (DigitalOcean) | $6 | 中 | 高 | ★★★☆☆ |

---

## 推奨構成

**最もシンプル かつ 低コストな方法:**

1. **Google Cloud Run** でデプロイ（Dockerfileを使用）
2. **Cloud Scheduler** で10分ごとに起動
3. 認証情報は **Secret Manager** で管理

この構成なら:
- PCを閉じても動作し続ける
- 月額 $2-3 程度
- 管理の手間が最小
- 高い可用性

次のセクションで、この構成のための設定ファイルを提供します。
