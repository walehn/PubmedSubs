#!/usr/bin/env python3
"""Gmail OAuth 토큰 설정 스크립트

이 스크립트를 실행하면 Gmail API 인증을 수행하고
token.json 파일을 생성합니다.

사전 준비:
1. Google Cloud Console에서 OAuth 클라이언트 ID 생성
2. client_id.json 파일 다운로드하여 프로젝트 루트에 배치

사용법:
    python oauth_setup.py
"""

import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

# Gmail API 스코프 (메일 전송 권한)
SCOPES = ["https://www.googleapis.com/auth/gmail.send"]


def main():
    """OAuth 인증 수행 및 토큰 저장"""
    client_id_path = Path("client_id.json")
    token_path = Path("token.json")

    if not client_id_path.exists():
        print("❌ client_id.json 파일이 없습니다.")
        print("\n다음 단계를 따라주세요:")
        print("1. Google Cloud Console (https://console.cloud.google.com) 접속")
        print("2. 새 프로젝트 생성 또는 기존 프로젝트 선택")
        print("3. Gmail API 활성화")
        print("4. OAuth 동의 화면 구성 (테스트 사용자 추가)")
        print("5. 사용자 인증 정보 → OAuth 2.0 클라이언트 ID 생성")
        print("6. 데스크톱 앱 유형 선택")
        print("7. JSON 다운로드 후 client_id.json으로 이름 변경")
        return

    creds = None

    # 기존 토큰 확인
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)

    # 유효한 인증 정보가 없으면 새로 획득
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("🔄 토큰 갱신 중...")
            creds.refresh(Request())
        else:
            print("🔐 브라우저에서 Google 계정 인증을 진행해주세요...")
            flow = InstalledAppFlow.from_client_secrets_file(
                str(client_id_path), SCOPES
            )
            creds = flow.run_local_server(port=0)

        # 토큰 저장
        with open(token_path, "w") as token:
            token.write(creds.to_json())

    print("✅ Gmail API 인증 완료!")
    print(f"📄 토큰 저장 위치: {token_path.absolute()}")


if __name__ == "__main__":
    main()
