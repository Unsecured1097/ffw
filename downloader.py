import datetime
import logging
import os
import shutil
import zipfile
from pathlib import Path

from api import EdinetWrapper

TMP_BASE_DIR = Path("log")


def get_all_security_report_doc_ids(api: EdinetWrapper, disclosure_date: datetime.date) -> list[str]:
    """
    指定された日に開示された有価証券報告書（訂正含む）のdocIDリストを取得します。
    """
    doc_ids = []
    response = api.get_list_of_documents(disclosure_date)

    if not response or 'results' not in response:
        return []

    for item in response['results']:
        ordinance_code = item.get("ordinanceCode")
        form_code = item.get("formCode")
        if ordinance_code == "010" and form_code in ["030000", "030001"]:
            if 'docID' in item:
                doc_ids.append(item['docID'])
    return doc_ids


def download_and_extract_document(api: EdinetWrapper, doc_id: str) -> Path:
    """
    ドキュメントのZIPファイルをダウンロードし、カレントディレクトリ配下の一時ディレクトリに展開します。
    展開先のXBRLファイル群が含まれるディレクトリパスを返します。
    """
    content = api.get_document(doc_id)
    if not content:
        raise FileNotFoundError(f"ドキュメント {doc_id} のコンテンツが空です。")

    # ベースとなる一時ディレクトリがなければ作成
    TMP_BASE_DIR.mkdir(exist_ok=True)

    # doc_id ごとのディレクトリパスを定義
    doc_temp_dir = TMP_BASE_DIR / doc_id
    # 既存のディレクトリがあれば一度削除してクリーンな状態にする
    if doc_temp_dir.exists():
        shutil.rmtree(doc_temp_dir)
    doc_temp_dir.mkdir()

    zip_path = doc_temp_dir / f"{doc_id}.zip"

    try:
        # ZIPファイルとして一時保存
        zip_path.write_bytes(content)

        # ZIPファイルを展開
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            # doc_idごとの一時ディレクトリに展開
            zip_ref.extractall(doc_temp_dir)

        # 不要になったZIPファイルを削除
        zip_path.unlink()

        # 展開されたファイルが含まれるディレクトリパスを返す
        extract_path = doc_temp_dir / "XBRL" / "PublicDoc"
        if not extract_path.is_dir():
            raise FileNotFoundError(
                f"ドキュメント {doc_id} のZIP内に期待された 'XBRL/PublicDoc' ディレクトリが見つかりません。")

        return extract_path

    except Exception as e:
        # エラーが発生した場合は作成した一時ディレクトリごとクリーンアップ
        if doc_temp_dir.exists():
            shutil.rmtree(doc_temp_dir)
        # 元の例外を含めて再送出
        raise IOError(f"ドキュメント {doc_id} のダウンロードまたは展開に失敗しました。") from e


def cleanup_document_files(dir_path: Path):
    """
    指定されたディレクトリを含む、作成された一時ディレクトリ全体を削除します。
    """
    if not dir_path or not dir_path.is_dir():
        return

    try:
        # --- 変更点 1: 削除ロジックを新しいディレクトリ構造に合わせる ---
        # dir_path は .../log/{doc_id}/XBRL/PublicDoc
        # 削除したいのは {doc_id} のディレクトリ (2つ上の親)
        doc_dir_to_delete = dir_path.parent.parent

        # 削除対象のディレクトリが、意図したベースディレクトリ配下にあることを念のため確認
        if doc_dir_to_delete.exists() and doc_dir_to_delete.parent == TMP_BASE_DIR:
            shutil.rmtree(doc_dir_to_delete)
        else:
            logging.warning(f"クリーンアップ対象外のディレクトリです: {dir_path}")

    except Exception as e:
        logging.warning(f"一時ディレクトリ {dir_path.parent.parent} のクリーンアップに失敗しました: {e}")


if __name__ == '__main__':
    # このモジュールを直接実行する場合のテストコード
    API_KEY = os.getenv("EDINET_API_KEY")
    if API_KEY:
        edinet_api = EdinetWrapper(API_KEY)
        # 実際にデータが存在する日付でテスト
        ids = get_all_security_report_doc_ids(edinet_api, datetime.date(2023, 6, 2))
        print(f"取得したdocIDの件数: {len(ids)}")
        if ids:
            doc_id_to_test = ids[0]
            print(f"最初のdocID: {doc_id_to_test}")

            # --- 変更点 3: テスト後にクリーンアップする ---
            extracted_path = None
            try:
                extracted_path = download_and_extract_document(edinet_api, doc_id_to_test)
                print(f"ファイルは正常に展開されました: {extracted_path}")
            finally:
                pass
                # if extracted_path:
                #    cleanup_document_files(extracted_path)
                #    print(f"一時ディレクトリ {extracted_path.parent.parent} をクリーンアップしました。")
    else:
        print("環境変数 'EDINET_API_KEY' が設定されていません。")
