import datetime
import downloader
import parser


def edinet_batch(disclosure_date: datetime.date):
    edinet_parser = parser.EdinetParser()
    doc_ids = downloader.get_all_security_report_id(disclosure_date)

    for doc_id in doc_ids:
        xbrl_dir = downloader.get_document_zip(doc_id)
        edinet_parser.load(xbrl_dir)
        edinet_parser.parse_data()
        downloader.remove_document_zip(xbrl_dir)

    edinet_parser.save_db()


if __name__ == '__main__':
    res = edinet_batch(datetime.date(2025, 6, 2))
    print(res)
