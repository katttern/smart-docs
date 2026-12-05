"""Factory: choose the Document class by file extension. New formats are registered, not hard-coded."""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from smart_docs.document import Document, ImageDocument, TextDocument
from smart_docs.ocr import OcrEngine, TesseractAdapter

Creator = Callable[[Path], Document]


class DocumentFactory:
    """.txt/.md -> TextDocument; .png/.jpg/.jpeg/.tif/.tiff -> ImageDocument with the factory's OCR
    (TesseractAdapter if none is given); anything else -> ValueError.

    New formats are added with ``register``, not by editing an if/elif chain (open/closed principle).
    """

    TEXT_EXTENSIONS = (".txt", ".md")
    IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".tif", ".tiff")

    def __init__(self, ocr: OcrEngine | None = None):
        self.ocr = ocr if ocr is not None else TesseractAdapter()
        self._registry: dict[str, Creator] = {}
        for ext in self.TEXT_EXTENSIONS:
            self.register(ext, TextDocument)
        for ext in self.IMAGE_EXTENSIONS:
            self.register(ext, self._create_image)

    def _create_image(self, path: Path) -> Document:
        return ImageDocument(path, self.ocr)

    @staticmethod
    def _normalize(extension: str) -> str:
        extension = extension.lower()
        return extension if extension.startswith(".") else "." + extension

    def register(self, extension: str, creator: Creator) -> None:
        self._registry[self._normalize(extension)] = creator

    def create(self, path: str | Path) -> Document:
        path = Path(path)
        creator = self._registry.get(path.suffix.lower())
        if creator is None:
            raise ValueError(f"unsupported file type: {path.suffix or path.name!r}")
        return creator(path)
