"""Diseño imprimible del reporte administrativo de transacciones."""

from io import BytesIO
from xml.sax.saxutils import escape


def generar_pdf(filas, filtros, generado):
    """Compone la tabla completa en A3 horizontal, con encabezados y folios."""
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_RIGHT
    from reportlab.lib.pagesizes import A3, landscape
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import LongTable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    salida = BytesIO()
    ancho, alto = landscape(A3)
    margen = 30
    documento = SimpleDocTemplate(
        salida, pagesize=(ancho, alto), leftMargin=margen, rightMargin=margen,
        topMargin=48, bottomMargin=42, title="Reporte de transacciones", author="Global Exchange",
    )
    tinta = colors.HexColor("#172B46")
    terracota = colors.HexColor("#A14530")
    papel = colors.HexColor("#FBF5F1")
    linea = colors.HexColor("#DADFE6")
    cuerpo = ParagraphStyle("Celda", fontSize=10, leading=13, textColor=tinta)
    numero = ParagraphStyle("Importe", parent=cuerpo, alignment=TA_RIGHT)
    cabecera = ParagraphStyle("Columna", parent=cuerpo, fontName="Helvetica-Bold", textColor=colors.white)
    titulo = ParagraphStyle("Titulo", parent=cuerpo, fontSize=28, leading=34, fontName="Helvetica-Bold")
    etiqueta = ParagraphStyle("Etiqueta", parent=cuerpo, fontName="Helvetica-Bold", textColor=terracota)

    def parrafo(valor, estilo=cuerpo):
        return Paragraph(escape(str(valor)).replace("\n", "<br/>"), estilo)

    def pie_y_marca(lienzo, doc):
        lienzo.saveState()
        lienzo.setFillColor(terracota)
        lienzo.rect(margen + 6, alto - 34, 14, 3, fill=1, stroke=0)
        lienzo.setFont("Helvetica-Bold", 11)
        lienzo.setFillColor(tinta)
        lienzo.drawString(margen + 28, alto - 34, "Global Exchange")
        lienzo.setStrokeColor(linea)
        lienzo.setLineWidth(0.5)
        lienzo.line(margen + 6, 36, ancho - margen - 6, 36)
        lienzo.setFont("Helvetica", 10)
        lienzo.drawRightString(ancho - margen - 6, 24, f"Página {doc.page}")
        lienzo.restoreState()

    columnas = ("ID", "Fecha y hora", "Cliente", "Tipo", "Origen", "Destino", "Tasa aplicada",
                "Comisión", "Método", "Naturaleza histórica", "Estado", "Usuario / cajero")
    pesos = (46, 68, 145, 57, 119, 119, 120, 119, 94, 90, 77, 96)
    ancho_util = documento.width - 12
    anchos = [ancho_util * peso / sum(pesos) for peso in pesos]
    datos = [[parrafo(nombre, cabecera) for nombre in columnas]]
    for fila in filas:
        datos.append([parrafo(valor, numero if 4 <= i <= 7 else cuerpo) for i, valor in enumerate(fila)])
    tabla = LongTable(datos, colWidths=anchos, repeatRows=1, style=TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), tinta),
        ("LINEBELOW", (0, 0), (-1, 0), 1.5, terracota),
        ("LINEBELOW", (0, 1), (-1, -1), 0.3, linea),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F7FA")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    resumen = Table([[
        [parrafo("Fecha de generación", etiqueta),
         parrafo(f"{generado:%d/%m/%Y a las %H:%M:%S} ({generado.tzinfo})")],
        [parrafo("Filtros aplicados", etiqueta), parrafo(filtros)],
        [parrafo("Total de transacciones", etiqueta), parrafo(len(filas))],
    ]], colWidths=[230, ancho_util - 390, 160], style=TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), papel),
        ("LINEBEFORE", (0, 0), (0, 0), 2, terracota),
        ("LINEBEFORE", (1, 0), (-1, 0), 0.5, linea),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    documento.build([
        parrafo("Reporte de transacciones", titulo), Spacer(1, 10),
        resumen, Spacer(1, 16), tabla,
    ], onFirstPage=pie_y_marca, onLaterPages=pie_y_marca)
    return salida.getvalue()
