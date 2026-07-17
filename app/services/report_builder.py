import re
from datetime import datetime
from pathlib import Path

from docx import Document
from docx.shared import Pt

from app.schemas import TenderItem


def _safe_filename(value: str) -> str:
    value = re.sub(r"[\\/:*?\"<>|]", "_", value)
    value = re.sub(r"\s+", "", value)
    return value[:80] or "招投标信息汇总"


def build_report(query: str, items: list[TenderItem], output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d%H%M")
    path = output_dir / f"{_safe_filename(query)}_{timestamp}.docx"

    document = Document()
    document.styles["Normal"].font.name = "Microsoft YaHei"
    document.styles["Normal"].font.size = Pt(10.5)
    document.add_heading("招投标信息汇总报告", level=0)
    document.add_paragraph(f"用户问题：{query}")
    document.add_paragraph(f"生成时间：{datetime.now():%Y-%m-%d %H:%M:%S}")
    document.add_paragraph(f"本次共汇总 {len(items)} 条信息。")

    for index, item in enumerate(items, start=1):
        document.add_heading(f"{index}. {item.title}", level=1)
        document.add_paragraph(f"发布时间：{item.published_at.isoformat()}")
        document.add_paragraph(f"来源链接：{item.source_url}")
        document.add_paragraph(f"核心内容：{item.summary}")
        document.add_paragraph(f"附件链接：{item.attachment_url or '无/未披露'}")

    document.save(path)
    return path

