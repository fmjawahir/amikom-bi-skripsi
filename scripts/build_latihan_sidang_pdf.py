"""Build LATIHAN-SIDANG-JAWABAN-PENGUJI.pdf from scratch.

Rebuilt on 7 December 2026 from the reviewed content of the first version.
The text below is the full content of the document, written without em
dashes and without semicolons. Run from the project root:

    .venv/bin/python scripts/build_latihan_sidang_pdf.py
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

OUT = "LATIHAN-SIDANG-JAWABAN-PENGUJI.pdf"

TITLE = "Latihan Sidang"
SUBTITLE = "Jawaban atas 8 Pertanyaan Penguji"
SUBTITLE2 = "Analisis Sentimen Ulasan Aplikasi KlikIndomaret dengan Multinomial Naive Bayes"
SUBTITLE3 = "InSet vs Rating, SMOTE vs tanpa SMOTE"
AUTHOR = "Muhammad Jawahir Al Faqih"
DATE = "7 Desember 2026"
FOOTER = "Skripsi KlikIndomaret - Latihan Sidang - 7 Des 2026"

S = {}
S["title"] = ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=26, leading=32, spaceAfter=6)
S["subtitle"] = ParagraphStyle("subtitle", fontName="Helvetica", fontSize=13, leading=18, spaceAfter=4)
S["author"] = ParagraphStyle("author", fontName="Helvetica", fontSize=11, leading=15, spaceAfter=2)
S["h1"] = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=15, leading=19, spaceBefore=14, spaceAfter=6, textColor=colors.HexColor("#1a3a5c"))
S["h2"] = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=12.5, leading=16, spaceBefore=12, spaceAfter=4)
S["h3"] = ParagraphStyle("h3", fontName="Helvetica-Bold", fontSize=11, leading=14, spaceBefore=8, spaceAfter=3)
S["body"] = ParagraphStyle("body", fontName="Helvetica", fontSize=10.5, leading=14.5, spaceAfter=5)
S["bullet"] = ParagraphStyle("bullet", parent=S["body"], leftIndent=14, bulletIndent=4, spaceAfter=4)
S["quote"] = ParagraphStyle("quote", fontName="Helvetica-Oblique", fontSize=11, leading=15.5, leftIndent=10, rightIndent=10, spaceAfter=6, textColor=colors.HexColor("#1a3a5c"))
S["caption"] = ParagraphStyle("caption", fontName="Helvetica-Oblique", fontSize=9.5, leading=12.5, spaceBefore=2, spaceAfter=8)
S["cell"] = ParagraphStyle("cell", fontName="Helvetica", fontSize=9.5, leading=12.5)
S["cellh"] = ParagraphStyle("cellh", fontName="Helvetica-Bold", fontSize=9.5, leading=12.5, textColor=colors.white)
S["cellc"] = ParagraphStyle("cellc", parent=S["cell"], alignment=1)
S["cellhc"] = ParagraphStyle("cellhc", parent=S["cellh"], alignment=1)


def p(text, style="body"):
    return Paragraph(text, S[style])


def bullet(text):
    return Paragraph(text, S["bullet"], bulletText="\u2022")


def quote(text):
    t = Table([[Paragraph(text, S["quote"])]], colWidths=[15.2 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#eef3f8")),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def table(header, rows, widths, align_center_cols=()):
    data = [[Paragraph(h, S["cellhc"] if i in align_center_cols else S["cellh"]) for i, h in enumerate(header)]]
    for row in rows:
        data.append([Paragraph(str(c), S["cellc"] if i in align_center_cols else S["cell"]) for i, c in enumerate(row)])
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a3a5c")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f5f8")]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#9fb0c3")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8.5)
    canvas.setFillColor(colors.HexColor("#5a6b7d"))
    canvas.drawString(2 * cm, 1.3 * cm, FOOTER)
    canvas.drawRightString(A4[0] - 2 * cm, 1.3 * cm, "Halaman %d" % doc.page)
    canvas.restoreState()


def build():
    doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm, bottomMargin=2 * cm, title=TITLE, author=AUTHOR)
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame], onPage=footer)])
    story = []
    add = story.extend

    # Cover
    add([Spacer(1, 3.2 * cm), p(TITLE, "title"), p(SUBTITLE, "subtitle"), p(SUBTITLE2, "subtitle"), p(SUBTITLE3, "subtitle"), Spacer(1, 1.2 * cm), p(AUTHOR, "author"), p(DATE, "author"), Spacer(1, 1.0 * cm)])
    add([p("PRINSIP UMUM - BERLAKU UNTUK SEMUA JAWABAN", "h2")])
    add([p("Semua parameter dipilih berdasarkan cross-validation pada data train, bukan berdasarkan skor test. Test set tetap menjadi saksi yang belum pernah dipakai untuk memilih model. Kalau penguji bertanya \u201ckenapa angka ini?\u201d, jawaban standarnya adalah: karena itu yang terbaik menurut CV pada train, dan test hanya dipakai sekali di akhir untuk melaporkan hasil.")])
    add([p("Dokumen ini berisi jawaban yang sudah disiapkan untuk 8 pertanyaan yang paling mungkin ditanyakan penguji tentang keputusan metodologi skripsi ini. Setiap bagian memuat satu kalimat kunci yang bisa diucapkan langsung, penjelasan lengkapnya, bukti angka dari eksperimen (V2: 132 konfigurasi, V3: 159 run MultinomialNB, V4: 272 run), dan catatan jujur tentang keterbatasan jawaban itu. Semua angka di sini sudah dicek ulang terhadap comparison.csv, results_mnb.csv, dan results_v4_tfidf_neg.csv.")])

    # Hasil utama
    add([p("Hasil utama yang harus dihafal sebelum masuk ruang sidang", "h1")])
    add([p("Model yang dipakai sama untuk semua run: TF-IDF word (1, 3), min_df=2, max_df=0,75, sublinear, norm L2, lalu MultinomialNB (alpha=2,0). Yang berubah hanya pelabelan dan SMOTE. Split stratified 80:20, random_state=42, per dataset.")])
    add([table(
        ["Pelabelan", "SMOTE", "n", "CV 5-fold F1-macro", "Accuracy", "F1-macro"],
        [["Rating", "dengan", "5.276", "0,8947 \u00b1 0,0082", "0,9403", "0,8961"],
         ["Rating", "tanpa", "5.276", "0,6923 \u00b1 0,0095", "0,8788", "0,7211"],
         ["InSet", "dengan", "5.377", "0,8409 \u00b1 0,0079", "0,9126", "0,8492"],
         ["InSet", "tanpa", "5.377", "0,5942 \u00b1 0,0182", "0,8550", "0,6051"]],
        [2.2 * cm, 1.8 * cm, 1.6 * cm, 3.6 * cm, 2.2 * cm, 2.2 * cm], align_center_cols=(1, 2, 3, 4, 5))])
    add([p("Tabel 1 - Empat run perbandingan. F1-macro adalah metrik utama.", "caption")])
    add([p("Temuan 1 - Rating menang. Dengan SMOTE, Rating mengalahkan InSet sebesar 0,05 F1-macro (0,8961 vs 0,8492), tanpa SMOTE sebesar 0,12 (0,7211 vs 0,6051).", "h3")])
    add([p("Temuan 2 - SMOTE sangat membantu, untuk kedua pelabelan. F1-macro Rating naik dari 0,7211 menjadi 0,8961 (+0,175), InSet dari 0,6051 menjadi 0,8492 (+0,244). Tanpa SMOTE, recall positif hanya 0,347 (Rating) dan 0,170 (InSet), dengan SMOTE pulih menjadi 0,788 dan 0,755.", "h3")])
    add([p("Mengapa InSet lebih rendah? Kedua pelabelan tidak sepakat pada 602 ulasan: 298 ulasan negatif menurut Rating justru positif menurut InSet, dan 304 ulasan positif menurut Rating justru negatif menurut InSet. Banyak kata ulasan tidak ada di leksikon, atau bentuk stem-nya tidak cocok dengan kata leksikon yang belum di-stem.")])
    add([p("CARA MEMAKAI DOKUMEN INI", "h2")])
    add([p("Hafalkan kalimat kunci di setiap bagian dan angka-angka di Tabel 1. Penjelasan dan tabel bukti angka adalah cadangan: dipakai kalau penguji bertanya \u201ckenapa?\u201d atau \u201cbuktinya apa?\u201d. Bagian \u201cKalau penguji menekan\u201d berisi kelemahan yang sebaiknya kamu akui sendiri sebelum penguji menemukannya. Penguji lebih percaya pada mahasiswa yang jujur tentang keterbatasan daripada yang bertahan pada jawaban yang rapuh.")])

    # Pertanyaan 1
    add([p("Pertanyaan 1 - Mengapa kelas netral disingkirkan?", "h1")])
    add([p("KALIMAT KUNCI - DIUCAPKAN KE PENGUJI", "h3"), quote("\u201cKarena rumusan masalah penelitian ini adalah klasifikasi biner positif vs negatif. Kelas netral tidak memiliki polaritas yang jelas, sehingga justru menjadi sumber label noise.\u201d")])
    add([bullet("Rating: bintang 3 berarti \u201cbiasa saja\u201d, satu ulasan bisa berisi campuran pujian dan keluhan sekaligus. Setelah preprocessing, ada 303 ulasan netral Rating yang dibuang (5.579 menjadi 5.276)."),
         bullet("InSet: skor 0 berarti leksikon tidak menemukan kata bersentimen, atau skor positif dan negatifnya saling meniadakan. Ada 202 ulasan netral InSet yang dibuang (5.579 menjadi 5.377). Skor 0 bukan berarti netral secara makna, bisa berarti leksikonnya tidak mengenali kata-kata ulasan itu."),
         bullet("Mempertahankan netral berarti klasifikasi 3 kelas dengan batas yang kabur, dan itu mengubah rumusan masalah. Keputusan ini juga dipertahankan dari notebook asli.")])
    add([p("Bukti angka", "h3")])
    add([table(["Pelabelan", "Netral dibuang", "Dataset biner akhir"],
               [["Rating", "303", "5.276 (962 positif / 4.314 negatif)"],
                ["InSet", "202", "5.377 (939 positif / 4.438 negatif)"]],
               [3.0 * cm, 3.0 * cm, 9.6 * cm], align_center_cols=(1,))])
    add([p("KALAU PENGUJI MENEKAN - AKUI KETERBATASANNYA", "h3")])
    add([p("Ini keterbatasan penelitian. Model hasil penelitian hanya berlaku untuk ulasan yang terpolarisasi, dan tidak bisa menangani ulasan netral pada deployment nyata. Kalau penguji bertanya kenapa tidak dibuat 3 kelas, jawab: itu penelitian yang berbeda, rumusan masalah, metrik, dan kebutuhan datanya berubah, dan kelas netral akan menjadi kelas terkecil sekaligus tersulit.")])

    # Pertanyaan 2
    add([p("Pertanyaan 2 - Mengapa train-test split 80:20?", "h1")])
    add([p("KALIMAT KUNCI - DIUCAPKAN KE PENGUJI", "h3"), quote("\u201c80:20 adalah rasio standar, dan sudah diuji ketahanannya, hasilnya tidak berubah pada split lain.\u201d")])
    add([bullet("Train cukup besar untuk Naive Bayes mengestimasi P(kata|kelas): 4.220 data train Rating dan 4.301 InSet."),
         bullet("Test cukup besar untuk mengukur metrik dengan stabil: 1.056 data test Rating (193 positif) dan 1.076 InSet."),
         bullet("Split dilakukan stratified, jadi rasio positif sekitar 18% dipertahankan di train dan test. Tanpa stratifikasi, test bisa kebetulan berisi terlalu sedikit ulasan positif."),
         bullet("random_state=42 dipakai agar keempat run (Rating/InSet x SMOTE/tanpa SMOTE) dibandingkan pada kondisi yang sama dan bisa direproduksi.")])
    add([p("Bukti angka - hasil bukan cherry-pick split", "h3")])
    add([p("Pada konfigurasi yang sama (Rating, alpha=2,0, SMOTE k=7), F1-macro test hampir tidak berubah ketika split diganti:")])
    add([table(["Split", "F1-macro test"],
               [["70:30", "0,8935"], ["80:20", "0,8976"], ["90:10", "0,8909"]],
               [4.0 * cm, 4.0 * cm], align_center_cols=(0, 1))])
    add([p("Tabel 2 - Selisih antar split kurang dari 0,007.", "caption")])
    add([p("KALAU PENGUJI MENEKAN", "h3")])
    add([p("Kalau penguji bertanya kenapa tidak memakai cross-validation saja tanpa test set, jawab: CV dipakai untuk memilih konfigurasi, tetapi tetap dibutuhkan satu test set yang belum pernah dipakai untuk memilih model, sebagai saksi akhir yang jujur. Keduanya dipakai, dengan peran yang berbeda.")])

    # Pertanyaan 3
    add([p("Pertanyaan 3 - Mengapa parameter TF-IDF itu?", "h1")])
    add([p("Parameter yang ditetapkan di kode: ngram_range (1, 3), min_df=2, max_df=0,75, sublinear_tf=True, norm='l2'. Semuanya diuji satu faktor demi satu faktor pada tahap M2 (V3), bukan ditebak.")])
    add([p("KALIMAT KUNCI - DIUCAPKAN KE PENGUJI", "h3"), quote("\u201cSetiap parameter TF-IDF diuji satu faktor demi satu faktor, dan yang dipakai adalah yang terbaik menurut CV pada train.\u201d")])
    add([p("ngram_range (1, 3) - unigram + bigram + trigram", "h3")])
    add([bullet("Unigram menangkap kata sentimen tunggal: bagus, jelek, lambat."),
         bullet("Bigram/trigram menangkap frasa dan konteks negasi: tidak bagus, pelayanan jelek, tidak bisa masuk."),
         bullet("Risikonya kosakata membesar dan makin sparse, tetapi min_df=2 mengendalikannya.")])
    add([table(["n-gram", "CV F1-macro tanpa SMOTE", "CV F1-macro dengan SMOTE"],
               [["(1, 1)", "0,8438", "-"], ["(1, 2)", "0,8760", "0,8838"], ["(1, 3)", "0,8834", "0,8890"], ["(2, 2) saja", "0,8068", "-"]],
               [3.0 * cm, 5.0 * cm, 5.0 * cm], align_center_cols=(1, 2))])
    add([p("Tabel 3 - (2, 2) saja kalah karena bigram tanpa unigram kehilangan kata penanda sentimen.", "caption")])
    add([p("min_df=2, max_df=0,75, sublinear, norm L2", "h3")])
    add([bullet("min_df=2: kata yang hanya muncul sekali umumnya typo, nama toko, atau kata sekali pakai, noise, bukan pola. Buktinya: min_df=1 memberi CV 0,8592, min_df=2 memberi 0,8695, min_df=3 memberi 0,8684, min_df=5 memberi 0,8673. Jadi 2 adalah titik puncaknya, setelah itu datar."),
         bullet("max_df=0,75: tujuannya membuang kata yang muncul di lebih dari 75% dokumen karena tidak diskriminatif, mirip stopword. Jujur: secara empiris parameter ini tidak berpengaruh. max_df 0,75 sampai 1,0 hasilnya identik (CV 0,8690), karena setelah stopword removal tidak ada kata yang muncul di lebih dari 75% dokumen. Parameter ini dipertahankan sebagai pengaman, bukan sebagai faktor penentu kemenangan."),
         bullet("sublinear_tf=True: TF diubah menjadi 1 + log(tf), jadi pengulangan kata seperti banget banget banget tidak mendominasi dokumen. Penting untuk ulasan yang repetitif. Buktinya: sublinear=False memberi CV 0,8684, True memberi 0,8695, efeknya kecil, tetapi konsisten dan beralasan secara teori."),
         bullet("norm='l2': menormalisasi panjang dokumen, jadi ulasan pendek dan ulasan panjang bisa dibandingkan. Buktinya: norm='l1' memberi CV 0,7732 (ambruk), norm=None memberi 0,8603, norm='l2' memberi 0,8695."),
         bullet("binary=False (default): bobot TF-IDF dipakai, bukan sekadar ada/tidak ada kata, frekuensi tetap sedikit berpengaruh, tetapi sudah diredam oleh sublinear_tf.")])
    add([p("KALAU PENGUJI MENEKAN - AKUI KETEGANGANNYA", "h3")])
    add([p("Secara teori MultinomialNB mengasumsikan hitungan kata, dan TF-IDF + L2 mendistorsi hitungan itu menjadi bobot ternormalisasi. Itu diakui dalam laporan V3. Tetapi secara empiris pada data ini TF-IDF tetap yang terbaik, dan penelitian ini memang menetapkan untuk tetap memakai TF-IDF.")])

    # Pertanyaan 4
    add([p("Pertanyaan 4 - Mengapa SMOTE k=3?", "h1")])
    add([p("KALIMAT KUNCI - DIUCAPKAN KE PENGUJI", "h3"), quote("\u201ck=3 adalah tetangga terdekat yang paling lokal. Di ruang TF-IDF yang sparse dan berdimensi tinggi, tetangga yang lebih jauh berisiko menyeberang batas kelas.\u201d")])
    add([bullet("SMOTE membuat sampel sintetis dengan interpolasi antara satu sampel minoritas dan salah satu dari k tetangga minoritas terdekatnya. k kecil berarti interpolasi sangat lokal, k besar berarti sampel sintetis bisa dibuat dari tetangga yang sebenarnya sudah bercampur dengan kelas negatif."),
         bullet("sampling_strategy=1,0 berarti kelas diseimbangkan penuh 1:1."),
         bullet("SMOTE bekerja di ruang TF-IDF, bukan pada teks mentah, sampel sintetis adalah vektor hasil interpolasi, bukan ulasan nyata.")])
    add([p("Bukti angka", "h3")])
    add([p("k=3 vs 5 vs 7: selisih CV kurang dari atau sama dengan 0,001, k bukan faktor penentu. Pada V4 (teks NEG scope 2, alpha=2,0, Rating 80:20):")])
    add([table(["SMOTE", "CV 5-fold F1-macro", "F1-macro test"],
               [["k=3", "0,8947", "0,8961"], ["k=7", "0,8931", "0,8985"], ["tanpa SMOTE", "0,6923", "0,7211"]],
               [4.0 * cm, 5.0 * cm, 5.0 * cm], align_center_cols=(1, 2))])
    add([p("Tabel 4 - k=3 dan k=7 praktis seri.", "caption")])
    add([p("KALAU PENGUJI MENEKAN", "h3")])
    add([p("k=3 bukan \u201cterbaik secara unik\u201d. Karena hasilnya seri, dipilih k terkecil: paling sedikit mendistorsi distribusi data asli. Ini tie-break berdasarkan parsimoni, bukan berdasarkan keunggulan yang signifikan, dan itu harus disampaikan apa adanya.")])

    # Pertanyaan 5
    add([p("Pertanyaan 5 - Mengapa SMOTE di dalam pipeline?", "h1")])
    add([p("KALIMAT KUNCI - DIUCAPKAN KE PENGUJI", "h3"), quote("\u201cSMOTE butuh vektor numerik, ia tidak bisa bekerja pada teks mentah. Jadi urutannya harus TF-IDF dulu, baru SMOTE, baru Naive Bayes, dan pipeline menjamin urutan itu.\u201d")])
    add([bullet("Urutan langkahnya adalah TF-IDF -> SMOTE -> MultinomialNB, diimplementasikan sebagai satu imblearn.pipeline.Pipeline."),
         bullet("Pipeline membuat ketiganya satu unit yang bisa direproduksi: satu fit, satu predict, tidak ada langkah manual yang bisa tertukar antar run."),
         bullet("Yang terpenting: pipeline membuat SMOTE di-fit ulang di setiap fold cross-validation, bukan sekali di awal (lihat Pertanyaan 6)."),
         bullet("Saat prediksi, langkah SMOTE otomatis dilewati, model tidak pernah membuat sampel sintetis dari data test."),
         p("Kalau SMOTE diletakkan di luar pipeline, semua langkah itu harus dilakukan manual dan rawan tertukar antar run, misalnya lupa bahwa SMOTE sudah pernah di-fit pada data yang salah.")])

    # Pertanyaan 6
    add([p("Pertanyaan 6 - Mengapa SMOTE hanya di-fit pada train?", "h1")])
    add([p("KALIMAT KUNCI - DIUCAPKAN KE PENGUJI", "h3"), quote("\u201cKarena kalau di-fit sebelum split, informasi test bocor ke train dan metriknya menipu.\u201d")])
    add([bullet("Sampel sintetis SMOTE adalah interpolasi dari sampel nyata. Kalau SMOTE di-fit sebelum split, sampel sintetis di train bisa dibuat dari tetangga yang berasal dari test set, model secara tidak langsung sudah \u201cmelihat\u201d test."),
         bullet("Akibatnya accuracy dan F1 terlihat tinggi, tetapi itu bukan kemampuan generalisasi yang sebenarnya."),
         bullet("Hal yang sama berlaku untuk TF-IDF: vocabulary dan IDF juga hanya di-fit pada train. Di kode, pipeline.fit(X_train, y_train) hanya pernah menerima train, dan cross_val_score meng-clone pipeline baru untuk tiap fold, sehingga fold validasi tidak pernah bocor ke SMOTE maupun ke TF-IDF.")])
    add([p("Salah vs benar", "h3")])
    add([table(["Cara", "Penilaian"],
               [["SMOTE -> split -> train/test", "SALAH - bocor, metrik inflated"],
                ["Split -> SMOTE hanya pada train -> evaluasi pada test murni", "BENAR - dipakai di penelitian ini"]],
               [8.0 * cm, 7.6 * cm])])
    add([p("KALAU PENGUJI MENEKAN", "h3")])
    add([p("Tekankan bahwa ini juga alasan CV dihitung pada train saja: setiap fold divalidasi oleh data yang tidak pernah dipakai untuk membuat sampel sintetis maupun untuk menghitung IDF.")])

    # Pertanyaan 7
    add([p("Pertanyaan 7 - Mengapa MultinomialNB alpha=2,0?", "h1")])
    add([p("KALIMAT KUNCI - DIUCAPKAN KE PENGUJI", "h3"), quote("\u201cAlpha adalah smoothing Laplace. Tanpa smoothing, satu kata yang belum pernah muncul di sebuah kelas membuat probabilitas seluruh dokumen menjadi nol, dan alpha=2,0 adalah puncak grid, bukan default 1,0.\u201d")])
    add([p("Rumusnya: P(kata|kelas) = (count + alpha) / (total + alpha x V), dengan V = ukuran kosakata. Alpha besar berarti smoothing lebih kuat: distribusi kata lebih datar, model kurang overfit pada kata langka atau typo yang hanya muncul di satu kelas.")])
    add([p("Bukti angka - dengan SMOTE, alpha=2,0 adalah puncak", "h3")])
    add([table(["alpha", "CV F1-macro (V3, SMOTE k=3, (1, 3))", "CV F1-macro (V4 B2, SMOTE k=3)"],
               [["0,02", "0,8777", "0,8826"], ["0,50", "0,8837", "0,8920"], ["1,00", "0,8847", "0,8941"], ["2,00", "0,8864", "0,8947"]],
               [2.5 * cm, 6.5 * cm, 6.5 * cm], align_center_cols=(1, 2))])
    add([p("Tabel 5 - Kenaikan alpha menaikkan CV secara monoton sampai 2,0, lalu mencapai plateau. Alpha 0,03 memberi CV V3 0,8778, praktis sama dengan alpha 0,02.", "caption")])
    add([p("Bukti angka - tanpa SMOTE, alpha besar justru ambruk", "h3")])
    add([table(["alpha (tanpa SMOTE, (1, 3))", "CV F1-macro", "Recall positif"],
               [["0,02 - 0,03 (terbaik tanpa SMOTE)", "0,8690", "sekitar 0,69"],
                ["1,00", "0,7590", "0,4715"], ["1,50", "0,7029", "0,3679"], ["2,00", "0,6580", "0,2798"]],
               [6.0 * cm, 3.5 * cm, 3.5 * cm], align_center_cols=(1, 2))])
    add([p("Tabel 6 - Tanpa SMOTE, smoothing besar menenggelamkan kelas minoritas.", "caption")])
    add([p("Penjelasannya: pada kelas minoritas yang tipis (962 dokumen positif), smoothing besar menenggelamkan kata-kata diskriminatif positif sampai distribusinya hampir seragam, model nyaris tidak berani memprediksi positif. Setelah SMOTE menyeimbangkan kelas, smoothing besar baru berfungsi sebagaimana mestinya: meredam noise, bukan menenggelamkan kelas.")])
    add([p("KALAU PENGUJI MENEKAN - KEJUJURAN YANG PALING PENTING DI BAGIAN INI", "h3")])
    add([p("Di proyek final, alpha=2,0 dipakai untuk keempat run agar perbandingan adil. Artinya angka tanpa SMOTE (F1-macro 0,7211 Rating) adalah angka dengan alpha yang dioptimalkan untuk rezim SMOTE, bukan angka terbaik yang bisa dicapai tanpa SMOTE. Kalau alpha dioptimasi per kondisi, gap SMOTE akan mengecil. Itu disengaja, demi mengisolasi efek SMOTE. Sampaikan ini sebelum penguji menemukannya sendiri.")])

    # Pertanyaan 8
    add([p("Pertanyaan 8 - Mengapa evaluasinya hanya itu?", "h1")])
    add([p("Yang dipakai: accuracy, precision, recall, dan F1-macro (per kelas dan macro), 5-fold CV F1-macro pada train, dan confusion matrix pada test.")])
    add([p("KALIMAT KUNCI - DIUCAPKAN KE PENGUJI", "h3"), quote("\u201cKarena accuracy saja menipu pada data tidak seimbang. Model yang memprediksi semua ulasan sebagai negatif saja sudah mendapat accuracy 81,8%.\u201d")])
    add([bullet("Accuracy dilaporkan karena mudah dipahami, tetapi tidak pernah dipakai sendirian."),
         bullet("Precision / recall per kelas menunjukkan di mana letak masalahnya: pada run terbaik, recall negatif 0,9745 tetapi recall positif hanya 0,7876. Model jauh lebih sering melewatkan positif daripada negatif."),
         bullet("F1-macro adalah metrik utama: rata-rata F1 kedua kelas dengan bobot sama, jadi kelas minoritas tidak tenggelam oleh mayoritas. Inilah yang menjawab rumusan masalah."),
         bullet("5-fold CV pada train menguji stabilitas, bukan keberuntungan satu split: CV 0,8947 \u00b1 0,0082 untuk Rating+SMOTE. Di V3, pemilihan konfigurasi memakai 10-fold CV, dan hasilnya konsisten (CV10 0,8942 vs CV5 0,8947), jadi 5-fold di final sudah cukup."),
         bullet("Confusion matrix menunjukkan asimetri galat: 41 false negative vs 22 false positive pada run terbaik, dan dari sinilah ditemukan bahwa rating 4 adalah blocker (hanya 36,7% benar).")])
    add([p("Bukti angka - baseline \u201csemua negatif\u201d", "h3")])
    add([table(["Pelabelan", "Accuracy jika semua diprediksi negatif", "Recall positif"],
               [["Rating (4.314 / 5.276)", "81,8%", "0"], ["InSet (4.438 / 5.377)", "82,5%", "0"]],
               [5.0 * cm, 6.0 * cm, 3.0 * cm], align_center_cols=(1, 2))])
    add([p("Mengapa tidak ROC-AUC / log-loss?", "h3")])
    add([bullet("Penelitian ini memakai Naive Bayes sebagai hard classifier, bukan ranker atau model probabilitas terkalibrasi. AUC mengukur ranking dan bisa terlihat bagus padahal F1 positifnya buruk."),
         bullet("AUC bisa ditambahkan sebagai metrik pelengkap, tetapi tidak mengubah kesimpulan.")])
    add([p("KALAU PENGUJI MENEKAN - AKUI KETERBATASANNYA", "h3")])
    add([p("Tidak ada uji signifikansi statistik formal (misalnya McNemar atau paired t-test antar fold). Yang ada baru simpangan baku CV sebagai ukuran ketidakpastian. Itu keterbatasan yang patut diakui, dan bisa menjadi saran penelitian lanjutan.")])

    # Lembar hafalan
    add([p("Lembar hafalan angka kunci", "h1")])
    add([p("Halaman-halaman ini berisi semua angka yang dipakai di jawaban-jawaban di atas. Hafalkan tabel pertama, tabel-tabel lainnya adalah cadangan kalau penguji bertanya lebih dalam.")])
    add([p("Empat run perbandingan", "h3")])
    add([table(["Pelabelan", "SMOTE", "n", "CV 5-fold", "Accuracy", "F1-macro"],
               [["Rating", "dengan", "5.276", "0,8947", "0,9403", "0,8961"],
                ["Rating", "tanpa", "5.276", "0,6923", "0,8788", "0,7211"],
                ["InSet", "dengan", "5.377", "0,8409", "0,9126", "0,8492"],
                ["InSet", "tanpa", "5.377", "0,5942", "0,8550", "0,6051"]],
               [2.2 * cm, 1.8 * cm, 1.6 * cm, 2.6 * cm, 2.2 * cm, 2.2 * cm], align_center_cols=(1, 2, 3, 4, 5))])
    add([p("SMOTE menaikkan F1-macro: Rating +0,175, InSet +0,244.")])
    add([p("Dataset dan split", "h3")])
    add([table(["Item", "Angka"],
               [["Total setelah preprocessing", "5.579 ulasan"],
                ["Rating biner (netral 303 dibuang)", "5.276 (962 positif / 4.314 negatif)"],
                ["InSet biner (netral 202 dibuang)", "5.377 (939 positif / 4.438 negatif)"],
                ["Train / test Rating (80:20, rs=42)", "4.220 / 1.056 (193 positif di test)"],
                ["Split lain - F1-macro test", "70:30 = 0,8935, 80:20 = 0,8976, 90:10 = 0,8909"],
                ["Baseline semua-negatif", "Rating 81,8%, InSet 82,5%"]],
               [6.5 * cm, 9.1 * cm])])
    add([p("Parameter final", "h3")])
    add([table(["Parameter", "Nilai"],
               [["TF-IDF", "word (1, 3), min_df=2, max_df=0,75, sublinear, L2"],
                ["SMOTE", "k=3, sampling_strategy=1,0, di dalam pipeline, train only"],
                ["Model", "MultinomialNB, alpha=2,0"],
                ["Evaluasi", "Accuracy, precision, recall, F1-macro, CV 5-fold, confusion matrix"]],
               [3.0 * cm, 12.6 * cm])])
    add([p("Bukti grid (CV F1-macro)", "h3")])
    add([table(["Yang diuji", "Hasil kunci"],
               [["n-gram tanpa SMOTE", "(1, 1) 0,8438, (1, 2) 0,8760, (1, 3) 0,8834, (2, 2) 0,8068"],
                ["n-gram dengan SMOTE", "(1, 2) 0,8838, (1, 3) 0,8890"],
                ["min_df", "1 -> 0,8592, 2 -> 0,8695, 3 -> 0,8684, 5 -> 0,8673"],
                ["max_df / sublinear / norm", "max_df 0,75-1,0 identik, sublinear T 0,8695 vs F 0,8684, norm l1 0,7732, None 0,8603, l2 0,8695"],
                ["alpha dengan SMOTE k=3", "0,02 -> 0,8777, 0,5 -> 0,8837, 1,0 -> 0,8847, 2,0 -> 0,8864"],
                ["alpha tanpa SMOTE", "0,02-0,03 -> 0,8690, 1,0 -> 0,7590, 2,0 -> 0,6580 (recall positif 0,2798)"],
                ["SMOTE k=3 vs k=7 (V4 B2)", "k=3: CV 0,8947 / F1 0,8961, k=7: CV 0,8931 / F1 0,8985 - seri"]],
               [4.5 * cm, 11.1 * cm])])
    add([p("Run terbaik - confusion matrix", "h3")])
    add([p("[[841, 22], [41, 152]] - 41 FN vs 22 FP")])
    add([p("Rating 4 di test", "h3")])
    add([p("Hanya 36,7% benar - blocker utama")])
    add([p("KALIMAT PENUTUP - KALAU PENGUJI MENANYAKAN KESELURUHAN", "h2")])
    add([p("Semua parameter dipilih berdasarkan cross-validation pada data train, bukan berdasarkan skor test. Test set tetap menjadi saksi yang belum pernah dipakai untuk memilih model.")])
    add([p("Sumber angka: outputs/comparison.csv (4 run final), results_mnb.csv (V3, 159 run), results_v4_tfidf_neg.csv (V4, 272 run), dan REPORT-MNB.md / REPORT-V4-TFIDF-NEG.md.")])

    doc.build(story)
    print("built", OUT)


if __name__ == "__main__":
    build()
