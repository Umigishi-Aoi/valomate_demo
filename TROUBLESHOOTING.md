# トラブルシューティングガイド

## Docker関連のエラー

### `致命的なエラー: [Errno 21] Is a directory: 'uploaded_files.json'`

このエラーは、Dockerがファイルをディレクトリとしてマウントしてしまった場合に発生します。

**原因:**
- `uploaded_files.json`がローカルに存在しない状態でDockerを起動すると、ディレクトリとして作成されてしまう
- Dockerのボリュームマウントの仕様による

**解決方法:**

```bash
# 1. 誤って作成されたディレクトリを削除
rm -rf uploaded_files.json temp_downloads

# 2. docker-compose.ymlが最新版であることを確認
# （プロジェクトディレクトリ全体をマウントする形式）

# 3. Dockerコンテナを再起動
docker compose down
docker compose run --rm youtube-uploader python youtube_auto_uploader.py --demo
```

**予防方法:**
- 最新の`docker-compose.yml`を使用する（プロジェクトディレクトリ全体をマウント）
- `uploaded_files.json`や`temp_downloads`は自動生成されるため、事前に作成不要

---

### `zsh: permission denied: docker-compose`

このエラーは、`docker-compose`コマンドの実行権限がない、または正しくインストールされていない場合に発生します。

#### 解決方法1: Docker Desktop付属のdocker composeを使用（推奨）

Docker Desktopをインストールしている場合、`docker compose`（ハイフンなし）コマンドが使用できます。

```bash
# 新しい形式（推奨）
docker compose build
docker compose up -d
docker compose down
docker compose logs -f
docker compose run --rm youtube-uploader python youtube_auto_uploader.py --demo
```

**重要:** `docker-compose`（ハイフンあり）ではなく、`docker compose`（スペース）を使用してください。

#### 解決方法2: Docker Desktopが起動しているか確認

```bash
# Docker Desktopのステータス確認
docker info

# Dockerバージョン確認
docker version

# docker composeが使えるか確認
docker compose version
```

Docker Desktopが起動していない場合：
1. アプリケーションから「Docker Desktop」を起動
2. ステータスが緑色（Running）になるまで待つ
3. 再度コマンドを実行

#### 解決方法3: docker-composeを手動でインストール

もし古い`docker-compose`（ハイフンあり）を使用したい場合：

**macOS (Homebrew):**
```bash
brew install docker-compose
```

**macOS (手動インストール):**
```bash
# docker-composeをダウンロード
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose

# 実行権限を付与
sudo chmod +x /usr/local/bin/docker-compose

# インストール確認
docker-compose --version
```

**Linux:**
```bash
# docker-composeをダウンロード
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose

# 実行権限を付与
sudo chmod +x /usr/local/bin/docker-compose

# インストール確認
docker-compose --version
```

#### 解決方法4: PATHの確認

docker-composeがインストールされているのにコマンドが見つからない場合：

```bash
# docker-composeの場所を確認
which docker-compose

# PATHを確認
echo $PATH

# .zshrcにPATHを追加（必要な場合）
echo 'export PATH="/usr/local/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

---

## このプロジェクトでの推奨コマンド

### 新しい形式（Docker Desktop使用時）

```bash
# ビルド
docker compose build

# 通常モードで起動（バックグラウンド）
docker compose up -d

# デモモードで起動
docker compose run --rm youtube-uploader python youtube_auto_uploader.py --demo

# ログ確認
docker compose logs -f

# 停止
docker compose down
```

### 古い形式（docker-composeインストール済み）

```bash
# ビルド
docker-compose build

# 通常モードで起動（バックグラウンド）
docker-compose up -d

# デモモードで起動
docker-compose run --rm youtube-uploader python youtube_auto_uploader.py --demo

# ログ確認
docker-compose logs -f

# 停止
docker-compose down
```

**どちらの形式でも動作は同じです。**

---

## その他のDocker関連エラー

### エラー: `Cannot connect to the Docker daemon`

**原因:** Docker Desktopが起動していない

**解決方法:**
1. Docker Desktopアプリを起動
2. メニューバーのDockerアイコンが緑色になるまで待つ
3. コマンドを再実行

### エラー: `docker: command not found`

**原因:** Dockerがインストールされていない

**解決方法:**
1. [Docker Desktop](https://www.docker.com/products/docker-desktop)をダウンロード
2. インストーラーを実行
3. ターミナルを再起動
4. `docker --version`で確認

### エラー: `No such file or directory: docker-compose.yml`

**原因:** プロジェクトディレクトリにいない

**解決方法:**
```bash
# プロジェクトディレクトリに移動
cd /Users/azumayuta/development/projects/valomate_demo

# ファイルが存在するか確認
ls -la docker-compose.yml

# コマンドを実行
docker compose build
```

### エラー: `pull access denied for youtube-uploader`

**原因:** イメージがビルドされていない

**解決方法:**
```bash
# イメージをビルド
docker compose build

# 再度実行
docker compose up -d
```

### エラー: `port is already allocated`

**原因:** 他のコンテナがポートを使用している（このプロジェクトでは通常発生しません）

**解決方法:**
```bash
# すべてのコンテナを停止
docker compose down

# 他のプロジェクトのコンテナも停止
docker ps -a
docker stop $(docker ps -aq)

# 再起動
docker compose up -d
```

---

## Python関連のエラー

### エラー: `ModuleNotFoundError: No module named 'google'`

**原因:** 依存パッケージがインストールされていない

**解決方法:**
```bash
pip install -r requirements.txt
```

### エラー: `credentials.json が見つかりません`

**原因:** Google Cloud Consoleから認証情報をダウンロードしていない

**解決方法:**
1. [README.md](README.md#2-google-cloud-platformの設定)の手順に従う
2. `credentials.json`をプロジェクトルートに配置
3. ファイル名が正確に`credentials.json`であることを確認

### エラー: `設定ファイルに 'drive_folder_id' が設定されていません`

**原因:** `config.json`が正しく設定されていない

**解決方法:**
```bash
# config.json.sampleをコピー
cp config.json.sample config.json

# エディタで開いて編集
nano config.json

# drive_folder_idを設定
{
  "drive_folder_id": "YOUR_ACTUAL_FOLDER_ID"
}
```

---

## 認証関連のエラー

### エラー: `invalid_grant: Token has been expired or revoked`

**原因:** 認証トークンが期限切れ

**解決方法:**
```bash
# token.jsonを削除
rm token.json

# 再認証
python youtube_auto_uploader.py
```

### エラー: `Access blocked: This app's request is invalid`

**原因:** OAuth同意画面が正しく設定されていない

**解決方法:**
1. [Google Cloud Console](https://console.cloud.google.com/)にアクセス
2. 「APIとサービス」→「OAuth同意画面」
3. アプリケーションの種類を確認（外部でOK）
4. テストユーザーに自分のメールアドレスを追加

---

## ファイル検出の問題

### 動画がアップロードされない

**確認事項:**

1. **Googleドライブにファイルがあるか**
   ```bash
   # config.jsonのフォルダIDを確認
   cat config.json | grep drive_folder_id
   ```

2. **対応フォーマットか**
   - MP4, AVI, MOV, WMV, FLV, MKV

3. **既にアップロード済みではないか**
   ```bash
   # アップロード履歴を確認
   cat uploaded_files.json

   # 履歴をリセットする場合
   rm uploaded_files.json
   ```

4. **フォルダへのアクセス権限があるか**
   - Googleドライブでフォルダを開けるか確認

---

## macOS固有の問題

### エラー: `Operation not permitted`

**原因:** macOSのセキュリティ設定

**解決方法:**
1. システム環境設定 → セキュリティとプライバシー
2. 「フルディスクアクセス」タブ
3. ターミナル（またはiTerm）を追加

### エラー: `xcrun: error: invalid active developer path`

**原因:** Xcode Command Line Toolsがインストールされていない

**解決方法:**
```bash
xcode-select --install
```

---

## サポート

上記で解決しない場合：

1. エラーメッセージ全体をコピー
2. 実行したコマンドを記録
3. 環境情報を確認：
   ```bash
   # システム情報
   uname -a

   # Dockerバージョン
   docker version
   docker compose version

   # Pythonバージョン
   python --version
   ```

4. 以下を確認：
   - Docker Desktopが起動しているか
   - `credentials.json`と`config.json`が存在するか
   - `token.json`が生成されているか（認証後）
