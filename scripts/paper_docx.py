"""Build the review drafts. Requires python-docx, bibtexparser (v2),
latex2mathml and Office MML2OMML.XSL (override with MML2OMML_XSL)."""
import argparse
import os
import re
from functools import lru_cache
from pathlib import Path

from latex2mathml.converter import convert
from lxml import etree

import bibtexparser
from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION_START
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
ART = ROOT / "results/PAPER_1228"
MAIN = (
    "fig1_framework", "fig2_plume_S4r", "fig_hotcore", "fig3_attribution_S4W",
    "fig4_liquid_fields_S4r", "fig5_spatter_height_S4r", "fig6_composite_S4r",
)
SHEETS = ("plume_sheet", "plume_sheet_S3W", "plume_sheet_S4r",
          "plume_sheet_S4W", "plume_sheet_S5", "plume_sheet_S5r")
SUPPLEMENT = ("SI_METHODS", "SI_COMPARISONS", "SI_COPPER_DATA", "SI_PARAMETERS", "SI_SOFTWARE")
JOURNAL_ABBREVIATIONS = {
    "Laser & Photonics Reviews": "Laser Photonics Rev.",
    "Optics Letters": "Opt. Lett.",
    "Computer Physics Communications": "Comput. Phys. Commun.",
    "Journal of Applied Physics": "J. Appl. Phys.",
    "Journal of Physics D: Applied Physics": "J. Phys. D: Appl. Phys.",
    "Applied Physics A": "Appl. Phys. A",
    "Applied Surface Science": "Appl. Surf. Sci.",
    "The Journal of Physical Chemistry B": "J. Phys. Chem. B",
    "Mathematica Montisnigri": "Math. Montisnigri",
    "Optics Express": "Opt. Express",
    "The European Physical Journal D": "Eur. Phys. J. D",
    "AIAA Journal": "AIAA J.",
    "International Journal of Thermophysics": "Int. J. Thermophys.",
    "Monthly Notices of the Royal Astronomical Society": "Mon. Not. R. Astron. Soc.",
    "The Astrophysical Journal Supplement Series": "Astrophys. J. Suppl. Ser.",
}
KEY = r"\[@([\w-]+)\]"
INLINE = re.compile(
    r"\$[^$]+\$|πw|T꜀|(?<!\w)(?:[EwLxTGMRhrzω]|[αδκχℓτνρε])(?=[^\w]|$)|"
    rf"(?:{KEY}\s*)+|\*\*[^*]+\*\*|(?<!\w)\*[^*]+\*|\x60[^\x60]+\x60|"
    r"\[[^\[\]\n]+\](?:\([^)]+\))?|REF NEEDED|σ[xz]|[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+"
)
PLACEHOLDER = re.compile(
    r"\[(?:Authors|Affiliations|REF NEEDED[^\]]*|Persistent identifier[^\]]*|"
    r"Funding sources[^\]]*|Acknowledgments\.|Permission[^\]]*|Confirm permission[^\]]*)\]"
)
FIGURE = re.compile(r"\b(?:Figure|Fig\.)\s+([1-7])(?!\d)", re.I)
SUPERSCRIPT = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789−")


def element(tag, **attrs):
    el = OxmlElement(f"w:{tag}")
    for k, value in attrs.items():
        el.set(qn(f"w:{k}"), str(value))
    return el


def read(name):
    return (DOCS / name).read_text(encoding="utf-8-sig")


def blocks(source):
    """Keep paragraph boundaries, display equations, and Markdown tables."""
    lines = re.sub(r"<!--.*?-->", "", source, flags=re.S).splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        i += 1
        if not line:
            continue
        if line == "$$":
            start = i
            while lines[i].strip() != "$$":
                i += 1
            yield "equation", "\n".join(lines[start:i])
            i += 1
        elif line.startswith("|"):
            rows = [line]
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip())
                i += 1
            yield "table", [[cell.strip() for cell in row.strip("|").split("|")]
                            for j, row in enumerate(rows) if j != 1]
        elif match := re.match(r"^(#{1,6})\s+(.*)", line):
            yield f"h{len(match[1])}", match[2]
        else:
            parts = [line]
            while i < len(lines) and lines[i].strip() and not re.match(r"^(?:#|\||\$\$|- |\d+\. )", lines[i]):
                parts.append(lines[i].strip())
                i += 1
            yield "p", " ".join(parts)


@lru_cache(maxsize=1)
def math_transform():
    path = os.environ.get("MML2OMML_XSL", r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL")
    return etree.XSLT(etree.parse(path))


def equation_runs(paragraph, tex):
    """Embed editable Office Math, including stacked fractions and radicals."""
    # Office drops MathML mspace nodes. Separate adjacent relations explicitly.
    if r"\qquad" in tex:
        for i, part in enumerate(tex.split(r"\qquad")):
            if i:
                paragraph.add_run("\u2003\u2003")
            equation_runs(paragraph, part)
        return
    mathml = etree.fromstring(convert(tex.strip()))
    omml = math_transform()(mathml).getroot()
    if omml.tag != qn("m:oMath"):
        raise ValueError(f"Failed to convert {tex}")
    if any(not len(n.find(qn("m:e"))) for n in omml.iter(qn("m:nary"))):
        raise ValueError(f"Group the summand in braces: {tex}")
    paragraph._p.append(omml)


def bib_text(text):
    return text.replace("{", "").replace("}", "").replace(r"\&", "&").replace("--", "–")


def author_names(text):
    names = []
    for name in text.split(" and "):
        if "," not in name:
            names.append(bib_text(name))
            continue
        surname, given = name.split(",", 1)
        initials = " ".join("-".join(f"{n[0]}." for n in word.split("-") if n)
                            for word in given.split())
        names.append(f"{initials} {bib_text(surname)}")
    if len(names) < 2:
        return "".join(names)
    return (", ".join(names[:-1]) + (", and " if len(names) > 2 else " and ") + names[-1])


class Draft:
    def __init__(self, bib, date, supplement=False):
        self.supplement = supplement
        self.doc = Document()
        self.bib = bib
        self.cited = {}
        self.landscape = False
        self.set_geometry(self.doc.sections[0])
        props = self.doc.core_properties
        props.author = ""
        props.last_modified_by = ""
        props.comments = ""
        self.doc.settings.element.append(element("doNotAutoHyphenate"))
        for style in self.doc.styles:
            if style.type in (WD_STYLE_TYPE.PARAGRAPH, WD_STYLE_TYPE.CHARACTER):
                style.font.name = "Times New Roman"
                style.font.color.rgb = RGBColor(0, 0, 0)
                style.font.size = Pt(10 if supplement else 11)
                fonts = style.element.get_or_add_rPr().rFonts
                for attr in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
                    fonts.attrib.pop(qn("w:" + attr), None)
        normal = self.doc.styles["Normal"].paragraph_format
        normal.line_spacing = 1.04 if supplement else 1.33
        normal.space_after = Pt(4 if supplement else 6)
        normal.widow_control = True
        for name, size in (("Title", 18), ("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 11)):
            style = self.doc.styles[name]
            style.font.size = Pt(size)
            style.font.bold = True
            style.paragraph_format.keep_with_next = True
            style.paragraph_format.space_before = Pt(8)
            style.paragraph_format.space_after = Pt(5)
            style.paragraph_format.line_spacing = 1.05
        title = self.doc.styles["Title"].paragraph_format
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        title.line_spacing = 1.15
        cap = self.doc.styles["Caption"]
        cap.font.size = Pt(9.5)
        cap.font.italic = False
        cap.paragraph_format.line_spacing = 1.12
        cap.paragraph_format.space_before = Pt(4)
        header = self.doc.sections[0].header.paragraphs[0]
        header.add_run(f"Draft, {date}")
        footer = self.doc.sections[0].footer.paragraphs[0]
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        footer._p.append(element("fldSimple", instr="PAGE"))

    def set_geometry(self, section):
        section.orientation = WD_ORIENT.LANDSCAPE if self.landscape else WD_ORIENT.PORTRAIT
        width, height = (29.7, 21) if self.landscape else (21, 29.7)
        section.page_width = Cm(width)
        section.page_height = Cm(height)
        section.left_margin = section.right_margin = Cm(2 if self.supplement else 2.5)
        section.top_margin = section.bottom_margin = Cm(2 if self.supplement else 2.5)
        section.header_distance = section.footer_distance = Cm(1.25)
        if self.supplement:
            return
        num = section._sectPr.find(qn("w:lnNumType"))
        if num is None:
            section._sectPr.insert_element_before(
                element("lnNumType", countBy=1, start=1, restart="continuous", distance=180),
                "w:pgNumType", "w:cols", "w:formProt", "w:vAlign", "w:docGrid",
            )

    def orient(self, landscape):
        if self.landscape != landscape:
            self.landscape = landscape
            section = self.doc.add_section(WD_SECTION_START.NEW_PAGE)
            self.set_geometry(section)
            if landscape:
                section._sectPr.insert_element_before(element("vAlign", val="center"), "w:docGrid")
            else:
                align = section._sectPr.find(qn("w:vAlign"))
                if align is not None:
                    section._sectPr.remove(align)

    def inline(self, p, text, bold=False, italic=False):
        def run(value, **formatting):
            out = p.add_run(value)
            out.bold = bold
            out.italic = italic
            for attr, state in formatting.items():
                setattr(out.font, attr, state)

        pos = 0
        for m in INLINE.finditer(text):
            run(text[pos:m.start()])
            value = m[0]
            if value.startswith("[@"):
                ns = []
                for key in re.findall(KEY, value):
                    if key not in self.bib:
                        raise KeyError(f"Missing citation {key}")
                    number = self.cited.setdefault(key, len(self.cited) + 1)
                    if number not in ns:
                        ns.append(number)
                run("[" + ", ".join(map(str, sorted(ns))) + "]" + value[len(value.rstrip()):])
            elif value.startswith("**"):
                self.inline(p, value[2:-2], bold=True, italic=italic)
            elif value.startswith("*"):
                self.inline(p, value[1:-1], bold=bold, italic=True)
            elif value.startswith("`"):
                run(value[1:-1])
            elif value.startswith("$"):
                equation_runs(p, value[1:-1])
            elif value in ("σx", "σz", "T꜀"):
                run(value[0], italic=True)
                run(value[1].replace("꜀", "c"), subscript=True, italic=value[0] == "σ")
            elif value.translate(SUPERSCRIPT) != value:
                run(value.translate(SUPERSCRIPT), superscript=True)
            elif PLACEHOLDER.fullmatch(value) or value == "REF NEEDED":
                run(value, highlight_color=WD_COLOR_INDEX.YELLOW)
            elif len(value) == 1 or value == "πw":
                run(value, italic=True)
            else:
                run(value)
            pos = m.end()
        run(text[pos:])

    def paragraph(self, text, style=None):
        p = self.doc.add_paragraph(style=style)
        self.inline(p, text, bold=style == "Title" or bool(style and style.startswith("Heading")))
        return p

    def figure(self, name, captions, label):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fmt = p.paragraph_format
        fmt.line_spacing = 1
        fmt.space_before = Pt(0)
        fmt.space_after = Pt(0)
        fmt.keep_with_next = True
        width = 23.8 if self.landscape else (14.25 if label == "Figure 5" else 16)
        pic = p.add_run().add_picture(str(ART / (name + ".png")), width=Cm(width))
        pic._inline.docPr.set("name", label)
        pic._inline.docPr.set("descr", label)
        pic._inline.graphic.graphicData.pic.nvPicPr.cNvPr.set("name", label)
        for i, cap in enumerate(captions):
            fmt = self.paragraph(cap, "Caption").paragraph_format
            fmt.keep_together = True
            fmt.keep_with_next = i < len(captions) - 1

    def table(self, rows):
        headers = rows[0]
        n = len(headers)
        if any(len(row) != n for row in rows):
            raise ValueError(f"Ragged table: {headers}")
        table = self.doc.add_table(rows=0, cols=n)
        table.style = "Table Grid"
        table.autofit = False
        width = 17 if self.supplement else 16
        # Allocate space by column meaning rather than the length of TeX strings.
        layouts = {
            "Target history": (3, 4.7, 3, 3.7, 1.6),
            "Item": (3.6, 13.4),
            "Difference (limit)": (4.2, 3, 3, 3.4, 3.4),
            "Intervals (ns)": (4, 1.4, 2.1, 1.8, 2, 2.5, 3.2),
            "Exchange interval": (3.6, 2.4, 2.8, 3.3, 2, 2.9),
            "Droplets": (3.3, 2.1, 1.6, 1.6, 1.8, 1.8, 1.6, 1.6, 1.6),
            "σz": (3.3, 1.4, 1.4, 2, 2, 1, 2, 1.7, 2.2),
            "Incident": (3.3, 2, 1.6, 1.7, 2, 1.8, 2, 2.6),
            "Copper": (3.3, 2.4, 3.3, 3, 2.6, 2.4),
            "Phase explosion": (3.1, 2.2, 2.5, 2.7, 2, 2.4, 2.1),
            "Ratio": (1.4, 2.7, 1.5, 1.8, 1.9, 2, 2, 1.8, 1.9),
            "Marker": (3.5, 1.6, 2.4, 1.9, 1.9, 1.9, 1.9, 1.9),
            "t₁ (ns)": (2.5, 1.65, 1.65, 1.25, 1.25, 1.25, 1.25, 1.48, 1.49, 1.5, 1.4),
            "Main": (6.2, 2.2, 2.4, 3, 3.2),
            "Symbol": (4.1, 1.6, 3.6, 2, 4.3, 1.4),
            "Component": (5, 4.5, 7.5),
        }
        weights = layouts.get(headers[0], layouts.get(headers[1], (1,) * n))
        if len(weights) != n:
            raise ValueError(headers)
        props = table._tbl.tblPr
        margins = element("tblCellMar")
        for side in ("left", "right"):
            margins.append(element(side, w=55, type="dxa"))
        props.append(margins)
        borders = element("tblBorders")
        for side in ("top", "bottom", "insideH", "left", "right", "insideV"):
            rule = "single" if side in ("top", "bottom", "insideH") else "nil"
            borders.append(element(side, val=rule, sz=4, color="A9B8C2"))
        props.append(borders)
        size = 9.5 if n < 7 else 9
        padding = 1.8 if n < 7 else 1.45
        if n == 11:
            padding = 2.6
        elif len(rows) == 16:
            padding = 2.4
        widths = [Cm(width * w / sum(weights)) for w in weights]
        for col, cw in zip(table.columns, widths):
            col.width = cw
        for i, values in enumerate(rows):
            row = table.add_row()
            pr = row._tr.get_or_add_trPr()
            pr.append(element("cantSplit"))
            if i == 0:
                pr.append(element("tblHeader"))
            for cell, value, cw in zip(row.cells, values, widths):
                cell.width = cw
                cell.vertical_alignment = 1
                if not i or i % 2 == 0:
                    cell._tc.get_or_add_tcPr().append(element("shd", fill="DAE5EC" if not i else "F3F6F8"))
                p = cell.paragraphs[0]
                fmt = p.paragraph_format
                fmt.line_spacing = 1
                fmt.space_before = fmt.space_after = Pt(padding)
                fmt.keep_with_next = i < len(rows) - 1
                p._p.get_or_add_pPr().append(element("wordWrap", val=1))
                self.inline(p, value, bold=i == 0, italic=i == 0 and value == "N")
                for run in p.runs:
                    run.font.size = Pt(size)
        space = self.doc.add_paragraph().paragraph_format
        space.line_spacing = Pt(6)
        space.space_before = space.space_after = Pt(0)

    def render(self, source, first_refs=None, title_level=1):
        items = list(blocks(source))
        for i, (kind, value) in enumerate(items):
            following = items[i + 1][0] if i + 1 < len(items) else ""
            if kind.startswith("h"):
                level = int(kind[1:]) + title_level - 1
                heading = self.paragraph(value, "Title" if level == 1 else f"Heading {min(level - 1, 3)}")
                if value.startswith(("1.3 Plume", "1.5 Camera", "2. Liquid model",
                                     "3. Limitations", "Table S9.", "Table S10.")):
                    heading.paragraph_format.page_break_before = True
            elif kind == "table":
                self.table(value)
            elif kind == "equation":
                p = self.doc.add_paragraph()
                fmt = p.paragraph_format
                fmt.keep_together = True
                if self.supplement:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    equation_runs(p, value)
                else:
                    fmt.tab_stops.add_tab_stop(Cm(8), WD_TAB_ALIGNMENT.CENTER)
                    fmt.tab_stops.add_tab_stop(Cm(15.9), WD_TAB_ALIGNMENT.RIGHT)
                    p.add_run("\t")
                    equation_runs(p, value)
                    p.add_run("\t(1)")
            else:
                style = None
                if value.startswith("- "):
                    style, value = "List Bullet", value[2:]
                elif match := re.match(r"^\d+\. (.+)", value):
                    style, value = "List Number", match[1]
                p = self.paragraph(value, style)
                if following in ("table", "equation") or value.startswith("**Table "):
                    p.paragraph_format.keep_together = True
                    p.paragraph_format.keep_with_next = True
                if first_refs:
                    first_refs(value)

    def references(self):
        self.orient(False)
        self.paragraph("References", "Heading 1")
        for key, index in self.cited.items():
            fields = self.bib[key]
            p = self.doc.add_paragraph()
            fmt = p.paragraph_format
            fmt.left_indent = Cm(.7)
            fmt.first_line_indent = Cm(-.7)
            fmt.keep_together = True
            fmt.space_after = Pt(4)
            fmt.line_spacing = 1.05
            p.add_run(f"[{index}] ")
            if "author" in fields:
                p.add_run(author_names(fields["author"]) + ", ")
            if "journal" in fields:
                journal = bib_text(fields["journal"])
                p.add_run(JOURNAL_ABBREVIATIONS.get(journal, journal) + " ")
                p.add_run(fields["volume"]).bold = True
                p.add_run(f", {bib_text(fields['pages'])} ({fields['year']}).")
            else:
                p.add_run(bib_text(fields["title"])).italic = True
                details = [bib_text(fields[k]) for k in ("howpublished", "year", "note") if k in fields]
                p.add_run(", " + ", ".join(details) + "." if details else ".")
            if "doi" in fields:
                p.add_run(f" https://doi.org/{fields['doi']}")
            elif "url" in fields:
                p.add_run(f" {fields['url']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=DOCS / "word")
    parser.add_argument("--date", default="26 December 2026")
    parser.add_argument("--stamp", default="20261226")
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    library = bibtexparser.parse_string(read("references_1226.bib"))
    bib = {entry.key: entry.fields_dict for entry in library.entries}
    bib = {key: {name: field.value for name, field in fields.items()} for key, fields in bib.items()}
    caption_text = read("PAPER_FIGURE_CAPTIONS.md")
    main_caps, si_caps = caption_text.split("## Supplementary captions", 1)
    captions = {int(m[1]): [m[0]] for p in main_caps.split("\n\n")
                if (m := re.match(r"\*\*Figure (\d+)\..+", p.strip()))}
    credit = next(p for p in main_caps.split("\n\n") if p.startswith("Experimental frames"))
    captions[2].append(credit)
    delivery = read("DELIVERY_1228.md")
    if not all(f"`{stem}`" in delivery for stem in (*MAIN, *SHEETS)):
        raise ValueError("Figure list disagrees with DELIVERY_1228.md")

    paper = Draft(bib, args.date)
    seen = set()

    # Float large figure/caption blocks to a nearby paragraph boundary.
    anchors = {2: "The melt history", 3: "To locate the loss of light",
               4: "With bulk conduction and no temperature jump",
               6: "Panel (d) uses"}
    pending = set()

    def first_refs(p):
        for match in FIGURE.finditer(p):
            index = int(match[1])
            pending.add(index)
        for index in sorted(pending - seen):
            if index not in anchors or p.startswith(anchors[index]):
                seen.add(index)
                paper.figure(MAIN[index-1], captions[index], f"Figure {index}")

    paper.render(read("MANUSCRIPT_DRAFT.md"), first_refs)
    if seen != set(range(1, 8)):
        raise ValueError(f"Missing first references: {set(range(1, 8)) - seen}")
    paper.references()
    paper.doc.save(args.out_dir / f"manuscript_draft_{args.stamp}.docx")

    si = Draft(bib, args.date, supplement=True)
    si.paragraph("Supplementary material", "Title")
    for name in SUPPLEMENT:
        si.render(read(f"{name}.md"), title_level=2)
    summary, credit, *items = si_caps.strip().split("\n\n")
    si.paragraph("Supplementary figures", "Heading 1")
    si.paragraph(summary)
    si.paragraph(credit)
    si.orient(True)
    for index, (name, item) in enumerate(zip(SHEETS, items, strict=True), 1):
        if not item.startswith(f"**Figure S{index}."):
            raise ValueError(item)
        si.figure(name, [item], f"Figure S{index}")
    si.references()
    si.doc.save(args.out_dir / f"supplement_draft_{args.stamp}.docx")


if __name__ == "__main__":
    main()
