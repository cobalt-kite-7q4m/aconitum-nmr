"""Typeset a Chinese chemistry manuscript without editing its source or images."""

import argparse
import hashlib
import html
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
from pypdf import PdfReader, PdfWriter, Transformation
from reportlab.lib import colors, textsplit
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph as ReportLabParagraph
from reportlab.platypus import Table, TableStyle, paragraph


IMAGE_LINE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
CAPTION = re.compile(r"图\s*(\d+)")
TABLE_CAPTION = re.compile(r"表\s*(\d+)\s+(.+)")
NOTE_MARK = re.compile(r"\[([a-d])\]")
TABLE_DIVIDER = re.compile(r":?-{3,}:?")
FRACTION = re.compile(r"\\frac\{([^{}]+)\}\{([^{}]+)\}")
COUNT_VARIABLE = re.compile(r"n_([A-Z])")
CHEMICAL_INLINE = re.compile(
    r"(?P<formula>(?<![A-Za-z0-9])(?:C24H35NO5|C22H33NO3|C22H33N|CHCl3|CH2|CH3)(?![A-Za-z0-9]))"
    r"|(?P<isotope>(?<![A-Za-z0-9])(?:13C|1H)(?=\s+NMR\b))"
    r"|(?P<count>n_[A-Z])"
    r"|(?P<shift>δ[CH])"
    r"|(?P<power>(?:cm|mol)⁻¹|sp³)"
    r"|(?P<note>\[[a-d]\])"
    r"|(?P<latin>[A-Za-z0-9Α-Ωα-ωÅ][A-Za-z0-9Α-Ωα-ωÅ_.,%′]*|[+×±−=–/°-])"
)


@dataclass
class Block:
    kind: str
    original: str
    number: int = 0
    file: Path | None = None
    rows: tuple = ()
    align: tuple = ()
    caption: str = ""
    note: str = ""
    vector: Path | None = None
    flow: object = None
    height: float = 0
    space_before: float = 0
    space_after: float = 0

    @property
    def extent(self):
        return self.space_before + self.height + self.space_after


def read_manuscript(source):
    chunks = re.split(r"\n[ \t]*\n", source.read_text(encoding="utf-8-sig").strip())
    blocks = []
    figure_numbers = []
    table_number = 0
    index = 0
    while index < len(chunks):
        chunk = chunks[index].strip()
        table_caption = TABLE_CAPTION.fullmatch(chunk)
        if table_caption:
            if index + 1 == len(chunks) or not chunks[index + 1].lstrip().startswith("|"):
                raise ValueError(f"Table caption is not followed by a table: {chunk}")
            index += 1
            chunk = chunks[index].strip()
        if chunk.startswith("|"):
            cells = tuple(tuple(cell.strip() for cell in row[1:-1].split("|")) for row in chunk.splitlines())
            if len(cells) < 3 or any(len(row) != len(cells[0]) for row in cells):
                raise ValueError(f"Malformed table {table_number + 1}")
            if not all(TABLE_DIVIDER.fullmatch(cell) for cell in cells[1]):
                raise ValueError(f"Missing Markdown delimiter in table {table_number + 1}")
            align = tuple(
                TA_CENTER if cell.startswith(":") and cell.endswith(":")
                else TA_RIGHT if cell.endswith(":") else TA_LEFT
                for cell in cells[1]
            )
            table_number += 1
            if table_caption and int(table_caption[1]) != table_number:
                raise ValueError(f"Expected table {table_number}")
            note = ""
            if index + 1 < len(chunks) and chunks[index + 1].lstrip().startswith("注　"):
                index += 1
                note = chunks[index].strip()
            blocks.append(Block("table", chunk, table_number, rows=(cells[0], *cells[2:]), align=align,
                                caption=table_caption[0] if table_caption else "", note=note))
        elif match := IMAGE_LINE.fullmatch(chunk):
            index += 1
            caption = chunks[index].strip() if index < len(chunks) else ""
            if not (label := CAPTION.match(caption)):
                raise ValueError(f"Missing figure caption after {match[2]}")
            number = int(label[1])
            figure_numbers.append(number)
            file = (source.parent / match[2]).resolve()
            if not file.is_relative_to(source.parent.resolve()):
                raise ValueError(f"Image is outside the manuscript folder: {match[2]}")
            vector = source.parent / "矢量嵌入" / f"{file.stem}.pdf"
            blocks.append(Block("figure", caption, number, file=file, vector=vector if vector.is_file() else None))
        elif chunk.startswith("$$") and chunk.endswith("$$") and "\n" not in chunk:
            blocks.append(Block("equation", chunk[2:-2].strip()))
        elif chunk.startswith("# ") and not blocks:
            blocks.append(Block("title", chunk[2:]))
        elif chunk.startswith("## ") and "\n" not in chunk:
            blocks.append(Block("section", chunk[3:]))
        elif chunk.startswith(("#", "!", "\x60", ">", "<")) or "\n" in chunk:
            raise ValueError(f"Unsupported Markdown block: {chunk[:75]!r}")
        else:
            blocks.append(Block("body", chunk))
        index += 1
    if not blocks or blocks[0].kind != "title":
        raise ValueError("The manuscript must start with a level-one title")
    if figure_numbers != list(range(1, len(figure_numbers) + 1)):
        raise ValueError("Figure labels must be in consecutive reading order")
    return blocks


def rich(text, latin="Times"):
    parts = []
    pos = 0
    for match in CHEMICAL_INLINE.finditer(text):
        parts.append(html.escape(text[pos:match.start()], quote=False))
        token = match[0]
        if match.lastgroup == "formula":
            token = re.sub(r"\d+", lambda digits: script(digits[0]), token)
        elif match.lastgroup == "isotope":
            token = script(token[:-1], raised=True) + token[-1]
        elif match.lastgroup == "count":
            token = '<font name="TimesItalic">n</font>' + script(token[-1])
        elif match.lastgroup == "shift":
            token = "δ" + script(token[-1])
        elif match.lastgroup == "power":
            token = token[:-2] + script("−1", raised=True) if token.endswith("⁻¹") else "sp" + script("3", raised=True)
        elif match.lastgroup == "note":
            token = script(token[1], raised=True)
        parts.append(f'<font name="{latin}">{token}</font>')
        pos = match.end()
    parts.append(html.escape(text[pos:], quote=False))
    return "".join(parts)


def script(mark, raised=False):
    if raised:
        return f'<super rise="38%" size="70%">{mark}</super>'
    return f'<sub rise="20%" size="72%">{mark}</sub>'


class Paragraph(ReportLabParagraph):
    """Reflow CJK lines that would otherwise compress spaces around Latin text."""

    def breakLinesCJK(self, widths):
        lines = super().breakLinesCJK(widths)
        if lines.kind != 1 or all(line.extraSpace >= -1e-8 for line in lines.lines):
            return lines
        # The CJK breaker can hang punctuation past the right edge. A smaller
        # wrap width reserves room for that glyph without applying negative word spacing.
        reserve = self.style.fontSize * 1.1
        lines = super().breakLinesCJK([width - reserve for width in widths])
        for line in lines.lines:
            line.extraSpace = max(0, line.extraSpace + reserve)
        return lines


class Equation:
    """Place text and stacked fractions on the same mathematical axis."""

    height = 34

    def __init__(self, line, size):
        self.size = size
        self.parts = []
        for index, value in enumerate(FRACTION.split(line)):
            if index % 3 == 0 and value:
                runs = self.runs(value)
                self.parts.append((runs, None, self.width_of(runs)))
            elif index % 3 == 1:
                numerator = self.runs(value)
                self.parts.append((numerator, [], 0))
            elif index % 3 == 2:
                numerator = self.parts[-1][0]
                denominator = self.runs(value)
                width = max(self.width_of(numerator), self.width_of(denominator)) + 7
                self.parts[-1] = (numerator, denominator, width)
        self.width = sum(part[2] for part in self.parts)

    def runs(self, value):
        runs = []
        cursor = 0
        for match in COUNT_VARIABLE.finditer(value):
            runs.append((value[cursor:match.start()], "Times", self.size, 0))
            runs.append(("n", "TimesItalic", self.size, 0))
            runs.append((match[1], "Times", self.size * 0.72, -self.size * 0.20))
            cursor = match.end()
        runs.append((value[cursor:], "Times", self.size, 0))
        return runs

    @staticmethod
    def width_of(runs):
        return sum(pdfmetrics.stringWidth(value, font, size) for value, font, size, _ in runs)

    def draw_runs(self, canvas, x, y, runs):
        text = canvas.beginText(x, y)
        for value, font, size, rise in runs:
            text.setFont(font, size)
            text.setRise(rise)
            text.textOut(value)
        canvas.drawText(text)

    def drawOn(self, canvas, x, y):
        canvas.saveState()
        canvas.setFillColor(colors.black)
        canvas.setStrokeColor(colors.black)
        canvas.setLineWidth(0.55)
        for upper, lower, width in self.parts:
            if lower is None:
                self.draw_runs(canvas, x, y + 15, upper)
            else:
                self.draw_runs(canvas, x + (width - self.width_of(upper)) / 2, y + 22, upper)
                canvas.line(x + 0.7, y + 17.5, x + width - 0.7, y + 17.5)
                self.draw_runs(canvas, x + (width - self.width_of(lower)) / 2, y + 5, lower)
            x += width
        canvas.restoreState()


def register_fonts(settings):
    font_dir = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    for name, (file, face) in settings["fonts"].items():
        path = font_dir / file
        if not path.is_file():
            raise FileNotFoundError(f"Font {name}: {path}")
        pdfmetrics.registerFont(TTFont(name, str(path), subfontIndex=face))
    punctuation = "，；：？！。、）》】〕〉”’"
    paragraph.ALL_CANNOT_START += punctuation
    textsplit.ALL_CANNOT_START += punctuation


class Layout:
    def __init__(self, settings):
        self.settings = settings
        self.width, self.height = A4
        page = settings["page"]
        self.margin = page["side_margin_pt"]
        self.top = page["text_top_pt"]
        self.bottom = page["text_bottom_pt"]
        self.footer_y = page.get("footer_pt", 29)
        self.depth = self.top - self.bottom
        self.span = self.width - 2 * self.margin
        self.ink = colors.HexColor(settings["colors"]["ink"])
        self.rule = colors.HexColor(settings["colors"]["rule"])
        self.caption_ink = colors.HexColor(settings["colors"].get("caption", settings["colors"]["ink"]))
        self.table_rule = colors.HexColor(settings["colors"].get("table_rule", settings["colors"]["rule"]))
        self.table_head = colors.HexColor(settings["colors"]["table_head"])
        self.opening = settings.get("opening")
        self.opening_height = self.top - self.opening["title_top_pt"] if self.opening else 0
        sizes = settings["type"]
        body_size = sizes["body_pt"]
        self.styles = {}
        style_options = dict(
            fontName="Song", textColor=self.ink, wordWrap="CJK",
            allowOrphans=0, allowWidows=0,
        )
        self.styles["body"] = ParagraphStyle(
            "Body", **style_options, fontSize=body_size,
            leading=sizes["body_leading_pt"], alignment=TA_JUSTIFY,
            firstLineIndent=2 * body_size,
        )
        self.styles["caption"] = ParagraphStyle(
            "Caption", **style_options, fontSize=sizes["caption_pt"],
            leading=sizes["caption_leading_pt"], alignment=TA_LEFT,
        )
        self.styles["caption"].textColor = self.caption_ink
        self.styles["caption_short"] = ParagraphStyle(
            "CaptionCentered", parent=self.styles["caption"], alignment=TA_CENTER,
        )
        self.styles["cell"] = ParagraphStyle(
            "Cell", **style_options, fontSize=sizes["table_pt"],
            leading=sizes["table_leading_pt"],
        )
        self.styles["header"] = ParagraphStyle(
            "TableHeader", parent=self.styles["cell"], fontName="Hei",
        )
        self.styles["table_caption"] = ParagraphStyle(
            "TableCaption", parent=self.styles["caption"], fontName="Hei", alignment=TA_CENTER,
        )
        self.styles["table_note"] = ParagraphStyle(
            "TableNote", parent=self.styles["caption"], fontSize=9, leading=12,
        )
        self.styles["title"] = ParagraphStyle(
            "Title", parent=self.styles["body"], fontName="Hei",
            fontSize=sizes["title_pt"], leading=sizes.get("title_leading_pt", 31),
            firstLineIndent=0, alignment=TA_CENTER,
        )
        self.styles["section"] = ParagraphStyle(
            "Section", parent=self.styles["title"], textColor=self.rule,
            fontSize=sizes["section_pt"], leading=sizes["section_leading_pt"], alignment=TA_LEFT,
        )
        if self.opening:
            self.styles["abstract"] = ParagraphStyle(
                "Abstract", parent=self.styles["body"],
                fontSize=self.opening["abstract_pt"],
                leading=self.opening["abstract_leading_pt"],
                leftIndent=self.opening["abstract_inset_pt"],
                rightIndent=self.opening["abstract_inset_pt"],
            )

    def labeled_paragraph(self, label, body):
        base = self.styles["abstract"]
        label_width = pdfmetrics.stringWidth(label, "Song", base.fontSize)
        style = ParagraphStyle(
            label, parent=base, firstLineIndent=3 * base.fontSize + label_width,
        )
        flow = Paragraph(rich(body), style)
        return flow, flow.wrap(self.span, self.depth)[1]

    def prepare(self, blocks):
        if self.opening and (len(blocks) < 2 or blocks[1].kind != "body"):
            raise ValueError("The opening style requires a paragraph directly after the title")
        for index, block in enumerate(blocks):
            if block.kind == "figure":
                label = CAPTION.match(block.original)
                label_end = label.end()
                markup = (
                    f'<font name="Hei">{rich(block.original[:label_end], "TimesBold")}</font>'
                    + "&nbsp;" + rich(block.original[label_end:].lstrip())
                )
                with Image.open(block.file) as image:
                    original_width, original_height = image.size
                figure_options = self.settings["figures"]
                max_height = figure_options["height_limit_overrides_pt"].get(
                    str(block.number), figure_options["default_height_limit_pt"]
                )
                max_width = min(self.span, figure_options["width_overrides_pt"].get(str(block.number), self.span))
                scale = min(max_width / original_width, max_height / original_height)
                image_width, image_height = original_width * scale, original_height * scale
                caption = Paragraph(markup, self.styles["caption"])
                caption_height = caption.wrap(image_width, self.depth)[1]
                if caption_height <= self.styles["caption"].leading:
                    caption = Paragraph(markup, self.styles["caption_short"])
                    caption_height = caption.wrap(image_width, self.depth)[1]
                block.flow = (caption, caption_height, image_width, image_height)
                block.height = image_height + 6 + caption_height
                block.space_before, block.space_after = 6, 10
            elif block.kind == "table":
                table = self.make_table(block)
                caption = Paragraph(rich(block.caption), self.styles["table_caption"]) if block.caption else None
                note = Paragraph(rich(block.note), self.styles["table_note"]) if block.note else None
                block.flow = (
                    (caption, caption.wrap(self.span, self.depth)[1] + 3) if caption else (None, 0),
                    (table, table.wrap(self.span, self.depth)[1]),
                    (note, note.wrap(self.span, self.depth)[1] + 3) if note else (None, 0),
                )
                block.height = sum(height for _, height in block.flow)
                block.space_before, block.space_after = 5, 9
            elif block.kind == "equation":
                block.flow = Equation(block.original, self.styles["body"].fontSize + 0.7)
                if block.flow.width > self.span:
                    raise ValueError(f"Equation exceeds the text width: {block.original!r}")
                block.height = block.flow.height
                block.space_before, block.space_after = 3, 4
            else:
                if index == 1 and self.opening:
                    abstract = self.labeled_paragraph(self.opening["abstract_label"], block.original)
                    keywords = self.labeled_paragraph(self.opening["keywords_label"], self.opening["keywords"])
                    block.flow = (abstract, keywords)
                    block.height = abstract[1] + keywords[1]
                else:
                    latin = "Arial" if block.kind in ("title", "section") else "Times"
                    block.flow = Paragraph(rich(block.original, latin), self.styles[block.kind])
                    block.height = block.flow.wrap(self.span, self.depth)[1]
                if block.kind == "title":
                    block.space_before = 0 if self.opening else 8
                    block.space_after = self.opening["title_after_pt"] if self.opening else 16
                elif block.kind == "section":
                    block.space_before, block.space_after = 10, 6
                else:
                    block.space_after = self.settings["type"]["body_after_pt"]
            if block.extent > self.depth:
                raise ValueError(f"Block too tall for a page: {block.kind} {block.number} {block.original[:40]}")

    def make_table(self, block):
        options = self.settings["tables"]
        profiles = options["column_weights"]
        weights = profiles[block.number - 1] if block.number <= len(profiles) else [1] * len(block.rows[0])
        if len(weights) != len(block.rows[0]) or min(weights) <= 0:
            raise ValueError(f"Table {block.number} width profile does not match its columns")
        col_widths = [self.span * weight / sum(weights) for weight in weights]
        long_table = len(block.rows) - 1 >= options["long_table_min_rows"]
        prepared = []
        for row_index, row in enumerate(block.rows):
            key = "header" if row_index == 0 else "cell"
            latin = "TimesBold" if row_index == 0 else "Times"
            base = self.styles[key]
            leading = options["long_table_leading_pt"] if long_table else base.leading
            prepared.append([
                Paragraph(rich(cell, latin), ParagraphStyle(
                    f"{key}-{column_index}", parent=base, leading=leading,
                    alignment=block.align[column_index],
                ))
                for column_index, cell in enumerate(row)
            ])
        row_padding = options["long_table_row_padding_pt"] if long_table else options["body_row_padding_pt"]
        return Table(prepared, colWidths=col_widths, style=TableStyle([
            ("LEFTPADDING", (0, 0), (-1, -1), 6.0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6.0),
            ("TOPPADDING", (0, 1), (-1, -1), row_padding),
            ("BOTTOMPADDING", (0, 1), (-1, -1), row_padding),
            ("BOTTOMPADDING", (0, -1), (-1, -1), max(row_padding, 3.5)),
            ("TOPPADDING", (0, 0), (-1, 0), 4.2),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 4.2),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("BACKGROUND", (0, 0), (-1, 0), self.table_head),
            ("LINEABOVE", (0, 0), (-1, 0), 0.8, self.table_rule),
            ("LINEBELOW", (0, 0), (-1, 0), 0.45, self.table_rule),
            ("LINEBELOW", (0, -1), (-1, -1), 0.8, self.table_rule),
        ]))

    def page_plan(self, blocks):
        """Choose page breaks with space for complete figures, tables, and body paragraphs."""
        count = len(blocks)
        costs = [float("inf")] * count + [0]
        breaks = [None] * count
        for start in range(count - 1, -1, -1):
            used = self.opening_height if start == 0 else 0
            for end in range(start, count):
                block = blocks[end]
                used += block.extent
                if used > self.depth:
                    break
                if block.kind in ("title", "section", "equation") or (
                    end + 1 < count and blocks[end + 1].kind == "equation"
                ):
                    continue
                remaining = self.depth - used
                slack_cost = remaining ** 2 / 1400 * (0.50 if end == count - 1 else 1)
                cost = 110 + slack_cost + costs[end + 1]
                if cost < costs[start]:
                    costs[start] = cost
                    breaks[start] = end + 1
        if breaks[0] is None:
            raise ValueError("Could not find valid page breaks with these dimensions")
        pages = []
        start = 0
        while start < count:
            end = breaks[start]
            pages.append(blocks[start:end])
            start = end
        return pages

    def draw_opening(self, canvas):
        front = self.opening
        right = self.width - self.margin
        rule_y = 760.7
        canvas.setFillColor(self.rule)
        canvas.setFont("Xingkai", front["masthead_pt"])
        canvas.drawString(self.margin, 771.0, front["masthead"])
        canvas.setFillColor(self.caption_ink)
        canvas.setFont("Times", 9)
        canvas.drawString(self.margin, 746.3, front["masthead_english"])
        canvas.drawRightString(right, 746.3, front["article_type_english"])
        canvas.setFillColor(colors.HexColor(self.settings["colors"]["course"]))
        canvas.setFont("Song", 9)
        canvas.drawRightString(right - 82, 773.4, front["course"])
        canvas.setStrokeColor(self.rule)
        canvas.setLineWidth(0.65)
        canvas.line(self.margin, rule_y, right, rule_y)
        canvas.setFillColor(self.rule)
        canvas.setFont("Hei", front["article_type_pt"])
        canvas.drawRightString(right, 772.4, front["article_type"])

    def draw_author(self, canvas, title_height):
        front = self.opening
        offset = title_height - self.styles["title"].leading
        canvas.setFillColor(self.ink)
        canvas.setFont("Fang", front["author_pt"])
        canvas.drawCentredString(self.width / 2, front["author_baseline_pt"] - offset, front["author"])
        size = front["affiliation_pt"]
        style = ParagraphStyle(
            "Affiliation", parent=self.styles["abstract"],
            fontSize=size, leading=14, firstLineIndent=0, alignment=TA_CENTER,
        )
        text = rich(front["affiliation"]).replace("   ", "&nbsp;" * 5)
        flow = Paragraph(text, style)
        height = flow.wrap(self.span, self.depth)[1]
        flow.drawOn(canvas, self.margin, front["affiliation_baseline_pt"] + size - height - offset)

    def draw_running_header(self, canvas, number):
        front = self.opening
        english = number % 2 == 1
        right = self.width - self.margin
        baseline = 776.6
        rule_y = 772.4
        canvas.setFillColor(self.rule)
        canvas.setFont("Times" if english else "Song", 9.4)
        canvas.drawString(self.margin, baseline, front["masthead_english" if english else "masthead"])
        canvas.setStrokeColor(self.rule)
        canvas.setLineWidth(0.45)
        canvas.line(self.margin, rule_y, right, rule_y)
        canvas.setFont("Times" if english else "Hei", 8.7)
        canvas.drawRightString(right, baseline, front["article_type_english" if english else "article_type"])

    def draw_labeled(self, canvas, label, prepared, top):
        flow, height = prepared
        style = self.styles["abstract"]
        x = self.margin + style.leftIndent + 2 * style.fontSize
        canvas.saveState()
        canvas.setFillColor(self.ink)
        canvas.setStrokeColor(self.ink)
        canvas.setLineWidth(0.22)
        text = canvas.beginText(x, top - style.fontSize)
        text.setFont("Song", style.fontSize)
        text.setTextRenderMode(2)
        text.textOut(label)
        canvas.drawText(text)
        canvas.restoreState()
        flow.drawOn(canvas, self.margin, top - height)

    def render(self, output, title, pages):
        canvas = Canvas(str(output), pagesize=A4, pageCompression=1, invariant=1)
        canvas.setTitle(title)
        rendered = []
        inventory = []
        for number, blocks in enumerate(pages, 1):
            y = self.top
            if number == 1 and self.opening:
                self.draw_opening(canvas)
                y -= self.opening_height
            elif self.opening:
                self.draw_running_header(canvas, number)
            page_blocks = []
            for index, block in enumerate(blocks):
                y -= block.space_before
                if block.kind == "section":
                    bookmark = f"section-{len(rendered)}"
                    canvas.bookmarkHorizontalAbsolute(bookmark, y + 4)
                    canvas.addOutlineEntry(block.original, bookmark)
                if block.kind == "figure":
                    caption, caption_height, image_width, image_height = block.flow
                    x = (self.width - image_width) / 2
                    bottom = y - image_height
                    if not block.vector:
                        canvas.drawImage(str(block.file), x, bottom, image_width, image_height, mask="auto")
                    caption.drawOn(canvas, x, bottom - 6 - caption_height)
                    page_blocks.append({"figure": block.number, "left_pt": round(x, 2),
                                        "bottom_pt": round(bottom, 2), "height_pt": round(image_height, 2),
                                        "width_pt": round(image_width, 2), "caption_width_pt": round(image_width, 2),
                                        "asset": "vector_pdf" if block.vector else "image"})
                elif block.kind == "equation":
                    block.flow.drawOn(canvas, (self.width - block.flow.width) / 2, y - block.height)
                elif block.kind == "table":
                    (caption, caption_depth), (table, table_depth), (note, _) = block.flow
                    if caption:
                        caption.drawOn(canvas, self.margin, y - caption_depth + 3)
                    table.drawOn(canvas, self.margin, y - caption_depth - table_depth)
                    if note:
                        note.drawOn(canvas, self.margin, y - block.height)
                    page_blocks.append({"table": block.number, "body_rows": len(block.rows) - 1,
                                        "left_pt": round(self.margin, 2), "width_pt": round(self.span, 2)})
                elif number == 1 and index == 1 and self.opening:
                    abstract, keywords = block.flow
                    self.draw_labeled(canvas, self.opening["abstract_label"], abstract, y)
                    self.draw_labeled(canvas, self.opening["keywords_label"], keywords, y - abstract[1])
                else:
                    block.flow.drawOn(canvas, self.margin, y - block.height)
                    if block.kind == "title" and self.opening:
                        self.draw_author(canvas, block.height)
                rendered.append(block)
                y -= block.height + block.space_after
            canvas.setFillColor(self.ink)
            right = self.width - self.margin
            if self.opening and self.opening.get("footer"):
                canvas.setFont("Song", 8)
                if number % 2:
                    canvas.drawRightString(right - 21, self.footer_y, self.opening["footer"])
                else:
                    canvas.drawString(self.margin + 25, self.footer_y, self.opening["footer"])
            canvas.setFont("Times", 9.5)
            if number % 2:
                canvas.drawRightString(right, self.footer_y, str(number))
            else:
                canvas.drawString(self.margin, self.footer_y, str(number))
            inventory.append({"page": number, "content_depth_pt": round(self.top - y, 2), "items": page_blocks})
            canvas.showPage()
        canvas.save()
        return rendered, inventory


def digest(file):
    checksum = hashlib.sha256()
    with file.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(chunk)
    return checksum.hexdigest()


def fingerprint(block):
    return block.kind, block.number, block.original, block.file, block.rows, block.caption, block.note, block.vector


def compact(text):
    text = COUNT_VARIABLE.sub(r"n\1", text)
    text = NOTE_MARK.sub(r"\1", text)
    return re.sub(r"\s", "", text.translate(str.maketrans({"⁻": "−", "¹": "1", "³": "3"})))


def audit(source, settings_file, blocks, rendered, inventory, pdf, opening):
    if list(map(fingerprint, blocks)) != list(map(fingerprint, rendered)):
        raise ValueError("The rendered block order or content differs from the source")
    page_text = []
    reader = PdfReader(pdf)
    footer = compact(opening.get("footer", "")) if opening else ""
    front_keys = ("masthead", "masthead_english", "article_type_english", "course", "article_type")
    for number, page in enumerate(reader.pages, 1):
        furniture = footer + str(number)
        text = compact(page.extract_text())
        if not text.endswith(furniture):
            raise ValueError(f"Could not verify page furniture on page {number}")
        if number == 1 and opening:
            labels = "".join(compact(opening[key]) for key in front_keys)
            title = compact(blocks[0].original)
            abstract = compact(blocks[1].original)
            author = compact(opening["author"] + opening["affiliation"])
            keywords = compact(opening["keywords_label"] + opening["keywords"])
            prefix = labels + title + author + compact(opening["abstract_label"]) + abstract + keywords
            if not text.startswith(prefix):
                at = next((i for i, (a, b) in enumerate(zip(prefix, text)) if a != b),
                          min(len(prefix), len(text)))
                raise ValueError(f"Opening text differs at character {at}: "
                                 f"expected {prefix[at:at + 30]!r}, extracted {text[at:at + 30]!r}")
            text = title + abstract + text[len(prefix):]
        elif opening:
            english = number % 2 == 1
            label_keys = ("masthead_english", "article_type_english") if english else ("masthead", "article_type")
            prefix = "".join(compact(opening[key]) for key in label_keys)
            if not text.startswith(prefix):
                raise ValueError(f"Could not verify the running header on page {number}")
            text = text[len(prefix):]
        page_text.append(text[:-len(furniture)])
    source_text = "".join(
        compact(block.caption + "".join(cell for row in block.rows for cell in row) + block.note)
        if block.kind == "table"
        else compact(FRACTION.sub(r"\1\2", block.original)) if block.kind == "equation"
        else compact(block.original)
        for block in blocks
    )
    actual = "".join(page_text)
    if source_text != actual:
        offset = next((i for i, pair in enumerate(zip(source_text, actual)) if pair[0] != pair[1]),
                      min(len(source_text), len(actual)))
        raise ValueError(f"PDF text differs at character {offset}: "
                         f"expected {source_text[offset:offset + 50]!r}, extracted {actual[offset:offset + 50]!r}")
    figures = [block for block in blocks if block.kind == "figure"]
    tables = [block for block in blocks if block.kind == "table"]
    image_count = sum(len(page.images) for page in reader.pages)
    raster_count = sum(block.vector is None for block in figures)
    if image_count != raster_count:
        raise ValueError(f"Expected {raster_count} raster images, found {image_count} in the base PDF")
    return {
        "source": source.name,
        "source_sha256": digest(source),
        "style_sha256": digest(settings_file),
        "pages": len(reader.pages),
        "visible_text_check": "Exact character match on the composed manuscript before embedding vector artwork.",
        "opening_labels": {key: opening[key] for key in (*front_keys, "author", "affiliation",
                           "abstract_label", "keywords_label", "keywords")} if opening else {},
        "content_characters_without_whitespace": len(source_text),
        "sections": sum(block.kind == "section" for block in blocks),
        "tables": len(tables),
        "table_body_rows": sum(len(block.rows) - 1 for block in tables),
        "figures": len(figures),
        "vector_figures": {str(block.number): digest(block.vector) for block in figures if block.vector},
        "image_sha256": {str(block.file.relative_to(source.parent)): digest(block.file) for block in figures},
        "page_layout": inventory,
    }


def embed_vectors(base, destination, blocks, inventory):
    sources = {block.number: block.vector for block in blocks if block.vector}
    if not sources:
        base.rename(destination)
        return
    with PdfWriter() as writer:
        writer.clone_document_from_reader(PdfReader(base))
        for entry, page in zip(inventory, writer.pages, strict=True):
            for item in entry["items"]:
                path = sources.get(item.get("figure"))
                if path is None:
                    continue
                source = PdfReader(path)
                if len(source.pages) != 1:
                    raise ValueError(f"Expected a single-page vector asset: {path}")
                art = source.pages[0]
                width, height = float(art.cropbox.width), float(art.cropbox.height)
                scale_x = item["width_pt"] / width
                scale_y = item["height_pt"] / height
                if abs(scale_x / scale_y - 1) > 0.015:
                    raise ValueError(f"Figure and vector aspect ratios differ: {path}")
                scale = min(scale_x, scale_y)
                x = item["left_pt"] + (item["width_pt"] - width * scale) / 2
                y = item["bottom_pt"] + (item["height_pt"] - height * scale) / 2
                transform = Transformation().translate(-float(art.cropbox.left), -float(art.cropbox.bottom))
                page.merge_transformed_page(art, transform.scale(scale).translate(x, y))
        with destination.open("xb") as stream:
            writer.write(stream)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--style", type=Path, default=Path(__file__).with_name("journal_style.json"))
    args = parser.parse_args()
    source, output = args.source.resolve(), args.output.resolve()
    record = output.with_suffix(".layout.json")
    if output.exists() or record.exists():
        parser.error("Output already exists. Choose a fresh version or a different output path.")
    output.parent.mkdir(parents=True, exist_ok=True)
    settings = json.loads(args.style.read_text(encoding="utf-8-sig"))
    register_fonts(settings)
    blocks = read_manuscript(source)
    layout = Layout(settings)
    layout.prepare(blocks)
    pages = layout.page_plan(blocks)
    with TemporaryDirectory(prefix="nmr-layout-", dir=output.parent) as staging:
        staged = Path(staging) / "manuscript.pdf"
        assembled = Path(staging) / "assembled.pdf"
        drawn, inventory = layout.render(staged, blocks[0].original, pages)
        report = audit(source, args.style, blocks, drawn, inventory, staged, layout.opening)
        embed_vectors(staged, assembled, blocks, inventory)
        with record.open("x", encoding="utf-8") as stream:
            json.dump(report, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
        assembled.rename(output)
    print(f"{report['pages']} pages, {report['figures']} figures, {report['tables']} tables, "
          f"{report['content_characters_without_whitespace']} text characters verified")


if __name__ == "__main__":
    main()
