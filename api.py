import datetime
import json
import os
from typing import TypedDict, Any, Final

import requests
from dotenv import load_dotenv

load_dotenv()


class MetadataResultSet(TypedDict):
    count: int


class Metadata(TypedDict):
    title: str
    parameter: dict[str, str]
    resultset: MetadataResultSet
    processDateTime: str
    status: str
    message: str


class EdinetResponse(TypedDict):
    metadata: Metadata
    results: list[dict[str, Any]]


class EdinetWrapper:
    BASE_URL: Final[str] = "https://api.edinet-fsa.go.jp/api"
    API_VERSION: Final[str] = "v2"

    def __init__(self, api_key: str) -> None:
        self.subscription_key = api_key

        self.session = requests.Session()

    def get_list_of_documents(self, date: datetime.date = datetime.date.today()) -> EdinetResponse:
        endpoint = f"{self.BASE_URL}/{self.API_VERSION}/documents.json"

        params = {
            "date": date.strftime("%Y-%m-%d"),
            "type": 2,
            "Subscription-Key": self.subscription_key
        }

        try:
            res = self.session.get(url=endpoint, params=params)
            res.raise_for_status()
            return res.json()
        except requests.exceptions.RequestException as e:
            print(f"APIリクエスト中にエラーが発生しました: {e}")
            raise
        except json.JSONDecodeError:
            print("APIレスポンスのJSONデコードに失敗しました。")
            raise

    def get_document(self, document_id: str) -> bytes | None:
        endpoint = f"{self.BASE_URL}/{self.API_VERSION}/documents/{document_id}"

        params = {
            "type": 1,  # 1: 提出書類のXBRLファイル（zip）, 5: PDFファイル
            "Subscription-Key": self.subscription_key
        }

        try:
            res = self.session.get(url=endpoint, params=params)
            res.raise_for_status()
            # ファイルコンテンツはバイナリデータとして返します
            return res.content
        except requests.exceptions.RequestException as e:
            print(f"ドキュメント取得中にエラーが発生しました: {e}")
            raise


if __name__ == "__main__":
    edinet = EdinetWrapper(str(os.getenv("EDINET_API_KEY")))
    ls = edinet.get_list_of_documents(date=datetime.date(2025, 10, 9))
    print(ls["metadata"])
