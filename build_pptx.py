"""
Hava Kalitesi Tahmini projesinin PowerPoint sunumunu olusturur.
Calistirma:
    python build_pptx.py
Cikti:
    sunum.pptx
"""

from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN


PROJECT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_DIR / "outputs"
PPTX_PATH = PROJECT_DIR / "sunum.pptx"

# Renk paleti
COLOR_PRIMARY = RGBColor(0x1F, 0x4E, 0x79)       # koyu lacivert
COLOR_ACCENT = RGBColor(0xC0, 0x50, 0x4D)        # koyu kirmizi
COLOR_LIGHT = RGBColor(0xDE, 0xEB, 0xF7)         # acik mavi (tablo header)
COLOR_TEXT = RGBColor(0x33, 0x33, 0x33)
COLOR_GRAY = RGBColor(0x70, 0x70, 0x70)


def add_title_slide(prs: Presentation, title: str, subtitle: str) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    # Arka plan band
    band = slide.shapes.add_shape(
        1,  # rectangle
        Inches(0), Inches(2.6), prs.slide_width, Inches(2.0),
    )
    band.fill.solid()
    band.fill.fore_color.rgb = COLOR_PRIMARY
    band.line.fill.background()

    # Baslik
    tx = slide.shapes.add_textbox(Inches(0.5), Inches(2.85), prs.slide_width - Inches(1), Inches(1.0))
    tf = tx.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = title
    run.font.size = Pt(40)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Alt baslik
    sx = slide.shapes.add_textbox(Inches(0.5), Inches(3.85), prs.slide_width - Inches(1), Inches(0.5))
    sf = sx.text_frame
    sf.word_wrap = True
    p = sf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = subtitle
    run.font.size = Pt(20)
    run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)


def add_header(slide, prs, title: str) -> None:
    """Her slayda ust baslik ekler."""
    box = slide.shapes.add_textbox(Inches(0.4), Inches(0.25), prs.slide_width - Inches(0.8), Inches(0.6))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = title
    run.font.size = Pt(28)
    run.font.bold = True
    run.font.color.rgb = COLOR_PRIMARY

    # Alttaki cizgi
    line = slide.shapes.add_shape(
        1, Inches(0.4), Inches(0.95), prs.slide_width - Inches(0.8), Inches(0.04)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = COLOR_PRIMARY
    line.line.fill.background()


def add_bullets_slide(prs: Presentation, title: str, bullets: list[str]) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, prs, title)

    box = slide.shapes.add_textbox(Inches(0.6), Inches(1.2), prs.slide_width - Inches(1.2), Inches(5.5))
    tf = box.text_frame
    tf.word_wrap = True

    for i, line in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(8)
        run = p.add_run()
        run.text = "• " + line
        run.font.size = Pt(18)
        run.font.color.rgb = COLOR_TEXT


def add_image_slide(
    prs: Presentation,
    title: str,
    image_path: Path,
    caption: str | None = None,
) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, prs, title)

    if not image_path.exists():
        print(f"[UYARI] Resim yok: {image_path}")
        return

    # Resmi ortala (slayt genisligi 13.33", yuksekligi 7.5" - varsayilan 16:9)
    slide_w = prs.slide_width
    slide_h = prs.slide_height
    img_w = Inches(8.5)
    left = (slide_w - img_w) // 2
    top = Inches(1.3)
    pic = slide.shapes.add_picture(str(image_path), left, top, width=img_w)

    if caption:
        cap = slide.shapes.add_textbox(
            Inches(0.5), slide_h - Inches(0.7),
            slide_w - Inches(1), Inches(0.5),
        )
        cf = cap.text_frame
        cf.word_wrap = True
        p = cf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = caption
        run.font.size = Pt(14)
        run.font.italic = True
        run.font.color.rgb = COLOR_GRAY


def add_table_slide(
    prs: Presentation,
    title: str,
    headers: list[str],
    rows: list[list[str]],
    note: str | None = None,
) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, prs, title)

    n_rows = len(rows) + 1
    n_cols = len(headers)
    tbl_w = prs.slide_width - Inches(1.2)
    tbl_h = Inches(0.5 + 0.5 * n_rows)
    left = Inches(0.6)
    top = Inches(1.3)

    table_shape = slide.shapes.add_table(n_rows, n_cols, left, top, tbl_w, tbl_h)
    table = table_shape.table

    # Header
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = ""
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_PRIMARY
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = h
        run.font.size = Pt(16)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Rows
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            cell = table.cell(i, j)
            cell.text = ""
            if i % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = COLOR_LIGHT
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            run = p.add_run()
            run.text = str(val)
            run.font.size = Pt(14)
            run.font.color.rgb = COLOR_TEXT

    if note:
        nb = slide.shapes.add_textbox(
            Inches(0.6), top + tbl_h + Inches(0.2),
            prs.slide_width - Inches(1.2), Inches(1.2),
        )
        nf = nb.text_frame
        nf.word_wrap = True
        p = nf.paragraphs[0]
        run = p.add_run()
        run.text = note
        run.font.size = Pt(14)
        run.font.italic = True
        run.font.color.rgb = COLOR_GRAY


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # 1. Kapak
    add_title_slide(
        prs,
        "Hava Kalitesi Tahmini",
        "Pekin PM2.5 Veri Seti uzerinde Random Forest ve KNN Karsilastirmasi",
    )

    # 2. Proje ozeti
    add_bullets_slide(
        prs,
        "Proje Ozeti",
        [
            "Amac: Meteorolojik veriden (sicaklik, basinc, ruzgar...) hava kalitesi sinifini tahmin etmek.",
            "Yontem: 'Siniflandirma' problemi - PM2.5 degeri kategorilere donusturulduy.",
            "2 algoritma karsilastirildi: Random Forest ve K-Nearest Neighbors (KNN).",
            "8 sinifli detayli olcek ve 4 sinifli klasik olcek olarak iki ayri deney yapildi.",
            "Sonuclar accuracy, macro-F1 ve confusion matrix ile degerlendirildi.",
        ],
    )

    # 3. Veri seti
    add_bullets_slide(
        prs,
        "Veri Seti: Pekin PM2.5",
        [
            "Kaynak: UCI Machine Learning Repository (Beijing PM2.5 Data, 2010-2014).",
            "43.824 satir saatlik olcum (5 yil).",
            "Sutunlar: pm2.5, sicaklik (TEMP), cig noktasi (DEWP), basinc (PRES), ruzgar yonu (cbwd), kumulatif ruzgar/yagmur/kar.",
            "Tarih bilgisi: yil, ay, gun, saat.",
            "Hedef sutun: pm2.5 (mikrog/m3) - kirlilik gostergesi.",
        ],
    )

    # 4. Onisleme adimlari
    add_bullets_slide(
        prs,
        "Veri On Isleme Adimlari",
        [
            "1) Eksik PM2.5 satirlari silindi (2.067 satir, kalan 41.757).",
            "2) PM2.5 sayisal degeri 'sinif etiketine' donusturuldu (8 ve 4 sinifli iki deney).",
            "3) Veri sizintisi (data leakage) onlendi: pm2.5 sutunu ozellik (X) olarak KULLANILMADI.",
            "4) Kategorik 'cbwd' (ruzgar yonu) one-hot encoding ile sayiya cevrildi.",
            "5) Train/Test ayrimi: %80 / %20, stratify ile sinif oranlari korundu.",
            "6) StandardScaler ile ozellikler olceklendi (KNN icin kritik).",
        ],
    )

    # 5. 8 sinifli etiketleme tablosu
    add_table_slide(
        prs,
        "8 Sinifli AQI Olcegi (PM2.5 -> Kategori)",
        ["Sinif", "Etiket", "PM2.5 Araligi (mikrog/m3)", "Veri Yuzdesi"],
        [
            ["0", "Cok Iyi",        "0 - 12",     "%6.73"],
            ["1", "Iyi",            "12 - 25",    "%14.70"],
            ["2", "Orta-Dusuk",     "25 - 35",    "%7.00"],
            ["3", "Orta-Yuksek",    "35 - 55",    "%11.99"],
            ["4", "Hassas Sagliksiz","55 - 90",   "%17.83"],
            ["5", "Sagliksiz",      "90 - 150",   "%19.98"],
            ["6", "Cok Sagliksiz",  "150 - 250",  "%14.38"],
            ["7", "Tehlikeli",      "250+",       "%7.40"],
        ],
        note="EPA AQI olcegi alt bolunerek 8 kademeli, dengelimsi bir dagilim elde edildi.",
    )

    # 6. 4 sinifli etiketleme tablosu
    add_table_slide(
        prs,
        "4 Sinifli AQI Olcegi (Klasik)",
        ["Sinif", "Etiket", "PM2.5 Araligi (mikrog/m3)", "Veri Yuzdesi"],
        [
            ["0", "Iyi",       "0 - 35",    "%28.43"],
            ["1", "Orta",      "35 - 90",   "%29.82"],
            ["2", "Kotu",      "90 - 250",  "%34.35"],
            ["3", "Tehlikeli", "250+",      "%7.40"],
        ],
        note="Komsu sinif birlestirilince problem kolaylasiyor; dagilim daha dengeli oluyor.",
    )

    # 7. Algoritmalar
    add_bullets_slide(
        prs,
        "Kullanilan Algoritmalar",
        [
            "Random Forest (Rastgele Orman):",
            "    - 200 karar agacindan olusan bir 'topluluk' (ensemble) modeli.",
            "    - Her agac veriyi farkli alt-ornek/ozellikle gorur, sonuc COKLU OYLAMA ile belirlenir.",
            "    - Karmasik, dogrusal olmayan iliskileri yakalayabilir; class_weight='balanced' kullanildi.",
            "",
            "K-Nearest Neighbors (En Yakin Komsular):",
            "    - 'Egitim' yok; tum egitim verisini hafizada tutar.",
            "    - Yeni ornek geldiginde en yakin 15 komsuya bakar, cogunluk hangi sinifsa onu tahmin eder.",
            "    - Mesafe tabanli oldugu icin StandardScaler zorunlu.",
        ],
    )

    # 8. 8 sinifli sonuclar - tablo
    add_table_slide(
        prs,
        "Sonuclar: 8 Sinifli Deney",
        ["Model", "Accuracy", "Macro-F1", "Dogru / Toplam"],
        [
            ["Random Forest", "0.504", "0.490", "4.207 / 8.352"],
            ["KNN",           "0.438", "0.425", "3.659 / 8.352"],
        ],
        note="Random Forest, KNN'i ~6.6 puan ile geride birakti. Rastgele tahmin %12.5 alirdi (1/8); RF onun ~4 kati isabet etti.",
    )

    # 9. 8 sinif comparison bar
    add_image_slide(
        prs,
        "8 Sinifli Model Karsilastirmasi (Grafik)",
        OUTPUT_DIR / "comparison_bar_8class.png",
        caption="Random Forest hem Accuracy'de hem Macro-F1'de KNN'i geride birakti.",
    )

    # 10-11. 8 sinif confusion matrices
    add_image_slide(
        prs,
        "Confusion Matrix - Random Forest (8 Sinif)",
        OUTPUT_DIR / "confusion_matrix_random_forest_8class.png",
        caption="Kosegen = dogru tahminler. Komsu siniflar (Orta-Dusuk / Orta-Yuksek) sik karistirildi.",
    )
    add_image_slide(
        prs,
        "Confusion Matrix - KNN (8 Sinif)",
        OUTPUT_DIR / "confusion_matrix_knn_8class.png",
        caption="KNN, ozellikle 'Orta' siniflarinda RF'e gore daha cok kararsiz.",
    )

    # 12. 4 sinifli sonuclar - tablo
    add_table_slide(
        prs,
        "Sonuclar: 4 Sinifli Deney",
        ["Model", "Accuracy", "Macro-F1", "Dogru / Toplam"],
        [
            ["Random Forest", "0.693", "0.671", "5.789 / 8.352"],
            ["KNN",           "0.646", "0.611", "5.395 / 8.352"],
        ],
        note="Sinif sayisi azalinca her iki modelin de basarisi ~%19-21 yukseldi. Random Forest yine kazandi.",
    )

    # 13. 4 sinif comparison bar
    add_image_slide(
        prs,
        "4 Sinifli Model Karsilastirmasi (Grafik)",
        OUTPUT_DIR / "comparison_bar_4class.png",
        caption="Daha az sinif = daha kolay problem. Iki modelin arasindaki fark da darali.",
    )

    # 14-15. 4 sinif confusion matrices
    add_image_slide(
        prs,
        "Confusion Matrix - Random Forest (4 Sinif)",
        OUTPUT_DIR / "confusion_matrix_random_forest_4class.png",
        caption="'Iyi' sinifi en iyi tahmin edildi (%79 recall); 'Tehlikeli' nadir oldugu icin recall %51'de kaldi.",
    )
    add_image_slide(
        prs,
        "Confusion Matrix - KNN (4 Sinif)",
        OUTPUT_DIR / "confusion_matrix_knn_4class.png",
        caption="KNN 'Tehlikeli' sinifinda %40 recall ile RF'in gerisinde.",
    )

    # 16. 8 vs 4 karsilastirma
    add_table_slide(
        prs,
        "8 Sinif vs 4 Sinif Karsilastirmasi",
        ["Metrik", "8 Sinif", "4 Sinif", "Degisim"],
        [
            ["Random Forest Accuracy", "0.504", "0.693", "+19 puan"],
            ["Random Forest Macro-F1", "0.490", "0.671", "+18 puan"],
            ["KNN Accuracy",           "0.438", "0.646", "+21 puan"],
            ["KNN Macro-F1",           "0.425", "0.611", "+19 puan"],
        ],
        note="Sinif sayisi azaldikca dogruluk arttı: birbirine yakın komsu siniflar tek kategoride birlesince model isini daha kolay yapti.",
    )

    # 17. Literatur karsilastirmasi
    add_table_slide(
        prs,
        "Literatur Karsilastirmasi",
        ["Calisma", "Veri", "Sinif", "Accuracy"],
        [
            ["Isfahan, Iran (2024)",       "PM2.5 + diger kirleticiler", "4", "%86 (RF)"],
            ["ABD county-level AQI",       "AQI ozellikleri",            "6", "%94 (RF)"],
            ["Ho Chi Minh, Vietnam",       "SADECE meteoroloji",         "4", "%74"],
            ["Bizim 4 sinifli RF",         "SADECE meteoroloji",         "4", "%69"],
            ["Bizim 8 sinifli RF",         "SADECE meteoroloji",         "8", "%50"],
        ],
        note="Cogu calisma PM2.5/PM10/CO'yu ozellik olarak kullanir (data leakage). Bizimki sadece meteorolojiyle yapildi - bu yuzden Vietnam calismasinin (%74) yanindayiz.",
    )

    # 18. Sonuc
    add_bullets_slide(
        prs,
        "Sonuc ve Yorum",
        [
            "Random Forest, her iki deneyde de KNN'den daha iyi performans gosterdi.",
            "Sinif sayisi 8'den 4'e indirildiginde her iki modelin de basarisi ~%19 artti.",
            "8 sinifli problem: RF %50, KNN %44 - rastgele tahminin (%12.5) ~4 kati isabet.",
            "4 sinifli problem: RF %69, KNN %65 - klasik AQI olceginde basari makul.",
            "Sonuclar literaturde 'sadece meteorolojiyle' yapilan calismalarla uyumlu.",
            "Olasi iyilestirmeler: lag features, SMOTE ile dengeleme, XGBoost/LightGBM denemek.",
        ],
    )

    # Kaydet
    prs.save(PPTX_PATH)
    print(f"[BAŞARILI] Sunum kaydedildi -> {PPTX_PATH}")
    print(f"           Toplam slayt: {len(prs.slides)}")


if __name__ == "__main__":
    build()
