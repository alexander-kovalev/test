from dataclasses import dataclass, field


@dataclass
class Metadata:
    title: str
    author: str
    language: str
    page_count: int


@dataclass
class EmbeddedImage:
    data: bytes
    ext: str  # "jpg" or "png"


@dataclass
class Page:
    index: int
    text: str
    images: list[EmbeddedImage] = field(default_factory=list)


@dataclass
class Chapter:
    title: str
    pages: list[Page]


@dataclass
class ConvertOptions:
    ocr: bool = True
    ocr_lang: str = "eng"
    pages_per_chapter: int = 20
    password: str = ""
