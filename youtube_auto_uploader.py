#!/usr/bin/env python3
"""
YouTube Auto Uploader from Google Drive

Googleドライブの特定フォルダを監視し、新しい動画ファイルを自動的にYouTubeにアップロードします。
"""

import os
import sys
import json
import time
import pickle
import argparse
from datetime import datetime, timedelta
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError

# Google API のスコープ
SCOPES = [
    'https://www.googleapis.com/auth/drive.readonly',
    'https://www.googleapis.com/auth/youtube.upload'
]

# 対応する動画ファイルの拡張子
VIDEO_EXTENSIONS = {'.mp4', '.avi', '.mov', '.wmv', '.flv', '.mkv'}

# アップロード済みファイルを記録するファイル
UPLOADED_FILES_DB = 'uploaded_files.json'


class YouTubeAutoUploader:
    """Google DriveからYouTubeへの自動アップロードを管理するクラス"""

    def __init__(self, config_path='config.json', demo_mode=False):
        """
        初期化

        Args:
            config_path: 設定ファイルのパス
            demo_mode: デモモードで実行するかどうか
        """
        self.config = self.load_config(config_path)
        self.demo_mode = demo_mode
        self.credentials = self.get_credentials()
        self.drive_service = build('drive', 'v3', credentials=self.credentials)
        self.youtube_service = build('youtube', 'v3', credentials=self.credentials)
        self.uploaded_files = self.load_uploaded_files()

    def load_config(self, config_path):
        """設定ファイルを読み込む"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)

            if 'drive_folder_id' not in config:
                raise ValueError("設定ファイルに 'drive_folder_id' が設定されていません")

            return config
        except FileNotFoundError:
            print(f"エラー: 設定ファイル '{config_path}' が見つかりません")
            print("config.json.sample をコピーして config.json を作成してください")
            raise
        except json.JSONDecodeError as e:
            print(f"エラー: 設定ファイルのJSON形式が不正です: {e}")
            raise

    def get_credentials(self):
        """Google APIの認証情報を取得する"""
        creds = None

        # token.jsonがあれば読み込む
        if os.path.exists('token.json'):
            creds = Credentials.from_authorized_user_file('token.json', SCOPES)

        # 有効な認証情報がない場合は新規取得
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                print("認証情報を更新中...")
                creds.refresh(Request())
            else:
                if not os.path.exists('credentials.json'):
                    print("エラー: credentials.json が見つかりません")
                    print("Google Cloud Consoleから認証情報をダウンロードしてください")
                    raise FileNotFoundError("credentials.json が見つかりません")

                print("初回認証を行います。ブラウザが開きます...")
                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', SCOPES)
                creds = flow.run_local_server(port=0)

            # 認証情報を保存
            with open('token.json', 'w') as token:
                token.write(creds.to_json())
            print("認証情報を保存しました")

        return creds

    def load_uploaded_files(self):
        """アップロード済みファイルのリストを読み込む"""
        if os.path.exists(UPLOADED_FILES_DB):
            try:
                with open(UPLOADED_FILES_DB, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                return {}
        return {}

    def save_uploaded_files(self):
        """アップロード済みファイルのリストを保存する"""
        with open(UPLOADED_FILES_DB, 'w', encoding='utf-8') as f:
            json.dump(self.uploaded_files, f, ensure_ascii=False, indent=2)

    def get_new_video_files(self):
        """Googleドライブから新しい動画ファイルを取得する"""
        folder_id = self.config['drive_folder_id']

        try:
            # フォルダ内のファイルを取得
            query = f"'{folder_id}' in parents and trashed=false"
            results = self.drive_service.files().list(
                q=query,
                fields="files(id, name, mimeType, createdTime, modifiedTime)",
                orderBy="createdTime desc"
            ).execute()

            files = results.get('files', [])

            # 動画ファイルのみフィルタリング
            video_files = []
            for file in files:
                file_ext = Path(file['name']).suffix.lower()
                if file_ext in VIDEO_EXTENSIONS:
                    # まだアップロードしていないファイルのみ
                    if file['id'] not in self.uploaded_files:
                        video_files.append(file)

            return video_files

        except HttpError as error:
            print(f"Google Drive API エラー: {error}")
            return []

    def download_file(self, file_id, file_name):
        """Googleドライブからファイルをダウンロードする"""
        try:
            request = self.drive_service.files().get_media(fileId=file_id)

            # 一時ディレクトリに保存
            temp_dir = Path('temp_downloads')
            temp_dir.mkdir(exist_ok=True)
            file_path = temp_dir / file_name

            print(f"  ダウンロード中: {file_name}")

            with open(file_path, 'wb') as f:
                downloader = request.execute()
                f.write(downloader)

            print(f"  ダウンロード完了: {file_path}")
            return file_path

        except HttpError as error:
            print(f"ファイルのダウンロードに失敗: {error}")
            return None

    def upload_to_youtube(self, file_path, original_name):
        """YouTubeに動画をアップロードする"""
        try:
            # 動画のメタデータを設定
            youtube_defaults = self.config.get('youtube_defaults', {})

            # ファイル名から拡張子を除いたものをタイトルに使用
            title = Path(original_name).stem

            body = {
                'snippet': {
                    'title': title,
                    'description': youtube_defaults.get('description',
                                                        'Uploaded from Google Drive'),
                    'categoryId': youtube_defaults.get('category', '22')
                },
                'status': {
                    'privacyStatus': youtube_defaults.get('privacy', 'unlisted')
                }
            }

            # メディアファイルを準備
            media = MediaFileUpload(
                str(file_path),
                chunksize=1024*1024,  # 1MB chunks
                resumable=True
            )

            print(f"  YouTubeにアップロード中: {title}")

            # アップロードリクエストを実行
            request = self.youtube_service.videos().insert(
                part=','.join(body.keys()),
                body=body,
                media_body=media
            )

            response = None
            while response is None:
                status, response = request.next_chunk()
                if status:
                    progress = int(status.progress() * 100)
                    print(f"  アップロード進捗: {progress}%")

            video_id = response['id']
            video_url = f"https://www.youtube.com/watch?v={video_id}"

            print(f"  ✓ アップロード完了!")
            print(f"  動画URL: {video_url}")

            return video_url

        except HttpError as error:
            print(f"YouTubeアップロードエラー: {error}")
            return None

    def cleanup_temp_file(self, file_path):
        """一時ファイルを削除する"""
        try:
            if file_path and os.path.exists(file_path):
                os.remove(file_path)
                print(f"  一時ファイルを削除: {file_path}")
        except Exception as e:
            print(f"一時ファイルの削除に失敗: {e}")

    def process_new_files(self):
        """新しいファイルを処理する"""
        print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Googleドライブをチェック中...")

        new_files = self.get_new_video_files()

        if not new_files:
            print("  新しい動画ファイルはありません")
            return

        print(f"  {len(new_files)}件の新しい動画ファイルを検出しました")

        for file in new_files:
            print(f"\n処理中: {file['name']}")

            # ファイルをダウンロード
            local_path = self.download_file(file['id'], file['name'])

            if local_path:
                # YouTubeにアップロード
                video_url = self.upload_to_youtube(local_path, file['name'])

                if video_url:
                    # アップロード済みとして記録
                    self.uploaded_files[file['id']] = {
                        'name': file['name'],
                        'uploaded_at': datetime.now().isoformat(),
                        'youtube_url': video_url
                    }
                    self.save_uploaded_files()

                    print(f"\n{'='*60}")
                    print(f"✓ 新しい動画がアップロードされました!")
                    print(f"  ファイル名: {file['name']}")
                    print(f"  YouTube URL: {video_url}")
                    print(f"{'='*60}\n")

                # 一時ファイルを削除
                self.cleanup_temp_file(local_path)

    def run(self):
        """メインループを実行する"""
        if self.demo_mode:
            self.run_demo_mode()
        else:
            self.run_normal_mode()

    def run_demo_mode(self):
        """デモモードで実行する（10秒ごとチェック、1時間後終了）"""
        check_interval = 10  # 10秒
        duration = 60 * 60  # 1時間（秒）
        start_time = datetime.now()
        end_time = start_time + timedelta(seconds=duration)

        print("=" * 60)
        print("YouTube Auto Uploader 起動 [デモモード]")
        print("=" * 60)
        print(f"監視フォルダID: {self.config['drive_folder_id']}")
        print(f"チェック間隔: {check_interval}秒")
        print(f"開始時刻: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"終了予定時刻: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"実行時間: 1時間")
        print("=" * 60)
        print("\n手動で終了するには Ctrl+C を押してください\n")

        check_count = 0

        try:
            while datetime.now() < end_time:
                check_count += 1
                remaining = end_time - datetime.now()
                remaining_minutes = int(remaining.total_seconds() / 60)

                print(f"\n{'='*60}")
                print(f"チェック回数: {check_count} | 残り時間: {remaining_minutes}分")
                print(f"{'='*60}")

                try:
                    self.process_new_files()
                except Exception as e:
                    print(f"エラーが発生しました: {e}")
                    print("処理を続行します...\n")

                # 終了時刻に達していない場合のみスリープ
                if datetime.now() < end_time:
                    print(f"\n次回チェック: {check_interval}秒後")
                    time.sleep(check_interval)

            print("\n" + "=" * 60)
            print("デモモード終了（1時間経過）")
            print(f"総チェック回数: {check_count}")
            print(f"終了時刻: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print("=" * 60)

        except KeyboardInterrupt:
            print("\n\n" + "=" * 60)
            print("デモモード手動終了")
            print(f"実行時間: {datetime.now() - start_time}")
            print(f"総チェック回数: {check_count}")
            print("=" * 60)

    def run_normal_mode(self):
        """通常モードで実行する"""
        check_interval = self.config.get('check_interval_minutes', 10) * 60

        print("=" * 60)
        print("YouTube Auto Uploader 起動")
        print("=" * 60)
        print(f"監視フォルダID: {self.config['drive_folder_id']}")
        print(f"チェック間隔: {check_interval // 60}分")
        print(f"開始時刻: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        print("\n終了するには Ctrl+C を押してください\n")

        try:
            while True:
                try:
                    self.process_new_files()
                except Exception as e:
                    print(f"エラーが発生しました: {e}")
                    print("処理を続行します...\n")

                print(f"\n次回チェック: {check_interval // 60}分後")
                time.sleep(check_interval)

        except KeyboardInterrupt:
            print("\n\nプログラムを終了します")


def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(
        description='YouTube Auto Uploader - Googleドライブから自動的にYouTubeにアップロード'
    )
    parser.add_argument(
        '--demo',
        action='store_true',
        help='デモモードで起動（10秒ごとチェック、1時間後自動終了）'
    )
    parser.add_argument(
        '--config',
        default='config.json',
        help='設定ファイルのパス（デフォルト: config.json）'
    )

    args = parser.parse_args()

    try:
        uploader = YouTubeAutoUploader(
            config_path=args.config,
            demo_mode=args.demo
        )
        uploader.run()
    except Exception as e:
        print(f"致命的なエラー: {e}")
        return 1

    return 0


if __name__ == '__main__':
    exit(main())
