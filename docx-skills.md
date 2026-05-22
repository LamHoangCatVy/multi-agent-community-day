---
name: docx-generator
description: Generate professional Word documents (.docx) programmatically using the Node.js `docx` library. Use this skill whenever the user needs to create Word documents, business plans, reports, proposals, project charters, investment memos, technical documentation, or any formatted document output. Triggers when the user mentions creating a Word doc, writing a professional document, generating a report, building a charter, making a proposal, or needs structured document output with tables, headers, footers, numbering, and branding. Covers any scenario requiring polished .docx artifacts with consistent styling.
---

# DOCX Generator

Generate publication-quality Word documents (.docx) programmatically using Node.js and the `docx` npm library. This skill produces a runnable JavaScript file that outputs a professional document.

## When to use this skill

- User needs a Word document with professional formatting
- User wants to create business plans, reports, proposals, charters, memos
- User mentions "document", "Word doc", "report", "charter", "proposal"
- User needs templated document generation that can be re-run
- User wants documents with tables, branded colors, headers/footers, numbering, ToC

## Setup

```bash
npm init -y
npm install docx
mkdir -p outputs
node generate.js
```

---

## Architecture Pattern

Every generation script follows this exact structure:

```javascript
const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  Header, Footer, AlignmentType, LevelFormat, TabStopType,
  TableOfContents, HeadingLevel, BorderStyle, WidthType, ShadingType,
  VerticalAlign, PageNumber, PageBreak
} = require("docx");

// 1. Color palette (hex strings, no # prefix)
// 2. Helper functions (P, RP, R, bullet, H1, H2, table, cell, etc.)
// 3. Content array: const children = [];
// 4. Push all content into children[]
// 5. Create Document({ styles, numbering, sections: [{ properties, headers, footers, children }] })
// 6. Packer.toBuffer(doc).then(buf => fs.writeFileSync(...))
```

This pattern scales from 1-page letters to 50+ page documents. The key insight is that the entire document body is a flat array of Paragraph and Table objects pushed into `children[]`.

---

## Color Palette Design

Define colors as hex constants without the # prefix. The `docx` library expects bare hex strings everywhere.

```javascript
const PRIMARY = "0F1F3D";   // Dark — headings, table headers, emphasis
const ACCENT = "1A73E8";    // Bright — highlights, links, key numbers
const ACCENTLT = "E8F0FE";  // Light accent — callout backgrounds
const GREY = "4A5568";      // Body text when not default black
const GREYLT = "A0AEC0";   // Captions, footnotes, metadata
const LIGHT = "F7FAFC";    // Alternate table rows
const GREEN = "10B981";    // Positive, success, complete
const RED = "EF4444";      // Negative, risk, warning
const ORANGE = "F59E0B";   // In-progress, caution
```

Choose colors that reflect brand and context:
- Financial/banking: navy + gold/green
- Technology: blue + teal
- Healthcare: blue + soft green
- Government: dark blue + red accent
- Startup/modern: dark + bright accent (blue, purple, or green)

Keep the palette to 6-10 colors maximum. Every color should have a clear semantic purpose.

---

## Helper Functions

These abstractions reduce code volume by 60-70% and enforce consistency. Define them at the top of every generation script.

### Text & Paragraph Helpers

```javascript
const CW = 9360; // Content width in DXA for Letter paper with 1440 margins

// Simple paragraph
function P(text, opts = {}) {
  return new Paragraph({
    spacing: { after: opts.after ?? 140, before: opts.before ?? 0, line: 276 },
    alignment: opts.align,
    children: [new TextRun({
      text,
      size: opts.size ?? 22,       // half-points (22 = 11pt)
      color: opts.color,
      bold: opts.bold,
      italics: opts.italics,
      font: opts.font ?? "Segoe UI"
    })],
  });
}

// Paragraph with multiple TextRuns (mixed formatting)
function RP(runs, opts = {}) {
  return new Paragraph({
    spacing: { after: opts.after ?? 140, before: opts.before ?? 0, line: 276 },
    alignment: opts.align,
    children: runs,
  });
}

// TextRun shorthand
function R(text, opts = {}) {
  return new TextRun({
    text,
    size: opts.size ?? 22,
    bold: opts.bold,
    italics: opts.italics,
    color: opts.color,
    font: opts.font ?? "Segoe UI"
  });
}
```

### Heading Helpers

```javascript
function H1(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_1,
    children: [new TextRun({ text, font: "Segoe UI" })]
  });
}

function H2(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    children: [new TextRun({ text, font: "Segoe UI" })]
  });
}

function H3(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_3,
    children: [new TextRun({ text, font: "Segoe UI" })]
  });
}
```

### List Helpers

```javascript
// Bullet point (level 0 or 1)
function bullet(text, opts = {}) {
  return new Paragraph({
    numbering: { reference: "bullets", level: opts.level ?? 0 },
    spacing: { after: 80, line: 276 },
    children: Array.isArray(text) ? text : [new TextRun({ text, size: 22, font: "Segoe UI" })],
  });
}

// Numbered list
function num(text, ref) {
  return new Paragraph({
    numbering: { reference: ref, level: 0 },
    spacing: { after: 80, line: 276 },
    children: Array.isArray(text) ? text : [new TextRun({ text, size: 22, font: "Segoe UI" })],
  });
}
```

### Table Helpers

Tables are the most complex part. These helpers make them manageable:

```javascript
const tBorder = { style: BorderStyle.SINGLE, size: 1, color: "D1D5DB" };
const tBorders = {
  top: tBorder, bottom: tBorder, left: tBorder, right: tBorder,
  insideHorizontal: tBorder, insideVertical: tBorder
};

// Cell shorthand for rich cell options
const C = (text, o = {}) => ({ __cell: true, text, ...o });

// Create a single table cell
function cell(content, { w, fill, bold, color, align, size, vAlign } = {}) {
  const paras = (Array.isArray(content) ? content : [content]).map((c) =>
    typeof c === "string"
      ? new Paragraph({
          alignment: align,
          spacing: { after: 0, line: 264 },
          children: [new TextRun({ text: c, bold, color, size: size ?? 20, font: "Segoe UI" })],
        })
      : c
  );
  return new TableCell({
    width: w ? { size: w, type: WidthType.DXA } : undefined,
    shading: fill ? { fill, type: ShadingType.CLEAR } : undefined,
    margins: { top: 80, bottom: 80, left: 120, right: 120 },
    verticalAlign: vAlign ?? VerticalAlign.CENTER,
    children: paras,
  });
}

// Create a full table from header + body arrays
function table(colWidths, headerRow, bodyRows, { headerFill = PRIMARY } = {}) {
  const rows = [];
  // Header row
  rows.push(
    new TableRow({
      tableHeader: true,
      children: headerRow.map((h, i) =>
        cell(h, { w: colWidths[i], fill: headerFill, bold: true, color: "FFFFFF", align: AlignmentType.LEFT, size: 20 })
      ),
    })
  );
  // Body rows
  bodyRows.forEach((r, ri) => {
    rows.push(
      new TableRow({
        children: r.map((c, i) => {
          if (c && typeof c === "object" && !Array.isArray(c) && c.__cell) {
            return cell(c.text, { w: colWidths[i], fill: c.fill, bold: c.bold, color: c.color, align: c.align, size: c.size });
          }
          return cell(c, { w: colWidths[i], fill: ri % 2 ? LIGHT : undefined, align: AlignmentType.LEFT });
        }),
      })
    );
  });
  return new Table({ width: { size: CW, type: WidthType.DXA }, columnWidths: colWidths, borders: tBorders, rows });
}
```

### Utility Helpers

```javascript
function spacer(h = 80) {
  return new Paragraph({ spacing: { after: h }, children: [] });
}
```

---

## Document Structure

### Styles Configuration

Define heading styles and default font in the Document constructor:

```javascript
const doc = new Document({
  features: { updateFields: true }, // Required for ToC
  styles: {
    default: { document: { run: { font: "Segoe UI", size: 22 } } },
    paragraphStyles: [
      {
        id: "Heading1", name: "Heading 1",
        basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 32, bold: true, font: "Segoe UI", color: PRIMARY },
        paragraph: {
          spacing: { before: 360, after: 180 },
          outlineLevel: 0,
          border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: ACCENT, space: 6 } }
        }
      },
      {
        id: "Heading2", name: "Heading 2",
        basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 26, bold: true, font: "Segoe UI", color: PRIMARY },
        paragraph: { spacing: { before: 280, after: 120 }, outlineLevel: 1 }
      },
      {
        id: "Heading3", name: "Heading 3",
        basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 23, bold: true, font: "Segoe UI", color: ACCENT },
        paragraph: { spacing: { before: 200, after: 100 }, outlineLevel: 2 }
      },
    ],
  },
  // ... numbering, sections
});
```

The bottom border on Heading 1 creates a visual separator — this is a common professional pattern. Use the ACCENT color for it so headings feel branded.

### Numbering Configuration

Define all list styles upfront. Each needs a unique `reference` string:

```javascript
numbering: {
  config: [
    {
      reference: "bullets",
      levels: [
        {
          level: 0, format: LevelFormat.BULLET, text: "\u2022",
          alignment: AlignmentType.LEFT,
          style: {
            run: { color: ACCENT, font: "Segoe UI" },
            paragraph: { indent: { left: 460, hanging: 280 } }
          }
        },
        {
          level: 1, format: LevelFormat.BULLET, text: "\u2013",
          alignment: AlignmentType.LEFT,
          style: {
            run: { color: GREY },
            paragraph: { indent: { left: 820, hanging: 280 } }
          }
        },
      ]
    },
    {
      reference: "numbered",
      levels: [
        {
          level: 0, format: LevelFormat.DECIMAL, text: "%1.",
          alignment: AlignmentType.LEFT,
          style: {
            run: { bold: true, color: PRIMARY, font: "Segoe UI" },
            paragraph: { indent: { left: 460, hanging: 320 } }
          }
        },
      ]
    },
  ],
},
```

You can define multiple numbered list references (e.g., "steps", "principles", "milestones") each with different styling (color, bold, etc.) to visually distinguish different numbered sequences.

### Section Configuration (Page, Headers, Footers)

```javascript
sections: [{
  properties: {
    page: {
      size: { width: 12240, height: 15840 },  // Letter
      margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 },
    },
  },
  headers: {
    default: new Header({ children: [new Paragraph({
      tabStops: [{ type: TabStopType.RIGHT, position: 9360 }],
      border: { bottom: { style: BorderStyle.SINGLE, size: 2, color: "E2E8F0", space: 4 } },
      children: [
        new TextRun({ text: "DOCUMENT TITLE", size: 16, bold: true, color: PRIMARY, font: "Segoe UI" }),
        new TextRun({ text: "\tClassification", size: 16, color: GREYLT, font: "Segoe UI" }),
      ],
    })] }),
  },
  footers: {
    default: new Footer({ children: [new Paragraph({
      tabStops: [{ type: TabStopType.RIGHT, position: 9360 }],
      children: [
        new TextRun({ text: "Document ID v1.0", size: 15, color: GREYLT, font: "Segoe UI" }),
        new TextRun({ text: "\tPage ", size: 15, color: GREYLT, font: "Segoe UI" }),
        new TextRun({ children: [PageNumber.CURRENT], size: 15, color: GREYLT, font: "Segoe UI" }),
        new TextRun({ text: " of ", size: 15, color: GREYLT, font: "Segoe UI" }),
        new TextRun({ children: [PageNumber.TOTAL_PAGES], size: 15, color: GREYLT, font: "Segoe UI" }),
      ],
    })] }),
  },
  children, // The flat array of all content
}],
```

Tab stops with `TabStopType.RIGHT` at position 9360 allow right-aligned text in headers/footers using `\t` in the text.

---

## Content Patterns

### Cover Page

```javascript
children.push(spacer(600));
children.push(P("ORGANIZATION NAME", { size: 18, bold: true, color: ACCENT }));
children.push(spacer(400));
children.push(new Paragraph({ children: [
  new TextRun({ text: "Document Title", size: 72, bold: true, color: PRIMARY, font: "Segoe UI" })
]}));
children.push(new Paragraph({ spacing: { before: 40 }, children: [
  new TextRun({ text: "Subtitle or descriptor", size: 28, color: ACCENT, font: "Segoe UI" })
]}));
children.push(spacer(200));
// Accent line separator
children.push(new Paragraph({
  border: { top: { style: BorderStyle.SINGLE, size: 8, color: ACCENT, space: 6 } },
  children: []
}));
children.push(spacer(200));
// Metadata table
children.push(metadataTable);
children.push(new Paragraph({ children: [new PageBreak()] }));
```

### Table of Contents

```javascript
children.push(H1("Table of Contents"));
children.push(new TableOfContents("Table of Contents", {
  hyperlink: true,
  headingStyleRange: "1-3"
}));
children.push(new Paragraph({ children: [new PageBreak()] }));
```

The ToC requires `features: { updateFields: true }` in the Document constructor. The actual ToC populates when the document is opened in Word (user sees "Update fields" prompt).

### Page Breaks Between Sections

```javascript
// Option A: PageBreak object
children.push(new Paragraph({ children: [new PageBreak()] }));

// Option B: pageBreakBefore on next heading (cleaner)
children.push(new Paragraph({
  pageBreakBefore: true,
  heading: HeadingLevel.HEADING_1,
  children: [new TextRun({ text: "New Section", font: "Segoe UI" })]
}));
```

### Mixed-Format Paragraphs

When a paragraph needs bold + normal + italic text:

```javascript
children.push(RP([
  R("Key Point: ", { bold: true, color: ACCENT }),
  R("This is the explanation that follows the key point, providing "),
  R("important context", { italics: true }),
  R(" for the reader."),
]));
```

### Callout Boxes (using border or background)

```javascript
// Accent-bordered callout
children.push(new Paragraph({
  border: { left: { style: BorderStyle.SINGLE, size: 12, color: ACCENT, space: 8 } },
  spacing: { before: 120, after: 120 },
  children: [new TextRun({ text: "Important note text here.", size: 21, color: GREY, italics: true, font: "Segoe UI" })],
}));
```

### Tables with Rich Cell Content

Use the `C()` helper for cells that need custom styling:

```javascript
children.push(table(
  [3000, 3000, 3360],  // Column widths in DXA (must sum to ~CW)
  ["Column A", "Column B", "Column C"],  // Header row
  [
    // Row 1: mix of plain strings and rich cells
    ["Plain text", C("Highlighted", { bold: true, color: GREEN, fill: GREENLT }), "More text"],
    // Row 2
    ["Data", C("$1,000,000", { bold: true, color: ACCENT, align: AlignmentType.RIGHT }), "Notes"],
  ]
));
```

Column widths are in DXA (twentieths of a point). For Letter paper with 1440 margins on each side: content width = 12240 - 1440 - 1440 = 9360 DXA. Column widths should roughly sum to 9360.

### Bullet Lists with Mixed Formatting

```javascript
children.push(bullet([
  R("Bold lead-in: ", { bold: true }),
  R("followed by normal explanation text that provides context."),
]));
```

---

## Sizing Reference

### Font Sizes (in half-points)
| Half-points | Actual | Use for |
|-------------|--------|---------|
| 15-16 | 7.5-8pt | Headers, footers |
| 18 | 9pt | Footnotes, captions |
| 20 | 10pt | Table cells |
| 21-22 | 10.5-11pt | Body text (default) |
| 23-24 | 11.5-12pt | H3 headings |
| 26 | 13pt | H2 headings |
| 28-32 | 14-16pt | H1 headings |
| 40-48 | 20-24pt | Subtitle on cover |
| 60-80 | 30-40pt | Title on cover |

### Page Dimensions (DXA)
| Element | Value | Notes |
|---------|-------|-------|
| Letter width | 12240 | 8.5 inches |
| Letter height | 15840 | 11 inches |
| A4 width | 11906 | 210mm |
| A4 height | 16838 | 297mm |
| Standard margin | 1440 | 1 inch |
| Content width (Letter) | 9360 | width - 2×margin |
| Content width (A4) | 9026 | width - 2×margin |

### Spacing
| Property | Typical Value | Notes |
|----------|---------------|-------|
| line | 276 | ~1.15 line spacing |
| line | 360 | 1.5 line spacing |
| after (body) | 120-140 | Space after paragraph |
| before (H1) | 320-360 | Space before major heading |
| after (H1) | 160-180 | Space after major heading |
| before (H2) | 220-280 | Space before subheading |
| table cell top/bottom | 70-80 | Internal cell padding |
| table cell left/right | 110-120 | Internal cell padding |

---

## Writing to File

Always end the script with:

```javascript
const outputDir = "./outputs";
if (!fs.existsSync(outputDir)) fs.mkdirSync(outputDir, { recursive: true });

Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync(`${outputDir}/filename.docx`, buf);
  console.log("Document written:", buf.length, "bytes");
});
```

---

## Common Pitfalls

1. **Color values need no # prefix.** Use `"1A73E8"` not `"#1A73E8"`.
2. **Column widths must be DXA integers.** They should roughly sum to 9360 for Letter.
3. **TextRun `size` is half-points.** For 11pt text, use `size: 22`.
4. **Each numbering reference can only be used in one list sequence.** If you want two separate numbered lists that each restart at 1, define two references (e.g., "steps1", "steps2").
5. **TableOfContents requires `features: { updateFields: true }`** in the Document constructor.
6. **PageNumber.CURRENT/TOTAL_PAGES go inside `children` array** of a TextRun, not as text.
7. **Font must be specified on TextRun, not just in styles**, for it to apply consistently across all readers (some ignore style inheritance).
8. **Array.isArray check in helpers** — when passing mixed content (strings and TextRuns) to helpers like `bullet()`, the Array.isArray check lets you pass either a plain string or an array of TextRuns.
9. **Table borders** — if you want no internal borders, set each border property explicitly to `{ style: BorderStyle.NONE }`. Omitting them may produce unexpected defaults.
10. **Large documents** — for 30+ pages, keep the `children[]` array building sequential (don't try to parallelize). The array order IS the document order.

---

## Quality Checklist

Before delivering a generation script, verify:

- [ ] Colors form a harmonious palette appropriate to the context
- [ ] All column widths sum to approximately CW (9360 for Letter)
- [ ] Font sizes are in half-points (22 = 11pt)
- [ ] Heading styles have outlineLevel set (needed for ToC)
- [ ] Page breaks separate major sections
- [ ] Tables have alternating row shading for readability
- [ ] Header/footer content is appropriate and includes page numbers
- [ ] The output directory is created with `mkdirSync`
- [ ] No hardcoded content that should be parameterized
- [ ] The script runs without errors: `node generate.js`
```