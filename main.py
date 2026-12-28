import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from utils.logger import setup_logger
from gui.app import PDFStudioProApp


def main():
    logger = setup_logger()
    logger.info("Starting PDF Studio Pro v2.2.1 (Matte Velvet Dark)...")
    app = PDFStudioProApp()
    app.mainloop()


if __name__ == "__main__":
    main()
