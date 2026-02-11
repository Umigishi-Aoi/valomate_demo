# YouTube Auto Uploader from Google Drive

Googleドライブの特定フォルダを監視し、新しい動画ファイルを自動的にYouTubeにアップロードするシステムです。

## 目次

- [機能](#機能)
- [必要な環境](#必要な環境)
- [クイックスタート（Docker Desktop）](#クイックスタートdocker-desktop)
- [セットアップ手順](#セットアップ手順)
- [使い方](#使い方)
  - [方法1: Pythonで直接実行](#方法1-pythonで直接実行)
  - [方法2: Docker Desktopで実行（推奨）](#方法2-docker-desktopで実行推奨)
- [設定ファイル](#設定ファイル-configjson)
- [対応ファイル形式](#対応ファイル形式)
- [常時稼働について](#常時稼働について)
- [トラブルシューティング](#トラブルシューティング)
- [注意事項](#注意事項)

## 関連ドキュメント

- **[DOCKER_GUIDE.md](DOCKER_GUIDE.md)** - Docker Desktop詳細ガイド（スクリーンショット付き手順、FAQ）
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - 常時稼働のためのデプロイメント方法
- **[COST_ESTIMATE.md](COST_ESTIMATE.md)** - 月額コスト試算
- **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** - トラブルシューティングガイド（エラー解決方法）

## 機能

- Googleドライブの指定フォルダを定期的に監視（デフォルト10分ごと）
- 新しい動画ファイルを検出すると自動的にYouTubeにアップロード
- アップロード完了後、共有用URLをコンソールに出力
- アップロード済みファイルの追跡（重複アップロード防止）
- デモモード搭載（10秒ごとチェック、1時間で自動終了）
- Docker対応（ローカル常時稼働可能）
- クラウドデプロイ対応（Google Cloud Run等）

## 必要な環境

### 基本環境
- Python 3.7以上 **または** Docker Desktop
- Googleアカウント
- Google Cloud Platformプロジェクト

### 推奨環境
- **Python実行**: Python 3.11以上
- **Docker実行**: Docker Desktop（macOS/Windows）または Docker Engine（Linux）

## セットアップ手順

### 1. 依存パッケージのインストール

```bash
pip install -r requirements.txt
```

### 2. Google Cloud Platformの設定

#### Google Drive API の有効化

1. [Google Cloud Console](https://console.cloud.google.com/)にアクセス
2. 新しいプロジェクトを作成（または既存のプロジェクトを選択）
3. 「APIとサービス」→「ライブラリ」を開く
4. 「Google Drive API」を検索して有効化
5. 「YouTube Data API v3」を検索して有効化

#### 認証情報の作成

1. 「APIとサービス」→「認証情報」を開く
2. 「認証情報を作成」→「OAuthクライアントID」を選択
3. アプリケーションの種類: 「デスクトップアプリ」を選択
4. 名前を入力して作成
5. JSONファイルをダウンロードし、`credentials.json`という名前でプロジェクトルートに保存

### 3. 設定ファイルの作成

`config.json.sample`をコピーして`config.json`を作成：

```bash
cp config.json.sample config.json
```

`config.json`を編集して、監視したいGoogleドライブのフォルダIDを設定します。

#### フォルダIDの取得方法

1. Googleドライブで監視したいフォルダを開く
2. URLを確認: `https://drive.google.com/drive/folders/FOLDER_ID_HERE`
3. `FOLDER_ID_HERE`の部分をコピーして`config.json`の`drive_folder_id`に設定

### 4. 初回認証（重要）

#### Googleアカウントへのアクセス許可

スクリプトを初めて実行すると、Googleアカウントへのアクセス許可が必要です。

**Python環境で実行する場合:**

```bash
python youtube_auto_uploader.py
```

実行すると以下の流れで認証が行われます：

1. **ブラウザが自動的に開きます**
   - Googleログイン画面が表示されます
   - 使用するGoogleアカウントでログイン

2. **アクセス許可の確認**

   以下の権限が求められます：
   - **Google Drive**の閲覧権限（動画ファイルの読み取り）
   - **YouTube**へのアップロード権限

   画面に表示される内容：
   ```
   このアプリは確認されていません
   ↓
   「詳細」をクリック
   ↓
   「（アプリ名）に移動」をクリック
   ↓
   「許可」をクリック
   ```

3. **認証完了**
   - `token.json`が自動生成されます
   - 次回以降は自動的に認証されます（再認証不要）
   - ターミナルに「認証情報を保存しました」と表示されます

4. **スクリプトが起動します**
   - 認証が完了すると、すぐに監視が開始されます
   - テスト目的なら`Ctrl+C`で停止してOK

#### Docker環境で実行する場合

**重要:** Dockerで実行する前に、必ずローカルで認証を完了させてください。

```bash
# 1. 依存パッケージをインストール
pip install -r requirements.txt

# 2. 認証を実行（ブラウザが開きます）
python youtube_auto_uploader.py

# 3. 認証完了後、Ctrl+Cで停止
# token.json が生成されていることを確認

# 4. これでDockerから実行可能
docker-compose run --rm youtube-uploader python youtube_auto_uploader.py --demo
```

#### token.jsonの重要性

- `token.json`は認証トークンが保存されたファイルです
- このファイルがあれば、次回以降は自動的に認証されます
- **セキュリティ上重要**: このファイルは`.gitignore`に含まれており、Gitにコミットされません
- 紛失した場合は、再度認証を行うだけで再生成できます

#### 認証のトラブルシューティング

**ブラウザが開かない場合:**

ターミナルに以下のようなURLが表示されます：
```
Please visit this URL to authorize this application: https://accounts.google.com/o/oauth2/...
```

このURLを手動でコピーして、ブラウザで開いてください。

**「このアプリは確認されていません」と表示される場合:**

これは正常です。自分で作成したアプリケーションの場合、Googleの審査を受けていないためこの警告が表示されます。

1. 「詳細」をクリック
2. 「（アプリ名）に移動」をクリック
3. 権限を確認して「許可」をクリック

**認証に失敗する場合:**

```bash
# token.jsonを削除して再認証
rm token.json

# 再度実行
python youtube_auto_uploader.py
```

## 使い方

### 方法1: Pythonで直接実行

#### 通常モード

スクリプトを起動すると、10分ごとに指定されたGoogleドライブフォルダをチェックします：

```bash
python youtube_auto_uploader.py
```

#### デモモード

動作確認用のデモモードで起動できます。デモモードでは：
- 10秒ごとにチェック（通常の60倍の頻度）
- 1時間後に自動終了

```bash
python youtube_auto_uploader.py --demo
```

### 方法2: Docker Desktopで実行（推奨）

Docker Desktopを使用すると、Pythonのインストール不要で実行できます。

#### 前提条件
- [Docker Desktop](https://www.docker.com/products/docker-desktop) がインストール済みであること
- Docker Desktopが起動していること

#### 初回ビルド

```bash
# Dockerイメージをビルド（新しい形式・推奨）
docker compose build

# または（古い形式）
docker-compose build
```

> **注意:** `docker-compose`コマンドで`permission denied`エラーが出る場合は、`docker compose`（スペース）を使用してください。詳細は[TROUBLESHOOTING.md](TROUBLESHOOTING.md)を参照。

#### 通常モードで起動

```bash
# バックグラウンドで起動
docker compose up -d

# ログをリアルタイム表示
docker compose logs -f

# 停止
docker compose down
```

#### デモモードで起動

```bash
# デモモードで起動（フォアグラウンド、1時間で自動終了）
docker compose run --rm youtube-uploader python youtube_auto_uploader.py --demo
```

> **詳細な手順とスクリーンショットは [DOCKER_GUIDE.md](DOCKER_GUIDE.md) を参照してください**

デモモード実行時の出力例：
```
============================================================
YouTube Auto Uploader 起動 [デモモード]
============================================================
監視フォルダID: your-folder-id
チェック間隔: 10秒
開始時刻: 2025-02-11 10:00:00
終了予定時刻: 2025-02-11 11:00:00
実行時間: 1時間
============================================================

手動で終了するには Ctrl+C を押してください

============================================================
チェック回数: 1 | 残り時間: 59分
============================================================
[2025-02-11 10:00:00] Googleドライブをチェック中...
  新しい動画ファイルはありません

次回チェック: 10秒後
```

#### Dockerコマンド一覧

**新しい形式（推奨 - Docker Desktop使用時）:**

```bash
# ビルド
docker compose build

# 通常モードで起動（バックグラウンド）
docker compose up -d

# デモモードで起動（フォアグラウンド）
docker compose run --rm youtube-uploader python youtube_auto_uploader.py --demo

# ログ確認（リアルタイム）
docker compose logs -f

# ログ確認（最新100行）
docker compose logs --tail=100

# 実行中のコンテナ確認
docker compose ps

# 停止
docker compose down

# 停止してボリュームも削除
docker compose down -v
```

**古い形式（docker-composeインストール済みの場合）:**

```bash
# 上記コマンドの docker compose を docker-compose に置き換え
docker-compose build
docker-compose up -d
# など
```

> **トラブルシューティング:** `permission denied`エラーが出る場合は、[TROUBLESHOOTING.md](TROUBLESHOOTING.md#zsh-permission-denied-docker-compose)を参照してください。

### デモモードの用途

デモモードは以下の場合に便利です：
- 初回セットアップの動作確認
- 新しい設定のテスト
- クライアントへの動作デモ
- 短時間での動作検証

### 処理の流れ

新しい動画ファイルが検出されると：
1. ファイルをダウンロード（Googleドライブから）
2. YouTubeにアップロード（進捗表示あり）
3. 共有URLをコンソールに出力
4. ローカルの一時ファイルを削除（クリーンアップ）

## 設定ファイル (config.json)

```json
{
  "drive_folder_id": "your-google-drive-folder-id",
  "check_interval_minutes": 10,
  "youtube_defaults": {
    "description": "This video was automatically uploaded from Google Drive",
    "category": "22",
    "privacy": "unlisted"
  }
}
```

### 設定項目

- `drive_folder_id`: 監視するGoogleドライブフォルダのID（必須）
- `check_interval_minutes`: チェック間隔（分）デフォルト: 10
- `youtube_defaults`: YouTubeアップロード時のデフォルト設定
  - `description`: 動画の説明
  - `category`: カテゴリID（22 = People & Blogs）
  - `privacy`: 公開設定（public/unlisted/private）

### 動画タイトルについて

**動画のタイトルは自動的にファイル名から生成されます。**

例：
- ファイル名: `sample_video.mp4` → YouTubeタイトル: `sample_video`
- ファイル名: `旅行の思い出 2025.mov` → YouTubeタイトル: `旅行の思い出 2025`

拡張子は自動的に除去されます。タイトルをカスタマイズしたい場合は、Googleドライブにアップロードする前にファイル名を変更してください。

## 対応ファイル形式

- MP4
- AVI
- MOV
- WMV
- FLV
- MKV

## トラブルシューティング

### 認証エラーが発生する場合

1. `token.json`を削除して再認証
   ```bash
   rm token.json
   # Pythonの場合
   python youtube_auto_uploader.py --demo

   # Dockerの場合
   docker-compose run --rm youtube-uploader python youtube_auto_uploader.py --demo
   ```

2. `credentials.json`が正しく配置されているか確認
   - プロジェクトルートに配置されている必要があります
   - JSONファイルの中身が正しいか確認

### ファイルが検出されない場合

- `config.json`のフォルダIDが正しいか確認
  ```json
  {
    "drive_folder_id": "正しいフォルダID"
  }
  ```
- Googleドライブでフォルダへのアクセス権限があるか確認
- 動画ファイルの拡張子が対応しているか確認（.mp4, .avi, .mov, .wmv, .flv, .mkv）

### Dockerで認証画面が表示されない場合

Dockerコンテナ内で実行する場合、認証URLが表示されますのでブラウザで手動で開いてください：

```
Please visit this URL to authorize this application: https://accounts.google.com/o/oauth2/...
```

### Docker Desktopが起動しない場合

- Docker Desktopがインストールされているか確認
- Docker Desktopを起動して、緑色（Running）になっているか確認
- メモリとCPUのリソースが十分か確認（Settings → Resources）

## 常時稼働について

**重要:** このスクリプトは実行しているPCで動作します。PCを閉じるとスクリプトも停止します。

常時稼働させる方法については、[DEPLOYMENT.md](DEPLOYMENT.md) を参照してください。

推奨される稼働方法：
1. **Google Cloud Run**（推奨） - 月額$2-3、管理不要
2. **Google Compute Engine** - 完全な制御が可能
3. **自宅サーバー / Raspberry Pi** - ランニングコスト最小
4. **クラウドVPS** - シンプルな管理

詳細なセットアップ手順は [DEPLOYMENT.md](DEPLOYMENT.md) に記載されています。

## クイックスタート（Docker Desktop）

Docker Desktopがインストールされている場合、最速でデモを実行できます：

### 1. 必要なファイルを準備

```bash
# 設定ファイルを作成
cp config.json.sample config.json

# config.json を編集して drive_folder_id を設定
# credentials.json をプロジェクトルートに配置
```

### 2. Google認証を実行（初回のみ・重要）

**Dockerで実行する前に、ローカルで認証を完了させる必要があります。**

#### Python環境がある場合（推奨）

```bash
# 依存パッケージをインストール
pip install -r requirements.txt

# 認証のみ実行（すぐに Ctrl+C で終了してOK）
python youtube_auto_uploader.py

# ブラウザが開いてGoogle認証が求められます
# 認証が完了すると token.json が生成されます
```

認証が完了したら、`Ctrl+C`でスクリプトを停止してください。`token.json`が作成されていればOKです。

#### Python環境がない場合

以下の手順で手動認証を行います：

1. 一時的にPythonをインストールするか、別のPCで認証を実行
2. 生成された`token.json`をこのプロジェクトディレクトリにコピー

> **なぜ事前認証が必要？**
> Dockerコンテナ内ではブラウザが自動的に開かないため、ローカルで先に認証を済ませておく必要があります。`token.json`が一度生成されれば、Dockerから問題なく使用できます。

### 3. Dockerでデモモードを実行

```bash
# 誤って作成されたディレクトリがあれば削除（初回のみ）
rm -rf uploaded_files.json temp_downloads

# Dockerイメージをビルド（初回のみ）
docker compose build

# デモモード起動（10秒ごとチェック、1時間で終了）
docker compose run --rm youtube-uploader python youtube_auto_uploader.py --demo
```

`token.json`が既に存在するため、認証なしで実行されます。

> **エラーが出る場合:** `[Errno 21] Is a directory: 'uploaded_files.json'`というエラーが出た場合は、[TROUBLESHOOTING.md](TROUBLESHOOTING.md#致命的なエラー-errno-21-is-a-directory-uploaded_filesjson)を参照してください。

### 4. 常時稼働させる（オプション）

```bash
# バックグラウンドで起動
docker-compose up -d

# ログ確認
docker-compose logs -f
```

## 注意事項

- YouTubeには1日あたりのアップロード制限があります
- 大容量ファイルのアップロードには時間がかかる場合があります
- スクリプトは常時起動している必要があります（バックグラウンドで実行することを推奨）
- PCを閉じても動作し続けるようにするには、[DEPLOYMENT.md](DEPLOYMENT.md) を参照してください

## ライセンス

MIT License
