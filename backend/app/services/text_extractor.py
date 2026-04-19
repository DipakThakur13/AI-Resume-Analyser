import shutil
import subprocess
import tempfile
from pathlib import Path

import docx2txt
from pypdf import PdfReader


class TextExtractorError(RuntimeError):
    pass


class TextExtractor:
    def extract(self, file_path: Path) -> str:
        suffix = file_path.suffix.lower()
        if suffix == ".pdf":
            return self._extract_pdf(file_path)
        if suffix == ".docx":
            return self._extract_docx(file_path)
        if suffix == ".doc":
            return self._extract_doc(file_path)
        raise TextExtractorError(f"Unsupported file type: {suffix}")

    def _extract_pdf(self, file_path: Path) -> str:
        reader = PdfReader(str(file_path))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
        if text.strip():
            return text
        raise TextExtractorError("Unable to extract text from PDF.")

    def _extract_docx(self, file_path: Path) -> str:
        text = docx2txt.process(str(file_path))
        if text.strip():
            return text
        raise TextExtractorError("Unable to extract text from DOCX.")

    def _extract_doc(self, file_path: Path) -> str:
        extractors = [self._extract_doc_via_textract, self._extract_doc_via_word, self._extract_doc_via_antiword]
        for extractor in extractors:
            try:
                text = extractor(file_path)
                if text.strip():
                    return text
            except Exception:
                continue
        raise TextExtractorError(
            "Legacy DOC extraction requires textract, antiword, or Microsoft Word automation on Windows."
        )

    def _extract_doc_via_textract(self, file_path: Path) -> str:
        import textract  # type: ignore

        return textract.process(str(file_path)).decode("utf-8", errors="ignore")

    def _extract_doc_via_word(self, file_path: Path) -> str:
        import win32com.client  # type: ignore

        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "resume.txt"
            word = win32com.client.Dispatch("Word.Application")
            word.Visible = False
            doc = word.Documents.Open(str(file_path))
            doc.SaveAs(str(output), FileFormat=2)
            doc.Close()
            word.Quit()
            return output.read_text(encoding="utf-8", errors="ignore")

    def _extract_doc_via_antiword(self, file_path: Path) -> str:
        executable = shutil.which("antiword")
        if not executable:
            raise FileNotFoundError("antiword is not installed")
        completed = subprocess.run(
            [executable, str(file_path)],
            check=True,
            capture_output=True,
            text=True,
        )
        return completed.stdout
