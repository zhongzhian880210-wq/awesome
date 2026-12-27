from io import BytesIO
from docx import Document
from docx.shared import Pt

def make_docx(title: str, content: str) -> BytesIO:
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "宋体"
    style.font.size = Pt(11)
    doc.add_heading(title or "骨科病历草稿", 0)
    doc.add_paragraph("提示：本文件为 AI 辅助整理草稿，须由经治医生审核、修改并按医院制度确认。")
    for line in (content or "").splitlines():
        if line.strip():
            if len(line.strip()) < 28 and (line.strip().endswith("：") or line.strip() in {"主诉", "现病史", "既往史", "体格检查", "专科检查", "辅助检查", "初步诊断", "诊疗计划", "待补充信息", "医生审核清单"}):
                doc.add_heading(line.strip().rstrip("："), level=2)
            else:
                doc.add_paragraph(line)
    output = BytesIO()
    doc.save(output)
    output.seek(0)
    return output
