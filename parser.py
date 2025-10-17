import pathlib

from arelle import Cntlr, ModelManager


class EdinetParser:
    def __init__(self):
        self.control = Cntlr.Cntlr(logFileName="log/arelle.log")
        self.model_manager = ModelManager.initialize(self.control)
        self.date_target =
        pass

    def load(self, xbrl_dir: pathlib.Path):
        pass

    def parse_data(self):
        self.parse_major_share_holder()
        self.treasury_share()

    def save_db(self):
        pass

    def parse_major_share_holder(self):
        pass

    def treasury_share(self):
        pass

    def close(self):
        self.control.close()


class EdinetSpecificParser:
    def __init__(self) -> None:
        pass

    def parse_data(self, model_xbrl):
        pass

    def table_name(self):
        pass


class MajorShareHolders(EdinetParser):
    def table_name(self) -> str:
        return "UFO_MajorShareHolders"

    def parse_data(self, model_xbrl):
        context_ref = "FillingDateInstant"

        return {

        }


if __name__ == '__main__':
    edinet_parser = EdinetParser()
