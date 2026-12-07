# Hướng Dẫn Phong Cách & Form Chuẩn Báo Cáo LaTeX

Tài liệu này tổng hợp toàn bộ quy chuẩn định dạng, cấu trúc LaTeX, phong cách trình bày, văn phong và các mẫu code (templates) đang áp dụng trong thư mục `report/`. Bạn có thể dùng trực tiếp file này làm **chuẩn thống nhất cho các thành viên trong nhóm** hoặc **tái sử dụng cho các báo cáo học thuật/toán ứng dụng khác**.

---

## 1. Cấu trúc thư mục chuẩn

Tổ chức theo dạng module (tách file theo chương/mục) giúp dễ chia việc theo thành viên và tránh xung đột khi sửa chung:

```text
report/
├── main.tex                 # File gốc: preamble, trang bìa, danh mục, ghép chương
├── symbols.tex              # Danh mục ký hiệu toán học, chữ viết tắt và thuật ngữ
├── reference.tex            # Gọi lệnh in Tài liệu tham khảo
├── reference.bib            # Dữ liệu trích dẫn BibLaTeX (dùng backend=biber)
├── chapters/                # Nội dung từng chương / mục lớn
│   ├── chap1_tong_quan.tex
│   ├── chap2_1_...tex
│   ├── chap2_2_...tex
│   ├── chap2_3_...tex
│   └── chap3_ket_luan.tex
├── pictures/                # Hình ảnh phân nhóm theo thư mục chủ đề
│   ├── logo_hus.png
│   ├── background/
│   └── qualitative_analysis/
└── build/                   # Chứa file phụ (.aux, .log, .bbl, .toc, ...)
```

> **Lưu ý cấu hình VS Code (LaTeX Workshop):**
>
> - Cấu hình `"latex-workshop.latex.outDir": "%DIR%/build"` để toàn bộ file phụ đi vào `build/`, giữ thư mục source sạch.
> - Trình biên dịch bắt buộc có bước **`biber`** (chuỗi chuẩn: `pdflatex -> biber -> pdflatex -> pdflatex`) vì tài liệu tham khảo dùng `biblatex` với `backend=biber`.

---

## 2. Quy chuẩn định dạng & trình bày (`main.tex`)

### 2.1. Khổ giấy, font chữ và bố cục trang

| Thành phần               | Quy chuẩn đang dùng                                                     | Lệnh LaTeX                                                          |
| :------------------------- | :------------------------------------------------------------------------- | :------------------------------------------------------------------- |
| Document class             | `article` (tùy biến thành cấp Chương)                              | `\documentclass{article}`                                          |
| Ngôn ngữ & mã hóa      | UTF-8, bảng mã T5, `babel` tiếng Việt                                | `inputenc`, `fontenc[T5]`, `babel[vietnamese]`                 |
| Font chữ & cỡ chữ       | **Times New Roman**, **13pt**                                  | `\usepackage{mathptmx}`, `\usepackage[fontsize=13pt]{scrextend}` |
| Khổ giấy & lề nội dung | A4 (`21 x 29.7 cm`), Trái `2.5cm`, Phải `2cm`, Dưới `2.5cm`    | `geometry`                                                         |
| Lề trang bìa             | Trên `2.6cm`, Dưới `2.6cm`, Trái `2.8cm`, Phải `2.8cm`        | `\newgeometry{...}` $\rightarrow$ `\restoregeometry`           |
| Thụt đầu dòng          | `1.27cm` (kể cả đoạn đầu tiên sau tiêu đề)                     | `\setlength{\parindent}{1.27cm}` + `\usepackage{indentfirst}`    |
| Giãn dòng                | `1.5` (riêng trong bảng giảm xuống `1.14`–`1.18`)               | `\linespread{1.5}`                                                 |
| Dàn trang dọc            | Không tự kéo giãn khoảng trắng giữa các đoạn                     | `\raggedbottom`                                                    |
| Header / Footer            | Trái: *Tên báo cáo rút gọn* (in nghiêng); Footer phải: số trang | `fancyhdr`, `\setlength{\headheight}{16pt}`                      |

### 2.2. Quy tắc đánh số trang (3 giai đoạn)

1. **Trang bìa & Mục lục:** Ẩn số trang (`titlepage` và `\pagenumbering{gobble}` trong `\begingroup ... \endgroup`).
2. **Các trang Danh mục** (Hình ảnh, Bảng biểu, Ký hiệu & Thuật ngữ): Số **La Mã in hoa** (`I, II, III, ...`) bằng `\pagenumbering{Roman}` và `\setcounter{page}{1}`.
3. **Nội dung chính** (từ Chương 1 đến hết Tài liệu tham khảo): Số **Ả Rập** (`1, 2, 3, ...`) bằng `\pagenumbering{arabic}` và `\setcounter{page}{1}`.

### 2.3. Phân cấp tiêu đề & đánh số

- `\section{...}` $\rightarrow$ **`Chương 1.`**, **`Chương 2.`**, ... (luôn đặt `\clearpage` trước mỗi chương mới).
- `\subsection{...}` $\rightarrow$ **`1.1.`**, **`1.2.`**, **`2.1.`**, ...
- `\subsubsection{...}` $\rightarrow$ **`2.1.1.`**, **`2.1.2.`**, ...
- `\subsubsection*{...}`: Dùng cho tiểu mục không cần đánh số (VD: *Mục tiêu nghiên cứu*, *Các giả thiết cơ bản của mô hình*).
- `\paragraph{...}`: Dùng để chia ý nhỏ hoặc các bước giải toán (VD: `\paragraph{a. ...}`, `\paragraph{Bước 1. ...}`, `\paragraph{1. ...}`).
- **Hình & Bảng:** Đánh số theo chương (`Hình 1.1`, `Bảng 2.1`), reset bộ đếm khi sang `\section` mới.
- **Caption:** Căn giữa, in nghiêng (`justification=centering, font=it`), đặt **bên dưới** cho cả hình và bảng (`\captionsetup[table]{position=bottom}`).
- **Danh sách liệt kê (`enumitem`):**
  - `itemize` cấp 1 dùng dấu gạch ngang `--`, cấp 2 dùng dấu cộng `+`.
  - Thụt lề thống nhất: `\begin{itemize}[leftmargin=1.5cm]` hoặc `\begin{enumerate}[leftmargin=1.5cm]`.
  - Mở đầu mỗi ý bằng cụm từ khóa in đậm có dấu hai chấm: `\item \textbf{Từ khóa:} Nội dung...`

---

## 3. Phong cách hành văn & tổ chức nội dung

### 3.1. Giọng văn học thuật

- **Ngôi xưng thống nhất:**
  - Dùng **"nhóm"** khi nói về hướng tiếp cận, quyết định mô hình hóa hoặc kết quả nhóm thực hiện (*"nhóm lựa chọn..."*, *"nhóm tiến hành phân tích..."*, *"nhóm thu được..."*).
  - Dùng **"ta"** khi dẫn giải các phép biến đổi toán học (*"ta có..."*, *"thay vào phương trình, ta được..."*, *"từ đó, ta xác định được..."*).
  - **Tránh** trộn lẫn "chúng em", "tôi", "mình".
- **Diễn đạt:** Rõ ràng, khách quan, ưu tiên câu văn súc tích, dễ hiểu; tránh viết câu quá dài hoặc dịch thô cứng từ tiếng Anh.
- **Thuật ngữ chuyên ngành:**
  - Giữ các thuật ngữ chuẩn quốc tế đã liệt kê ở `symbols.tex` (*saddle-node*, *cusp point*, *hysteresis*, *Holling loại III*, *Level I/II/III*) và giải thích ngắn bằng tiếng Việt ở lần đầu xuất hiện (VD: *hysteresis, hay hiện tượng trễ*).
  - Tên khoa học sinh học luôn in nghiêng (VD: `\textit{Choristoneura fumiferana}`).

### 3.2. Cấu trúc mạch văn chuẩn của một mục (`\subsection` / `\subsubsection`)

Mỗi mục nên đi theo 4 bước để báo cáo có dòng chảy mượt mà:

1. **Dẫn nhập ngắn (1 đoạn):** Liên kết từ mục trước, nêu rõ mục này giải quyết câu hỏi hoặc bước phân tích nào.
2. **Triển khai chi tiết:** Chia bước rõ ràng bằng `\paragraph{...}`, trình bày công thức, bảng hoặc hình minh họa.
3. **Diễn giải ý nghĩa:** Sau mọi phương trình/hình/bảng đều có đoạn phân tích ý nghĩa toán học và ý nghĩa thực tiễn/sinh thái. Không bao giờ đặt hình, bảng hay công thức đứng trơ trọi mà không giới thiệu trước và nhận xét sau.
4. **Chốt ý & chuyển tiếp (1–2 câu):** Tóm lược kết quả chính đạt được và dẫn tự nhiên sang mục/chương kế tiếp.

---

## 4. Quy ước kỹ thuật & Các lưu ý quan trọng (Tránh lỗi hay gặp)

### 4.1. Đặt nhãn (`\label`) và tham chiếu chéo

Luôn dùng tiền tố tiếng Anh `snake_case` thống nhất và đặt dấu nối không ngắt dòng `~` trước số tham chiếu:

| Đối tượng         | Tiền tố `\label`    | Cách viết tham chiếu trong văn bản                    |
| :-------------------- | :---------------------- | :--------------------------------------------------------- |
| Phương trình / Hệ | `eq:...`              | `phương trình~\eqref{eq:...}`, `hệ~\eqref{eq:...}` |
| Hình ảnh            | `fig:...`             | `Hình~\ref{fig:...}`                                    |
| Bảng biểu           | `tab:...`             | `Bảng~\ref{tab:...}`                                    |
| Chương / Mục       | `sec:...` (nếu cần) | `Chương~1`, `Mục~2.2`                               |

> **Lưu ý:** Luôn đặt `\label{...}` **ngay sau** `\caption{...}` (hoặc `\captionof{table}{...}`). Nếu đặt trước caption, LaTeX sẽ tham chiếu nhầm sang số Chương/Mục.

### 4.2. Hình ảnh & Bảng biểu

- **Luôn có tiêu đề ngắn trong `[...]` cho `\caption`:**
  `\caption[Tiêu đề ngắn gọn cho Danh mục]{Tiêu đề đầy đủ hiển thị dưới hình/bảng \cite{...}.}`
  Giúp trang *Danh mục hình ảnh / Danh mục bảng biểu* gọn gàng và không chứa mã trích dẫn.
- **Vị trí hình/bảng:** Dùng tùy chọn `[H]` (từ gói `float`) để neo hình/bảng đúng vị trí văn bản đang thảo luận.
- **Phong cách bảng biểu:**
  - Bảng nội dung dùng chuẩn học thuật **`booktabs`** (`\toprule`, `\midrule`, `\bottomrule`, **không kẻ đường dọc `|`**). Chỉ riêng bảng danh sách sinh viên trên trang bìa mới kẻ khung `|l|c|` và `\hline`.
  - Bảng nhiều chữ dùng `\small`, `\linespread{1.15}\selectfont`, `\renewcommand{\arraystretch}{1.22}` đến `1.35`, tách các hàng bằng `\addlinespace[4pt]` hoặc `[5pt]`.
- **Cẩn thận bộ đếm `table` khi dùng `longtable` / `longtable*`:**
  - Môi trường `longtable` **tự động tăng bộ đếm `table` thêm 1**, ngay cả khi không có `\caption`!
  - Vì vậy, sau mỗi bảng không đánh số (như 2 bảng trong `symbols.tex`) hoặc ngay trước `\captionof{table}` dùng kèm `longtable*`, **bắt buộc** chèn dòng `\addtocounter{table}{-1}` để số thứ tự các bảng sau không bị nhảy cóc.
- **Tên file ảnh:** Nên đặt không dấu, không khoảng trắng (`snake_case.png`, VD: `ecological_interaction.png`). Tránh đặt tên tiếng Việt có dấu cách như `Sơ đồ tương tác...png` để không gặp lỗi khi đổi máy/compiler.

### 4.3. Quy ước cột Đơn vị & Công thức toán học

- **Thống nhất cột Đơn vị (trong `symbols.tex` và mọi bảng tham số):**
  - Dùng tiếng Anh khoa học, **viết thường toàn bộ** (lowercase), không trộn lẫn hoa/thường hay Việt/Anh:
    - Không thứ nguyên: `dimensionless`
    - Thời gian / nghịch đảo thời gian: `year`, `$\text{year}^{-1}$`
    - Đơn vị mật độ / tỉ lệ: `larvae/acre`, `branches/acre`, `larvae/branch`, `larvae/acre/year`, `$\text{larva}^{-1}$`
- **Phương trình toán học:**
  - Phương trình cần đánh số/tham chiếu: `equation`; biến đổi trung gian: `equation*`.
  - Phương trình cốt lõi / kết quả chính: đóng khung bằng `\boxed{ ... }`.
  - Giải thích ý nghĩa thành phần trực tiếp trên phương trình: dùng `\underbrace{...}_{\text{...}}`.
  - Chỉ số là chữ văn bản phải bọc trong `\text{...}`: viết `R_{\text{up}}`, `Q_{\text{cusp}}` (không viết `R_{up}`).
  - Giữ dấu chấm câu (`.` hoặc `,`) cuối phương trình đúng theo ngữ pháp câu tiếng Việt.
- **Tránh lỗi ký tự Unicode với `pdflatex`:**
  - Khi copy công thức/chữ từ PDF hoặc Word, tránh để lọt dấu trừ Unicode `−` (U+2212) hoặc dấu gạch nối lạ.
  - Trong LaTeX dùng `-` cho dấu trừ toán học, `--` cho khoảng số (`25--40`, `Ludwig--Jones--Holling`), và `---` cho gạch nối dài giải thích trong câu.

### 4.4. Trích dẫn & Tài liệu tham khảo (`biblatex` + `biber`)

- Trích dẫn nguồn: `\cite{Key}` hoặc nhiều nguồn `\cite{Key1,Key2}`.
- Trích dẫn rõ trang/hình/phương trình: `\cite[tr.~316]{Ludwig1978}`, `\cite[tr.~44, Hình~17]{COSEWIC2016}`, `\cite[tr.~317, phương trình~(2)]{Ludwig1978}`.
- Trong `reference.bib`:
  - Tên tổ chức ở trường `author` phải bọc 2 lớp ngoặc nhọn: `author = {{Natural Resources Canada}}`.
  - Từ viết tắt hoặc danh từ riêng cần giữ nguyên chữ in hoa trong `title` phải bọc ngoặc nhọn: `title = {{COSEWIC} Assessment ... in {Canada}}`.
- Trong `reference.tex`: Hiện đang dùng `\nocite{*}` (hiển thị tất cả nguồn trong `.bib`). Nếu chỉ muốn hiển thị các nguồn thực sự được `\cite` trong bài, hãy xóa/comment dòng `\nocite{*}`.

---

## 5. Form mẫu chuẩn (Copy-Paste Templates)

### 5.1. Mẫu `main.tex` (Form chung cho báo cáo mới)

```latex
\documentclass{article}
\usepackage[utf8]{inputenc}
\usepackage[T5]{fontenc}
\usepackage[fontsize=13pt]{scrextend}
\usepackage{indentfirst}
\usepackage{multirow}
\usepackage{longtable}
\usepackage{array}
\usepackage{booktabs}
\usepackage[vietnamese]{babel}
\usepackage[paperheight=29.7cm, paperwidth=21cm, right=2cm, left=2.5cm, bottom=2.5cm]{geometry}
\usepackage{mathptmx}
\usepackage{graphicx}
\usepackage{float}
\usepackage{tikz}
\usetikzlibrary{calc}
\raggedbottom

% Việt hóa tên các danh mục
\addto\captionsvietnamese{%
    \renewcommand{\contentsname}{Mục lục}%
    \renewcommand{\listfigurename}{Danh mục hình ảnh}%
    \renewcommand{\listtablename}{Danh mục bảng biểu}%
}

% Header, danh sách, mục lục, toán học
\usepackage{fancyhdr}
\usepackage{enumitem}
\setlist[itemize,1]{label=--}
\setlist[itemize,2]{label=+}
\usepackage{tocloft}
\usepackage{amssymb,amsfonts,amsmath}
\usepackage{csquotes}
\setquotestyle{english}
\usepackage{needspace}
\usepackage{url}

% Giãn cách trong mục lục & danh mục
\setlength{\cftbeforesecskip}{10pt}
\setlength{\cftbeforesubsecskip}{4pt}
\setlength{\cftbeforesubsubsecskip}{2pt}
\setlength{\headheight}{16pt}
\setlength{\cftbeforefigskip}{10pt}
\setlength{\cftbeforetabskip}{10pt}

% Thụt đầu dòng & giãn dòng toàn văn bản
\setlength{\parindent}{1.27cm}
\linespread{1.5}

% Header & Footer
\pagestyle{fancy}
\tocloftpagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\textit{<TÊN RÚT GỌN CỦA BÁO CÁO>}}
\fancyhead[C]{}
\fancyhead[R]{}
\fancyfoot[R]{\thepage}

% Caption
\usepackage{caption}
\captionsetup{justification=centering, font=it}
\captionsetup[table]{position=bottom}

% Hyperref
\usepackage{hyperref}
\hypersetup{
    colorlinks=true,
    linkcolor=black,
    citecolor=blue,
    urlcolor=blue
}

% Tài liệu tham khảo (biblatex + biber)
\usepackage[backend=biber, style=ieee, language=english, autolang=none]{biblatex}
\appto\bibsetup{\raggedright}
\DeclareLanguageMapping{vietnamese}{english}
\addbibresource{reference.bib}

% Đánh số Hình và Bảng theo Chương (1.1, 1.2, 2.1, ...)
\makeatletter
\@addtoreset{figure}{section}
\@addtoreset{table}{section}
\makeatother
\renewcommand{\thefigure}{\arabic{section}.\arabic{figure}}
\renewcommand{\thetable}{\arabic{section}.\arabic{table}}

% Tiền tố "Hình " và "Bảng " trong Danh mục
\renewcommand{\cftfigpresnum}{Hình\ }
\renewcommand{\cftfigaftersnum}{.}
\setlength{\cftfignumwidth}{4.8em}
\renewcommand{\cfttabpresnum}{Bảng\ }
\renewcommand{\cfttabaftersnum}{.}
\setlength{\cfttabnumwidth}{4.8em}

% Định dạng cấp Chương / Mục
\renewcommand{\thesection}{Chương \arabic{section}.}
\renewcommand{\thesubsection}{\arabic{section}.\arabic{subsection}.}
\renewcommand{\thesubsubsection}{\arabic{section}.\arabic{subsection}.\arabic{subsubsection}.}
\setlength{\cftsecnumwidth}{5.5em}
\setlength{\cftsubsecnumwidth}{2.2em}
\setlength{\cftsubsubsecnumwidth}{3.0em}

\begin{document}

% ==================== TRANG BÌA ====================
\begin{titlepage}
\newgeometry{top=2.6cm, bottom=2.6cm, left=2.8cm, right=2.8cm}
\begin{tikzpicture}[overlay, remember picture]
\draw[line width=2.5pt]
    ($ (current page.north west) + (2.0cm, -2.0cm) $)
    rectangle
    ($ (current page.south east) + (-2.0cm, 2.0cm) $);
\draw[line width=0.8pt]
    ($ (current page.north west) + (2.15cm, -2.15cm) $)
    rectangle
    ($ (current page.south east) + (-2.15cm, 2.15cm) $);
\end{tikzpicture}

\begin{center}
    TRƯỜNG ĐẠI HỌC KHOA HỌC TỰ NHIÊN \\[0.3cm]
    \textbf{\fontsize{15pt}{18pt}\selectfont KHOA TOÁN - CƠ - TIN HỌC}

    \vspace{0.6cm}
    \includegraphics[width=0.32\linewidth]{pictures/logo_hus.png}

    \vspace{0.8cm}
    \textbf{\fontsize{20pt}{24pt}\selectfont BÁO CÁO}

    \vspace{0.8cm}
    {\fontsize{17pt}{23pt}\selectfont\bfseries
    <DÒNG 1 TÊN ĐỀ TÀI IN HOA>\\
    <DÒNG 2 TÊN ĐỀ TÀI IN HOA>\par}
\end{center}

\vspace{0.8cm}
\begin{center}
\begin{table}[H]
\renewcommand{\arraystretch}{1.4}
\centering
\begin{tabular}{|l|c|}
    \hline
    \textbf{Sinh viên thực hiện} & \textbf{Mã sinh viên} \\
    \hline
    \fontsize{13pt}{16pt}\selectfont <Họ và Tên 1> & <MSSV 1> \\
    \fontsize{13pt}{16pt}\selectfont <Họ và Tên 2> & <MSSV 2> \\
    \hline
\end{tabular}
\end{table}

\vfill
{\fontsize{13pt}{16pt}\selectfont Hà Nội, <dd/mm/yyyy>}
\end{center}
\restoregeometry
\end{titlepage}

% ==================== MỤC LỤC (ẨN SỐ TRANG) ====================
\begingroup
\pagenumbering{gobble}
\tableofcontents
\clearpage
\endgroup

% ==================== CÁC DANH MỤC (SỐ LA MÃ) ====================
\pagenumbering{Roman}
\setcounter{page}{1}

\phantomsection
\addcontentsline{toc}{section}{Danh mục hình ảnh}
\listoffigures
\clearpage

\phantomsection
\addcontentsline{toc}{section}{Danh mục bảng biểu}
\listoftables
\clearpage

\input{symbols}
\clearpage

% ==================== NỘI DUNG CHÍNH (SỐ Ả RẬP) ====================
\pagenumbering{arabic}
\setcounter{page}{1}

\input{chapters/chap1_tong_quan}

\clearpage
\section{<Tên Chương 2>}
\input{chapters/chap2_1_...}
\input{chapters/chap2_2_...}

\clearpage
\input{chapters/chap3_ket_luan}

\clearpage
\input{reference}

\end{document}
```

---

### 5.2. Mẫu header cho từng file chương (`chapters/chapX_...tex`)

```latex
% ==============================================================================
% CHƯƠNG X - MỤC X.Y: <TIÊU ĐỀ IN HOA>
% Người phụ trách: <Họ và Tên>
% ==============================================================================

\subsection{<Tiêu đề mục>}

<Đoạn mở đầu dẫn nhập từ mục/chương trước...>

\subsubsection{<Tiêu đề tiểu mục>}

\paragraph{1. <Tiêu đề bước/ý nhỏ>:}
<Nội dung triển khai...>
```

---

### 5.3. Mẫu chèn Hình ảnh

#### a. Hình đơn

```latex
% --- HÌNH X.Y: MÔ TẢ NGẮN ---
\begin{figure}[H]
    \centering
    \includegraphics[width=0.86\textwidth]{pictures/<thu_muc>/<ten_anh>.png}
    \caption[<Tiêu đề ngắn cho Danh mục>]{<Tiêu đề đầy đủ kèm nguồn \cite{...}.>}
    \label{fig:<ten_nhan>}
\end{figure}
```

#### b. Cụm 3 hình song song bằng `minipage`

```latex
\begin{figure}[H]
    \centering
    \begin{minipage}[b]{0.32\textwidth}
        \centering
        \includegraphics[width=\linewidth,height=3.6cm,keepaspectratio]{pictures/<anh_1>.jpeg}\\[4pt]
        {\footnotesize (a) <Chú thích ảnh a>}
    \end{minipage}\hfill
    \begin{minipage}[b]{0.32\textwidth}
        \centering
        \includegraphics[width=\linewidth,height=3.6cm,keepaspectratio]{pictures/<anh_2>.jpeg}\\[4pt]
        {\footnotesize (b) <Chú thích ảnh b>}
    \end{minipage}\hfill
    \begin{minipage}[b]{0.32\textwidth}
        \centering
        \includegraphics[width=\linewidth,height=3.6cm,keepaspectratio]{pictures/<anh_3>.jpeg}\\[4pt]
        {\footnotesize (c) <Chú thích ảnh c>}
    \end{minipage}
    \caption[<Tiêu đề ngắn cho Danh mục>]{<Tiêu đề đầy đủ của cả cụm hình \cite{...}.>}
    \label{fig:<ten_nhan>}
\end{figure}
```

---

### 5.4. Mẫu Bảng biểu (`booktabs`)

#### a. Bảng gọn trong 1 trang (`table`)

```latex
% --- BẢNG X.Y: MÔ TẢ NGẮN ---
\begin{table}[H]
    \centering
    \small
    \renewcommand{\arraystretch}{1.35}
    \setlength{\tabcolsep}{5pt}
    \begin{tabular}{@{}
        >{\centering\arraybackslash}p{2.5cm}
        >{\centering\arraybackslash}p{2.8cm}
        >{\raggedright\arraybackslash}p{8.5cm}
        @{}}
        \toprule
        \textbf{Cột 1} & \textbf{Cột 2} & \textbf{Cột 3} \\
        \midrule
        <Giá trị 1> & <Giá trị 2> & <Mô tả 1.> \\
        \addlinespace[5pt]
        <Giá trị 3> & <Giá trị 4> & <Mô tả 2.> \\
        \bottomrule
    \end{tabular}
    \caption[<Tiêu đề ngắn cho Danh mục>]{<Tiêu đề đầy đủ của bảng.>}
    \label{tab:<ten_nhan>}
\end{table}
```

#### b. Bảng dài có thể ngắt trang (`longtable*` + `captionof`)

```latex
{\small
\linespread{1.15}\selectfont
\renewcommand{\arraystretch}{1.22}
\setlength{\LTpre}{6pt}
\setlength{\LTpost}{2pt}
\begin{longtable*}{@{}
    >{\raggedright\arraybackslash}p{2.6cm}
    >{\raggedright\arraybackslash}p{5.7cm}
    >{\raggedright\arraybackslash}p{7.2cm}
    @{}}
    \toprule
    \textbf{Cột 1} & \textbf{Cột 2} & \textbf{Cột 3} \\
    \midrule
    \endhead
    \bottomrule
    \endfoot

    \textbf{Mục 1} & <Nội dung...> & <Nội dung...> \\
    \addlinespace[4pt]
    \textbf{Mục 2} & <Nội dung...> & <Nội dung...> \\
\end{longtable*}
}
\addtocounter{table}{-1}
\nopagebreak\vspace{-2pt}
\captionof{table}[<Tiêu đề ngắn cho Danh mục>]{<Tiêu đề đầy đủ của bảng.>}
\label{tab:<ten_nhan>}
\vspace{8pt}
```

---

### 5.5. Mẫu Công thức toán học cốt lõi

```latex
\begin{equation}
    \boxed{
    \frac{dB}{dt}
    =
    \underbrace{r_B B\left(1-\frac{B}{K_B}\right)}_{\text{Tăng trưởng tự nhiên}}
    -
    \underbrace{\beta\frac{B^2}{\alpha^2+B^2}}_{\text{Sâu bị thiên địch tiêu thụ}}
    }
    \label{eq:ten_phuong_trinh}
\end{equation}
```

---

### 5.6. Mẫu Danh mục ký hiệu & thuật ngữ (`symbols.tex`)

```latex
\phantomsection
\section*{Danh mục ký hiệu, chữ viết tắt và thuật ngữ}
\addcontentsline{toc}{section}{Danh mục ký hiệu, chữ viết tắt và thuật ngữ}

\subsection*{1. Danh mục ký hiệu toán học}

{\small
\linespread{1.15}\selectfont
\renewcommand{\arraystretch}{1.22}
\begin{longtable}{@{} >{\centering\arraybackslash}p{2.7cm} >{\raggedright\arraybackslash}p{9.2cm} >{\raggedright\arraybackslash}p{3.4cm} @{}}
    \toprule
    \textbf{Ký hiệu} & \textbf{Ý nghĩa} & \textbf{Đơn vị} \\
    \midrule
    \endfirsthead
    \toprule
    \textbf{Ký hiệu} & \textbf{Ý nghĩa} & \textbf{Đơn vị} \\
    \midrule
    \endhead
    \bottomrule
    \endfoot

    \multicolumn{3}{@{}l}{\textit{\textbf{Nhóm ký hiệu 1}}} \\*[2pt]
    $x(t)$ & Mô tả biến $x$ & dimensionless \\
    $r$ & Tốc độ tăng trưởng & $\text{year}^{-1}$ \\[4pt]
    \hline\noalign{\vskip 4pt}

    \multicolumn{3}{@{}l}{\textit{\textbf{Nhóm ký hiệu 2}}} \\*[2pt]
    $K$ & Sức chứa môi trường & units/area \\
\end{longtable}
\addtocounter{table}{-1}
}
```

---

## 6. Checklist rà soát trước khi xuất PDF nộp bài

- [ ] Đã biên dịch đủ chu trình `pdflatex -> biber -> pdflatex -> pdflatex` (không còn `[?]` hay `??` ở trích dẫn và tham chiếu).
- [ ] Số trang đúng 3 giai đoạn: Bìa & Mục lục (ẩn) $\rightarrow$ Danh mục (La Mã `I, II, ...`) $\rightarrow$ Chương 1 trở đi (Ả Rập `1, 2, ...`).
- [ ] Số thứ tự Hình (`1.1, 1.2, 2.1, ...`) và Bảng (`1.1, 1.2, 2.1, ...`) liên tục, không bị nhảy cóc do quên `\addtocounter{table}{-1}` sau `longtable`.
- [ ] Mọi `\caption` đều có tiêu đề ngắn `[...]` và `\label` đặt sau `\caption`.
- [ ] Mọi ký hiệu xuất hiện trong bài đều đã khai báo trong `symbols.tex`, cột đơn vị đồng nhất kiểu viết thường tiếng Anh (`dimensionless`, `year`, ...).
- [ ] Không có lỗi tràn lề ngang (*Overfull `\hbox`*) ở công thức dài hoặc bảng nhiều cột.
- [ ] Toàn bộ file phụ nằm gọn trong `build/`, thư mục gốc chỉ chứa mã nguồn `.tex`, `.bib` và tài liệu cần thiết.
