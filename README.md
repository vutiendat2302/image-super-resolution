<div align="center">

# Khảo sát và Thực nghiệm các Phương pháp Tăng Độ phân giải Ảnh

**Single Image Super-Resolution (SISR): Nội suy Truyền thống (Nearest, Bilinear, Bicubic, Lanczos) & Học sâu (SRCNN)**

[![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.11%20%7C%20Tesla%20T4-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)](https://pytorch.org/)
[![LaTeX](https://img.shields.io/badge/LaTeX-Report%20%26%20Beamer-008080?style=flat-square&logo=latex&logoColor=white)](report/main.tex)
[![Kaggle](https://img.shields.io/badge/Kaggle-Notebook-20BEFF?style=flat-square&logo=kaggle&logoColor=white)](https://www.kaggle.com/code/tiendatvu23/image-super-resolution)
[![Dataset](https://img.shields.io/badge/Dataset-DIV2K%20%7C%20Set5%20%7C%20Set14%20%7C%207%20Domains-40B5A4?style=flat-square)](https://www.kaggle.com/datasets/tiendatvu23/isr-test-sets)
[![Institution](https://img.shields.io/badge/VNU--HUS-Applied%20Mathematics-0A4D8C?style=flat-square)](https://hus.vnu.edu.vn/)

<p>
  <a href="#01--tổng-quan-dự-án">01 Tổng quan</a> •
  <a href="#02--phương-pháp--kiến-trúc">02 Phương pháp</a> •
  <a href="#03--kết-quả-thực-nghiệm-nổi-bật">03 Kết quả</a> •
  <a href="#04--hướng-dẫn-chạy-nhanh">04 Chạy nhanh</a> •
  <a href="#05--dữ-liệu-thực-nghiệm">05 Dữ liệu</a> •
  <a href="#06--cấu-trúc-dự-án">06 Cấu trúc</a> •
  <a href="#07--nhóm-thực-hiện--tài-liệu-tham-khảo">07 Nhóm &amp; Tham khảo</a>
</p>

</div>

---

<table>
  <tr>
    <td align="center" width="25%"><strong>35.066 dB / 0.9395</strong><br/><sub>SRCNN cao nhất trên Set5 (×2, Gauss)</sub></td>
    <td align="center" width="25%"><strong>+3.132 dB</strong><br/><sub>Độ lợi PSNR tối đa của SRCNN vs Bicubic (Set5 ×2)</sub></td>
    <td align="center" width="25%"><strong>100 / 100 ảnh</strong><br/><sub>Lanczos thắng Bicubic trên DIV2K val (×2)</sub></td>
    <td align="center" width="25%"><strong>0.8514 SSIM</strong><br/><sub>Bilinear bền nhất trên ảnh nhiễu (σ = 10)</sub></td>
  </tr>
</table>

---

## 01 · Tổng quan dự án

Dự án nghiên cứu bài toán **Single Image Super-Resolution (SISR)** — khôi phục ảnh có độ phân giải cao ($\widehat{\mathbf{X}}$) từ một ảnh đầu vào độ phân giải thấp ($\mathbf{Y}_{\mathrm{LR}}$) ở hai hệ số phóng đại **$\times 2$** và **$\times 4$**. Báo cáo hệ thống hóa cơ sở toán học, triển khai thực nghiệm thống nhất và đối chiếu trực tiếp hai hướng tiếp cận: **Nội suy truyền thống** (công thức cố định) và **Học sâu** (học ánh xạ phi tuyến đầu–cuối từ dữ liệu).

[Đọc báo cáo PDF](report/build/main.pdf) · [Xem Slide Beamer](slide/build/main.pdf) · [Mở Notebook Kaggle](https://www.kaggle.com/code/tiendatvu23/image-super-resolution) · [Hướng dẫn Prism](report/PRISM.md)

### Mục tiêu nghiên cứu cốt lõi

1. **Hệ thống hóa 4 phương pháp nội suy truyền thống:** Phân tích nguyên lý, vùng lân cận và hiện tượng tạo giả (*Aliasing, Blurring, Ringing*) của **Nearest Neighbor**, **Bilinear**, **Bicubic** và **Lanczos**.
2. **Triển khai & giải mã SRCNN:** Huấn luyện 6 mô hình **SRCNN 9–1–5** ($64$–$32$) trên tập DIV2K (70,000 iterations), trực quan hóa bộ lọc lớp đầu và bản đồ đặc trưng để lý giải cơ chế học từ dữ liệu.
3. **Đánh giá tác động của bộ lọc suy giảm:** Khảo sát 3 bộ lọc tiền xử lý (**Gauss $\sigma=0{,}55$**, **Trung bình $3\times 3$**, **Trung vị $3\times 3$**) trước khi giảm mẫu Bicubic.
4. **Thực nghiệm đa lĩnh vực & điều kiện khắc nghiệt:** Mở rộng kiểm thử trên **206 ảnh thuộc 7 lĩnh vực** (Y tế, Giao thông, Văn bản, Kiến trúc, Thiên nhiên, Vệ tinh, Đồ họa) cùng kịch bản ảnh mờ và ảnh nhiễu Gaussian ($\sigma_n = 10$).

---

## 02 · Phương pháp & Kiến trúc

### Quy trình thực nghiệm thống nhất

Mọi phương pháp đều nhận **cùng ảnh LR đầu vào** và được chấm điểm **PSNR / SSIM trên kênh độ sáng $Y$** (không gian màu YCbCr) sau khi **cắt bỏ $6$ pixel mỗi cạnh** để bảo đảm vùng đối chiếu đồng nhất với tích chập không đệm của SRCNN:

```mermaid
flowchart LR
    HR["Ảnh HR gốc<br/>(Modcrop theo s)"] --> FLT["Lọc tiền xử lý<br/>Gauss / Trung bình / Trung vị"]
    FLT --> LR["Ảnh LR<br/>(Giảm mẫu Bicubic ×2, ×4)"]
    LR --> TRAD["4 Phương pháp Nội suy<br/>Nearest · Bilinear · Bicubic · Lanczos"]
    LR --> CNN["Tiền phóng Bicubic<br/>→ Mạng SRCNN (9-1-5)"]
    TRAD --> EVAL["Đánh giá kênh Y (bỏ biên 6 px)<br/>PSNR · SSIM · Thời gian chạy"]
    CNN --> EVAL
```

### Tóm tắt 5 phương pháp khảo sát

| Nhóm | Phương pháp | Vùng lân cận / Kiến trúc | Cơ chế chính | Đánh đổi đặc trưng |
| :--- | :--- | :---: | :--- | :--- |
| **Nội suy** | **Nearest Neighbor** | $1$ điểm | Sao chép điểm gần nhất | Nhanh nhất; răng cưa nặng (*staircase*) |
| **Nội suy** | **Bilinear** | $2\times 2$ | Nội suy tuyến tính 2 chiều | Mượt, **bền với nhiễu**; làm mờ cạnh |
| **Nội suy** | **Bicubic** | $4\times 4$ | Đa thức bậc 3 ($a = -0{,}5$ / $-1{,}0$) | Cân bằng nét – tốc độ; chuẩn nền cho SRCNN |
| **Nội suy** | **Lanczos** | $2r\times 2r$ | Cửa sổ $\mathrm{sinc}(t)\mathrm{sinc}(t/r)$ | **Nét nhất trên ảnh sạch**; nhạy nhiễu & *ringing* |
| **Học sâu** | **SRCNN** | 3 lớp Conv ($9$–$1$–$5$) | Trích đặc trưng $\to$ Ánh xạ phi tuyến $\to$ Tái tạo | **Vượt trội PSNR/SSIM**; học đầu–cuối ~8K tham số |

---

## 03 · Kết quả thực nghiệm nổi bật

### 1. Đối chiếu SRCNN với Bicubic (kênh $Y$, cắt biên 6 px)

| Tập dữ liệu | Bộ lọc | $\times 2$ Bicubic (PSNR / SSIM) | $\times 2$ SRCNN (PSNR / SSIM) | $\times 4$ Bicubic (PSNR / SSIM) | $\times 4$ SRCNN (PSNR / SSIM) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **DIV2K (100)** | Gauss ($\sigma=0{,}55$) | 31.737 / 0.8892 | **33.531 / 0.9200** | 27.986 / 0.7695 | **28.716 / 0.7935** |
| **DIV2K (100)** | Trung bình ($3\times 3$) | 30.756 / 0.8642 | **33.252 / 0.9106** | 27.841 / 0.7641 | **28.696 / 0.7921** |
| **DIV2K (100)** | Trung vị ($3\times 3$) | 31.202 / 0.8722 | **32.696 / 0.9039** | 27.921 / 0.7671 | **28.625 / 0.7907** |
| **Set5 (5)** | Gauss ($\sigma=0{,}55$) | 32.850 / 0.9193 | **35.066 / 0.9395** | 28.280 / 0.8067 | **29.392 / 0.8274** |
| **Set14 (14)** | Gauss ($\sigma=0{,}55$) | 29.675 / 0.8507 | **31.482 / 0.8934** | 26.000 / 0.6991 | **26.780 / 0.7298** |

### 2. Đối chiếu 4 phương pháp nội suy truyền thống (tham số tối ưu $a=-1{,}0$, $r=9/10$)

- **Trên 3 tập chuẩn:** **Lanczos** đứng đầu toàn bộ $18$ tổ hợp (tập $\times$ hệ số $\times$ bộ lọc), vượt Bicubic từ $+0{,}134$ đến $+0{,}455\text{ dB}$ ở $\times 2$ và thắng **100/100 ảnh** trên DIV2K validation.
- **Tác động của bộ lọc:** Lọc **Gauss** giữ thông tin tốt nhất ($|\Delta Y|=1{,}25$ trên `DIV2K 0801`), tiếp theo là **Trung vị** ($1{,}76$, dễ đứt nét mảnh) và **Trung bình** ($2{,}57$, nhòe cạnh mạnh nhất).
- **Ảnh nhiễu thực tế (`DIV2K 0801`, $\sigma_n = 10$):** Khi có nhiễu cộng trên LR, trọng số âm của Lanczos khuếch đại nhiễu khiến PSNR tụt **$-3{,}779\text{ dB}$**, trong khi **Bilinear** chỉ giảm $-1{,}253\text{ dB}$ và giữ **SSIM cao nhất ($0{,}8514$)**.

---

## 04 · Hướng dẫn chạy nhanh

### Chạy Notebook trên Kaggle

1. Mở [notebook trên Kaggle](https://www.kaggle.com/code/tiendatvu23/image-super-resolution) hoặc nhập tệp `source/image-super-resolution.ipynb`.
2. Gắn [DIV2K Dataset](https://www.kaggle.com/datasets/joe1995/div2k-dataset); notebook tự động tải [ISR Test Sets](https://www.kaggle.com/datasets/tiendatvu23/isr-test-sets) qua `kagglehub`.
3. Chọn GPU (**Tesla T4**; PyTorch 2.11.0, NumPy 2.1.3, Pillow 13.0.0, scikit-image 0.25.2) và giữ `SCALES = (2, 4)`, `BORDER = 6`, `TEST_LIMIT = None`.
4. Chạy tuần tự từ đầu đến cuối; đối chiếu kết quả xuất ra tại `summary/per_image.csv`, `summary/per_domain.csv` và `summary/config.json`.

### Biên dịch Báo cáo & Slide LaTeX

Yêu cầu TeX Live (hỗ trợ tiếng Việt `T5`/`babel`), BibTeX và `latexmk`. Chạy từ thư mục gốc:

```bash
# Biên dịch báo cáo (pdfLaTeX + BibTeX) -> report/build/main.pdf
(cd report && latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build main.tex)

# Biên dịch slide (XeLaTeX) -> slide/build/main.pdf
(cd slide && latexmk -xelatex -interaction=nonstopmode -halt-on-error -outdir=build main.tex)
```

---

## 05 · Dữ liệu thực nghiệm

| Bộ dữ liệu | Số ảnh | Vai trò trong thực nghiệm |
| :--- | :---: | :--- |
| **DIV2K** (Train / Val) | 800 / 100 | Huấn luyện SRCNN, dò tham số $(a, r)$ và đánh giá ảnh tự nhiên 2K |
| **Set5 & Set14** | 5 & 14 | Kiểm thử chuẩn độc lập ngoài tập huấn luyện |
| **Custom30** | 30 | Khảo sát ban đầu và chọn ca minh họa (Y tế, Đời sống, Ảnh mờ, Ảnh nhiễu) |
| **Tập mở rộng (7 lĩnh vực)** | 206 / 210 | 28 Giao thông · 28 Văn bản · 30 Y tế · 30 Kiến trúc · 30 Thiên nhiên · 30 Vệ tinh · 30 Đồ họa |

*(Dữ liệu gốc và tệp kết quả CSV dung lượng lớn được lưu trữ ngoài Git.)*

---

## 06 · Cấu trúc dự án

```text
image-super-resolution/
├── source/
│   └── image-super-resolution.ipynb   # Notebook cài đặt, dò tham số, benchmark & đo latency
├── report/
│   ├── main.tex                       # Tệp gốc báo cáo (3 chương, bố cục chuẩn HUS)
│   ├── premaer.tex                    # Preamble, định dạng bảng/hình & header/footer
│   ├── sections/                      # Nội dung từng chương (00-tom-tat → 03-4-ket-luan)
│   ├── images/                        # Hình minh họa, biểu đồ hội tụ & kết quả trực quan
│   └── references.bib                 # Cơ sở dữ liệu tài liệu tham khảo BibTeX
├── slide/
│   ├── main.tex                       # Bài trình chiếu Beamer (Madrid + seahorse)
│   ├── *.tex                          # Các phần nội dung (Bicubic, Bilinear, Lanczos, SC, SRCNN)
│   └── images/                        # Hình bài báo gốc & biểu đồ từ notebook
└── docs/                              # Tài liệu và bài báo tham khảo PDF
```

---

## 07 · Nhóm thực hiện & Tài liệu tham khảo

### Thành viên thực hiện — Trường ĐHKHTN, ĐHQGHN (VNU-HUS)

| Sinh viên | Mã sinh viên | Đơn vị |
| :--- | :---: | :--- |
| **Lê Thành Công** | `23000100` | Khoa Toán – Cơ – Tin học |
| **Vũ Tiến Đạt** | `23000111` | Khoa Toán – Cơ – Tin học |
| **Phạm Thu Huyền** | `23000126` | Khoa Toán – Cơ – Tin học |

### Tài liệu tham khảo chính

- **Dong et al. (2016)** — *Image Super-Resolution Using Deep Convolutional Networks*, IEEE TPAMI.
- **Getreuer (2011)** — *Linear Methods for Image Interpolation*, Image Processing On Line (IPOL).
- **Keys (1981)** — *Cubic Convolution Interpolation for Digital Image Processing*, IEEE TASSP.
- **Agustsson & Timofte (2017)** — *NTIRE 2017 Challenge on Single Image Super-Resolution: Dataset and Study*, CVPRW.
- **Bevilacqua et al. (2012)** & **Zeyde et al. (2010)** — Bộ ảnh kiểm thử chuẩn *Set5* và *Set14*.
