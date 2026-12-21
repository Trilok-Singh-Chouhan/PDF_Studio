import sys
from pathlib import Path

# Ensure project root is on path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from utils.logger import setup_logger
from gui.app import PDFStudioProApp


def main():
    logger = setup_logger()
    logger.info("Starting PDF Studio Pro v1.1.0...")
    app = PDFStudioProApp()
    app.mainloop()


if __name__ == "__main__":
    main()
