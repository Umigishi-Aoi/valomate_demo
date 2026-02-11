# Docker Desktop 実行ガイド

このガイドでは、Docker Desktopを使用してYouTube Auto Uploaderをデモモードで実行する方法を詳しく説明します。

## 前提条件

### Docker Desktopのインストール

1. [Docker Desktop公式サイト](https://www.docker.com/products/docker-desktop)からダウンロード
   - **macOS**: Apple Silicon（M1/M2/M3）または Intel対応版を選択
   - **Windows**: WSL 2対応版を推奨

2. インストーラーを実行してインストール

3. Docker Desktopを起動
   - macOS: アプリケーションフォルダから起動
   - Windows: スタートメニューから起動

4. ステータスが緑色（Running）になるまで待つ

### 動作確認

ターミナル（またはコマンドプロンプト）で以下を実行：

```bash
docker --version
docker-compose --version
```

両方のコマンドでバージョンが表示されればOKです。

---

## クイックスタート

### ステップ1: プロジェクトのセットアップ

```bash
# プロジェクトディレクトリに移動
cd /path/to/valomate_demo

# 設定ファイルを作成
cp config.json.sample config.json
```

### ステップ2: Google Cloud Platform の設定

[README.md](README.md#2-google-cloud-platformの設定) の手順に従って：

1. Google Cloud Consoleでプロジェクトを作成
2. Google Drive API と YouTube Data API v3 を有効化
3. OAuth認証情報を作成
4. `credentials.json` をダウンロードしてプロジェクトルートに配置

### ステップ3: 設定ファイルの編集

`config.json` を開いて、GoogleドライブのフォルダIDを設定：

```json
{
  "drive_folder_id": "YOUR_FOLDER_ID_HERE",
  "check_interval_minutes": 10,
  "youtube_defaults": {
    "description": "この動画はGoogleドライブから自動的にアップロードされました。",
    "category": "22",
    "privacy": "unlisted"
  }
}
```

**重要な設定項目:**

1. **`drive_folder_id`**: 監視するGoogleドライブのフォルダID（必須）
   - フォルダIDの取得方法：
     1. Googleドライブで監視したいフォルダを開く
     2. URLを確認: `https://drive.google.com/drive/folders/FOLDER_ID_HERE`
     3. `FOLDER_ID_HERE` の部分をコピー

2. **`youtube_defaults`**: YouTubeアップロード時の設定
   - `description`: 動画の説明文
   - `category`: カテゴリID（22 = People & Blogs）
   - `privacy`: 公開設定（`unlisted` = 限定公開、`public` = 公開、`private` = 非公開）

**動画タイトルについて:**
動画のタイトルは**ファイル名から自動的に生成**されます。
- 例: `sample_video.mp4` → YouTubeタイトル: `sample_video`
- 拡張子は自動的に除去されます
- タイトルをカスタマイズしたい場合は、アップロード前にファイル名を変更してください

### ステップ4: 初回認証（重要・Docker実行前に必須）

**Dockerで実行する前に、ローカルで認証を完了させる必要があります。**

#### なぜ事前認証が必要？

Dockerコンテナ内ではブラウザが自動的に開かないため、認証画面にアクセスできません。そのため、ローカルで先に`token.json`を生成しておく必要があります。

#### 認証手順

```bash
# 1. Python依存パッケージをインストール
pip install -r requirements.txt

# 2. スクリプトを実行（認証のみ）
python youtube_auto_uploader.py
```

**認証の流れ:**

1. **ブラウザが自動的に開きます**

   以下のメッセージが表示され、ブラウザが開きます：
   ```
   初回認証を行います。ブラウザが開きます...
   ```

2. **Googleアカウントでログイン**

   使用するGoogleアカウントを選択してログイン

3. **「このアプリは確認されていません」の警告**

   自分で作成したアプリの場合、この警告が表示されます（正常です）：

   ```
   このアプリは確認されていません
   ```

   以下の手順で進めてください：
   - 「詳細」をクリック
   - 「（unsafe）に移動」または「アプリ名に移動」をクリック

4. **アクセス許可の確認**

   以下の権限を許可してください：
   - ✓ Googleドライブのファイルの表示とダウンロード
   - ✓ YouTubeアカウントの管理

   「許可」ボタンをクリック

5. **認証完了**

   ターミナルに以下のメッセージが表示されます：
   ```
   認証情報を保存しました
   ============================================================
   YouTube Auto Uploader 起動
   ============================================================
   監視フォルダID: YOUR_FOLDER_ID
   ...
   ```

6. **スクリプトを停止**

   認証が完了したら、`Ctrl+C`でスクリプトを停止してください。

   プロジェクトディレクトリに`token.json`が生成されていることを確認：
   ```bash
   ls -la token.json
   ```

#### ブラウザが開かない場合

ターミナルに以下のようなURLが表示された場合：
```
Please visit this URL to authorize this application:
https://accounts.google.com/o/oauth2/auth?...
```

このURLを手動でコピーして、ブラウザで開いてください。

#### 認証時のスクリーンショット手順

1. **ログイン画面**
   - Googleアカウントを選択

2. **警告画面**
   - 「このアプリは確認されていません」→「詳細」→「（アプリ名）に移動」

3. **権限の確認**
   - Google Drive: 「ファイルの表示とダウンロード」
   - YouTube: 「YouTubeアカウントの管理」
   - 「許可」をクリック

4. **完了**
   - ブラウザに「認証が完了しました。このタブを閉じてください」と表示される

### ステップ5: Dockerイメージのビルド

```bash
docker-compose build
```

初回は数分かかります。完了すると以下のようなメッセージが表示されます：
```
Successfully built xxxxxxxxx
Successfully tagged valomate_demo_youtube-uploader:latest
```

### ステップ6: デモモードで実行

`token.json`が既に存在するため、認証なしで実行されます。

```bash
docker-compose run --rm youtube-uploader python youtube_auto_uploader.py --demo
```

---

## デモモードの実行例

### 実行コマンド

```bash
docker-compose run --rm youtube-uploader python youtube_auto_uploader.py --demo
```

### 出力例

```
============================================================
YouTube Auto Uploader 起動 [デモモード]
============================================================
監視フォルダID: 1A2B3C4D5E6F7G8H9I0J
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

============================================================
チェック回数: 2 | 残り時間: 59分
============================================================

[2025-02-11 10:00:10] Googleドライブをチェック中...
  1件の新しい動画ファイルを検出しました

処理中: sample_video.mp4
  ダウンロード中: sample_video.mp4
  ダウンロード完了: /app/temp_downloads/sample_video.mp4
  YouTubeにアップロード中: sample_video
  アップロード進捗: 25%
  アップロード進捗: 50%
  アップロード進捗: 75%
  アップロード進捗: 100%
  ✓ アップロード完了!
  動画URL: https://www.youtube.com/watch?v=xxxxxxxxxxx

============================================================
✓ 新しい動画がアップロードされました!
  ファイル名: sample_video.mp4
  YouTube URL: https://www.youtube.com/watch?v=xxxxxxxxxxx
============================================================

  一時ファイルを削除: /app/temp_downloads/sample_video.mp4

次回チェック: 10秒後
```

### 手動終了

デモモード実行中に `Ctrl+C` を押すと、手動で終了できます：

```
^C

============================================================
デモモード手動終了
実行時間: 0:05:30
総チェック回数: 33
============================================================
```

### 自動終了

1時間経過すると自動的に終了します：

```
============================================================
デモモード終了（1時間経過）
総チェック回数: 360
終了時刻: 2025-02-11 11:00:00
============================================================
```

---

## 通常モードでの常時稼働

デモモードで動作確認ができたら、通常モードで常時稼働させることができます。

### バックグラウンドで起動

```bash
docker-compose up -d
```

**`-d` オプション**: デタッチモード（バックグラウンド実行）

### ステータス確認

```bash
docker-compose ps
```

出力例：
```
         Name                       Command               State    Ports
--------------------------------------------------------------------------
youtube-uploader         python youtube_auto_uploade...   Up
```

### ログの確認

```bash
# リアルタイムでログを表示
docker-compose logs -f

# 最新100行を表示
docker-compose logs --tail=100

# 特定の時間以降のログを表示
docker-compose logs --since 2025-02-11T10:00:00
```

### 停止

```bash
docker-compose down
```

---

## Docker Desktopのダッシュボード

### コンテナの確認

1. Docker Desktopを開く
2. 「Containers」タブを選択
3. `youtube-uploader` コンテナが表示される

### ログの確認（GUI）

1. コンテナ名をクリック
2. 「Logs」タブでリアルタイムログを確認

### コンテナの操作（GUI）

- **停止**: Stopボタン
- **開始**: Startボタン
- **削除**: Deleteボタン

---

## よくある質問

### Q1. Dockerイメージのビルドに失敗する

**A1.** Docker Desktopが起動していることを確認してください。また、ネットワーク接続を確認してください。

```bash
# Docker Desktopのステータス確認
docker info
```

### Q2. Dockerから実行すると認証エラーが出る

**A2.** Dockerで実行する前に、必ずローカルで認証を完了させてください。

```bash
# 1. ローカルで認証を実行
pip install -r requirements.txt
python youtube_auto_uploader.py

# 2. 認証完了後、Ctrl+Cで停止

# 3. token.jsonが生成されたことを確認
ls -la token.json

# 4. Dockerから実行
docker-compose run --rm youtube-uploader python youtube_auto_uploader.py --demo
```

Dockerコンテナ内ではブラウザが開かないため、事前に`token.json`を生成しておく必要があります。

### Q3. 「このアプリは確認されていません」と表示される

**A3.** これは正常です。自分で作成したアプリの場合、Googleの審査を受けていないためこの警告が表示されます。

手順：
1. 「詳細」をクリック
2. 「（アプリ名）に移動」をクリック
3. 権限を確認して「許可」をクリック

### Q4. 認証画面でブラウザが開かない

**A4.** ターミナルにURLが表示されている場合は、それを手動でコピーしてブラウザで開いてください。

```
Please visit this URL to authorize this application:
https://accounts.google.com/o/oauth2/auth?...
```

このURLをコピーして、ブラウザのアドレスバーに貼り付けてアクセスしてください。

### Q5. 動画がアップロードされない

**A5.** 以下を確認してください：
- Googleドライブのフォルダに動画ファイルがあるか
- `config.json` のフォルダIDが正しいか
- 動画ファイルの拡張子が対応しているか（.mp4, .avi, .mov等）
- `token.json`が存在し、認証が完了しているか

### Q6. ポート番号のエラーが出る

**A6.** このアプリケーションはポートを使用しないため、ポートエラーは発生しないはずです。他のdocker-composeプロジェクトと干渉している可能性があります。

```bash
# 既存のコンテナを停止
docker-compose down

# 再度起動
docker-compose up -d
```

### Q7. 1時間以上デモモードを実行したい

**A7.** スクリプトを直接編集するか、通常モードで起動してください。

```bash
# 通常モードで起動（10分ごとチェック、手動停止まで継続）
docker-compose up
```

### Q8. Python環境がなく、認証ができない

**A8.** 以下の方法があります：

**方法1: Pythonを一時的にインストール**
```bash
# macOS
brew install python3

# Windows (Chocolatey)
choco install python

# 認証を実行
pip install -r requirements.txt
python youtube_auto_uploader.py

# 認証完了後、Pythonをアンインストールしても token.json は残ります
```

**方法2: 別のPCで認証**
- Python環境がある別のPCで認証を実行
- 生成された`token.json`をこのプロジェクトディレクトリにコピー

---

## ファイル構成

プロジェクトディレクトリの構成：

```
valomate_demo/
├── youtube_auto_uploader.py   # メインスクリプト
├── Dockerfile                  # Dockerイメージ定義
├── docker-compose.yml          # Docker Compose設定
├── requirements.txt            # Python依存パッケージ
├── config.json.sample          # 設定ファイルのサンプル
├── config.json                 # 設定ファイル（作成が必要）
├── credentials.json            # Google API認証情報（作成が必要）
├── token.json                  # 認証トークン（自動生成）
├── uploaded_files.json         # アップロード履歴（自動生成）
├── temp_downloads/             # 一時ダウンロードディレクトリ（自動生成）
├── README.md                   # 基本ドキュメント
├── DEPLOYMENT.md               # デプロイメントガイド
├── DOCKER_GUIDE.md             # このファイル
└── COST_ESTIMATE.md            # コスト試算
```

---

## トラブルシューティング

### Docker Desktopが起動しない

1. Docker Desktopを完全に終了
2. PCを再起動
3. Docker Desktopを再度起動

### ビルドが遅い

初回ビルドは時間がかかります（5-10分程度）。2回目以降はキャッシュが使われるため高速です。

### ディスク容量エラー

Dockerイメージは容量を使用します。不要なイメージを削除してください：

```bash
# 未使用のイメージを削除
docker system prune -a

# 特定のイメージを削除
docker rmi valomate_demo_youtube-uploader
```

### コンテナが起動しない

```bash
# コンテナのログを確認
docker-compose logs

# 詳細なエラー情報を表示
docker-compose up
```

---

## 次のステップ

デモモードで動作確認ができたら：

1. **通常モードで運用開始**
   ```bash
   docker-compose up -d
   ```

2. **クラウドにデプロイ**（推奨）
   - [DEPLOYMENT.md](DEPLOYMENT.md) を参照
   - Google Cloud Run で月額$2-3で常時稼働

3. **設定のカスタマイズ**
   - チェック間隔の変更
   - YouTube動画の公開設定変更
   - カテゴリの変更

---

## サポート

問題が解決しない場合は：

1. [README.md](README.md#トラブルシューティング) のトラブルシューティングを確認
2. [GitHub Issues](https://github.com/anthropics/claude-code/issues) で報告（該当する場合）
3. Google Cloud Platform や Docker の公式ドキュメントを参照
