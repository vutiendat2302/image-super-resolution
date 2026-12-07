# BÀN GIAO BỐI CẢNH DỰ ÁN — IMAGE SUPER-RESOLUTION

> **Cập nhật lần cuối:** 07/12/2026  
> **Mục đích:** Tài liệu bàn giao đầy đủ bối cảnh dự án để người tiếp nhận hoặc một phiên AI mới có thể nắm trọn phạm vi, quy chuẩn, kiến trúc kho mã nguồn, trạng thái hiện tại của báo cáo/notebook/dữ liệu và bắt tay vào triển khai ngay mà không bị lệch hướng.

---

## 1. Thông tin tổng quan & Phân công thực tế

- **Tên đề tài (Tiếng Việt):** *Khảo sát và thực nghiệm các phương pháp tăng độ phân giải ảnh*
- **Tên đề tài (Tiếng Anh):** *Survey and Experimental Evaluation of Image Super-Resolution Methods*
- **Đơn vị:** Trường Đại học Khoa học Tự nhiên (HUS) — Khoa Toán - Cơ - Tin học (ngày trên trang bìa: `Hà Nội, 19/11/2026`).
- **Kho dự án:** `/home/datbritget/Documents/image-super-resolution`
- **Thành viên và phân công thực tế:**
  | Thành viên | MSSV | Vai trò thực tế hiện tại |
  |---|---|---|
  | **Vũ Tiến Đạt** | `23000111` | Phụ trách **EDSR**, **nhóm nội suy cổ điển** (`Bilinear`, `Bicubic`, `Lanczos-3`, tiếp nhận lại từ Phạm Thu Huyền), tái cấu trúc báo cáo tổng hợp, viết notebook benchmark chung, cập nhật slide & làm demo. |
  | **Lê Thành Công** | `23000100` | Phụ trách **SRCNN** (đã hoàn tất 4 file nội dung báo cáo SRCNN). |
  | **Phạm Thu Huyền** | `23000126` | Ban đầu được giao nhóm nội suy cổ điển; phần việc đã bàn giao lại cho Vũ Tiến Đạt triển khai. |

---

## 2. Phạm vi đã khóa & Nguyên tắc bất biến (Hard Constraints)

Mọi thay đổi tiếp theo **bắt buộc** tuân thủ các nguyên tắc sau:

1. **Khóa cứng 5 phương pháp trong phạm vi thực nghiệm:**
   - Nhóm nội suy cổ điển (3): **`Bilinear`**, **`Bicubic`** (Keys $a = -0.5$), **`Lanczos-3`** ($a = 3$).
   - Nhóm Deep Learning (2): **`SRCNN`** (`9–1–5`), **`EDSR Baseline`** (16 Residual Block, 64 kênh đặc trưng).
   - Các kiến trúc khác (`VDSR`, `ESPCN`, `FSRCNN`, `SRGAN`, `SwinIR`, ...) **chỉ nhắc ở mức bối cảnh / liên hệ tài liệu**, không đưa vào bảng benchmark chính trừ khi người dùng yêu cầu mở rộng rõ ràng.
2. **Cấm sửa 4 file SRCNN gốc của Lê Thành Công (0 byte chỉnh sửa):**
   - `report/sections/03-phuong-phap-srcnn.tex`
   - `report/sections/04-huan-luyen.tex`
   - `report/sections/05-thuc-nghiem.tex`
   - `report/sections/06-danh-gia.tex`
   - Mọi điều chỉnh cấp đề mục (`\chapter` $\to$ `\subsection`, `\section` $\to$ `\subsubsection`, `\subsection` $\to$ `\paragraph`) đều được bọc cục bộ trong `report/main.tex` bằng `\begingroup ... \endgroup`.
3. **Tuyệt đối không bịa số liệu thực nghiệm hay tài liệu tham khảo:**
   - Mọi ô kết quả chưa chạy thực nghiệm thật ở `Bảng 3.2` và `Bảng 3.3` giữ dấu `"--"`.
   - Mọi trích dẫn mới phải có nguồn xác thực (ưu tiên 6 PDF toàn văn trong `docs/` và ghi rõ số trang/mục/hình/bảng).
4. **Tách biệt tuyệt đối tập huấn luyện và tập kiểm thử:**
   - Huấn luyện/chọn checkpoint trên **DIV2K train** (`0001–0780` cập nhật trọng số, `0781–0800` chọn checkpoint).
   - Đánh giá trên **DIV2K validation** (`0801–0900`), **Set5** (5 ảnh), **Set14** (14 ảnh), và **Custom30** (30 ảnh đa lĩnh vực) — tuyệt đối không trộn ảnh test vào train.
5. **Quy chuẩn trình bày báo cáo LaTeX đã chốt với người dùng:**
   - Cấu trúc **3 chương cân đối** trên lớp `\documentclass[12pt,a4paper]{article}` (theo `REPORT_STYLE_GUIDE.md` và phong cách `spruce_budworm`).
   - Font **Latin Modern (`lmodern`)** cỡ `12pt` + `microtype`; màu link/mục lục: `srcnnblue` (`RGB 30,79,121`) và `srcnnred` (`RGB 190,45,45`).
   - Hệ thống trích dẫn: **`biblatex` + `biber`** (`style=ieee`, `autolang=none`).
   - Thứ tự phần đầu & đánh số trang:
     - Trang bìa: ẩn số trang.
     - **Tóm tắt** (đặt **trước** Mục lục): `I`.
     - **Mục lục**: ẩn số trang hoàn toàn; mục lục hiển thị liên tục `I -> II -> III -> IV -> 1`.
     - **Danh mục hình ảnh** (`II`), **Danh mục bảng biểu** (`III`), **Danh mục ký hiệu, chữ viết tắt và thuật ngữ** (`IV`): **chỉ in số La Mã ở trang đầu của mỗi danh mục**; các trang tràn giữ header nhưng để trống footer (`frontnopage` vs. `mainpage`).
     - **Chương 1 $\to$ Tài liệu tham khảo:** số Ả Rập `1, 2, 3, ...`.
   - Bảng biểu ở các chương mới bắt buộc dùng **`longtable`** đứng đúng vị trí, tự động lặp header khi sang trang và **không thêm ghi chú `(Tiếp theo)` / `(Xem tiếp trang sau)`**.
   - Văn phong & thuật ngữ: dùng thẳng tên tiếng Anh cho phương pháp và thuật ngữ kỹ thuật (`Bilinear`, `Bicubic`, `Lanczos`, `SRCNN`, `EDSR`, `Deep Learning`, `Batch Normalization`, `Residual Block`, `Residual Scaling`, `Global Skip Connection`, `MeanShift`, `PixelShuffle`, `ringing`, `aliasing`, `texture`...) — không dịch gượng rồi mở ngoặc lặp lại.

---

## 3. Bản đồ kho dự án (Repository Map)

```text
image-super-resolution/
├── AGENTS.md                        # Quy tắc dự án & định hướng dùng skills học thuật
├── REPORT_STYLE_GUIDE.md            # Quy chuẩn trình bày và LaTeX của báo cáo
├── HANDOFF.md                       # Nhật ký bàn giao các hạng mục hoàn thành đợt 04/12/2026
├── PROJECT_CONTEXT.md               # (File này) Bản bàn giao toàn bộ bối cảnh hiện tại
├── .agents/skills/                  # Các skill học thuật cục bộ (ml-paper-writing, citation-management, ...)
├── docs/
│   ├── *.pdf                        # 6 bài báo gốc toàn văn (Keys 1981, Thévenaz 2000, Getreuer 2011,
│   │                                #   Lim 2017 EDSR, Jahnavi 2024, Li 2024 Survey)
│   └── superpowers/plans/
│       └── 2026-12-02-div2k-kaggle-notebook.md   # Bản kế hoạch kỹ thuật chi tiết cho notebook Kaggle
├── report/                          # Báo cáo LaTeX chính (hiện biên dịch ra 51 trang, 11 MB)
│   ├── main.tex                     # File gốc kết nối trang bìa, danh mục, 3 chương & tài liệu tham khảo
│   ├── premaer.tex                  # Preamble, gói lệnh, mainpage/frontnopage, \safeincludegraphics
│   ├── title.tex                    # Trang bìa khung đôi TikZ chuẩn HUS (tiêu đề 2 dòng 15.5pt)
│   ├── references.tex               # Khai báo thông tin trường, khoa, tiêu đề, sinh viên, ngày
│   ├── symbols.tex                  # Danh mục ký hiệu, chữ viết tắt và thuật ngữ
│   ├── references.bib               # 12 tài liệu tham khảo đã xác minh
│   ├── build/main.pdf               # Bản PDF biên dịch gần nhất (04/12/2026, 51 trang)
│   ├── sections/                    # 11 file nội dung đang dùng (đã dọn sạch 6 file thừa cũ)
│   └── pictures/                    # Logo, 12 hình SRCNN gốc & 4 thư mục ảnh theo chương
├── source/
│   ├── image-super-resolution.ipynb # Notebook Kaggle hoàn chỉnh (67 cells) cho toàn bộ pipeline ×2
│   └── test/                        # 3 bộ ảnh kiểm thử HR đã chuẩn hóa
│       ├── Set5/                    # 5 ảnh benchmark chuẩn (828 KB)
│       ├── Set14/                   # 14 ảnh benchmark chuẩn (4.8 MB)
│       └── Custom30/                # 30 ảnh HR đa lĩnh vực (45 MB) + metadata.csv
└── slide/                           # Slide Beamer (chưa cập nhật từ 19/11, còn thiếu EDSR & kết quả)
```

> **Lưu ý về Git:** Repo hiện mới có 1 commit khởi tạo (`Initial commit`), gần như toàn bộ thư mục làm việc đang ở trạng thái untracked/working tree — cần cân nhắc commit theo từng mốc ổn định (chú ý cân nhắc dung lượng `source/test/Custom30` 45 MB và `report/build/main.pdf` 11 MB trước khi push).

---

## 4. Trạng thái chi tiết từng hạng mục

### 4.1. Báo cáo LaTeX (`report/`) — Đã hoàn thiện khung & lý thuyết, đang chờ số liệu thật

**Cấu trúc 3 chương trong `report/main.tex`:**
- **Tóm tắt:** `report/sections/00-tom-tat-tong-hop.tex`
- **Chương 1. Giới thiệu:** `report/sections/chap1_gioi_thieu.tex` (`1.1`–`1.4`)
- **Chương 2. Cơ sở lý thuyết:**
  - `2.1.` `report/sections/chap2_1_nen_tang_chung.tex` (Nyquist–Shannon, RGB/YCbCr, MSE/L1/L1+SSIM Loss, PSNR/SSIM/Time)
  - `2.2.` `report/sections/chap2_2_truyen_thong.tex` (`Bilinear`, `Bicubic`, `Lanczos`, bảng so sánh lý thuyết)
  - `2.3.` `report/sections/03-phuong-phap-srcnn.tex` *(nguyên bản của Công)*
  - `2.4.` `report/sections/chap2_5_edsr.tex` (EDSR Lim et al., 2017: bỏ Batch Normalization, Residual Scaling $0.1$, Global Skip, PixelShuffle, Baseline vs. Full, transfer $\times 2 \to \times 4$)
- **Chương 3. Thực nghiệm và kết quả đánh giá:**
  - `3.1`–`3.5`: `report/sections/chap3_1_thiet_lap_so_sanh.tex` (đã đồng bộ chặt với giao thức D0–D3 của notebook `source/image-super-resolution.ipynb`, gồm `Bảng 3.1` phân chia dữ liệu, sơ đồ TikZ `fig:eval_pipeline`, ảnh thật `div2k_0801_lr_preview.png`, khung `Bảng 3.2` benchmark 5 phương pháp và `Bảng 3.3` khảo sát loss EDSR)
  - `3.6.` `report/sections/04-huan-luyen.tex` *(nguyên bản của Công — hiển thị tiêu đề "Dữ liệu và quy trình huấn luyện SRCNN")*
  - `3.7.` `report/sections/05-thuc-nghiem.tex` *(nguyên bản của Công — "Phân tích thực nghiệm SRCNN")*
  - `3.8.` `report/sections/06-danh-gia.tex` *(nguyên bản của Công — "Đánh giá và thảo luận về SRCNN")*
  - `3.9.` `report/sections/chap3_8_ket_luan.tex` (Thảo luận tổng hợp, kết luận, hạn chế & hướng phát triển)

**Tài liệu tham khảo (`report/references.bib`) — 12 mục:**
- 6 PDF gốc trong `docs/`: `keys1981cubic`, `thevenaz2000interpolation`, `getreuer2011linear`, `lim2017edsr`, `jahnavi2024comparative`, `li2024survey`.
- 5 bài được phần SRCNN của Công trích dẫn: `dong2016srcnn`, `kim2016vdsr`, `shi2016espcn`, `ledig2017srgan`, `cui2014deep`.
- 1 bài chuẩn SSIM dùng ở Chương 3: `wang2004ssim`.

**Trạng thái hình ảnh trong `report/pictures/`:**
- **Đã có đầy đủ và đã biên dịch vào PDF (51 trang):**
  - `logo_hus.png`
  - **12 hình gốc bài báo SRCNN** (`fig01-overview.png`, `fig02-architecture.png`, `fig05-filters.png`, `fig06-feature-maps.png`, `fig07-filter-size.png`, `fig08-three-vs-four-layers.png`, `fig09-depth.png`, `fig10-convergence.png`, `fig11-dnc.png`, `fig12-speed-quality.png`, `fig13-color-filters.png`, `fig14-visual-comparison.png`)
  - `chap1_intro/sisr_lr_to_hr.png` (1 ảnh)
  - `chap2_traditional/` (6 ảnh: `bilinear_diagram.png`, `bilinear_frequency_response.png`, `bilinear_butterfly_hr.png`, `bilinear_butterfly_blur.png`, `bicubic_grid_4x4.png`, `lanczos_kernel_a2_a3_a4.png`)
  - `chap2_edsr/` (3 ảnh trích 300 DPI từ Lim 2017: `edsr_resblock_comparison.png`, `edsr_architecture.png`, `edsr_pretrain_transfer.png`)
  - `chap3_experiments/div2k_0801_lr_preview.png` (ảnh thật xuất từ cell tạo LR trong notebook)
  - Sơ đồ `fig:eval_pipeline` đã vẽ trực tiếp bằng **TikZ** trong `chap3_1_thiet_lap_so_sanh.tex` (không cần file PNG rời).
- **3 hình Chương 3 còn chờ sinh từ lượt chạy thực nghiệm thật** (đang bọc bằng `\IfFileExists{...}{...}{}` nên biên dịch hiện tại không báo lỗi và sẽ **tự động hiện** khi thả đúng tên file PNG vào `report/pictures/chap3_experiments/`):
  1. `psnr_ssim_time_chart.png` — Biểu đồ PSNR/SSIM theo thời gian suy luận (tự sinh bởi Mục 6.7 của notebook).
  2. `visual_comparison_5methods.png` — Lưới so sánh trực quan LR, 5 phương pháp SR và HR (tự sinh bởi Mục 6.6 của notebook).
  3. `edsr_loss_curves.png` — Đường hội tụ EDSR theo hàm mất mát `MSE` vs. `L1` vs. `L1 + SSIM` (nhánh mở rộng ablation).

---

### 4.2. Notebook thực nghiệm Kaggle (`source/image-super-resolution.ipynb`) — Đã viết xong 67 cells, chờ chạy full trên Kaggle

Notebook được xây dựng bám sát kế hoạch tại `docs/superpowers/plans/2026-12-02-div2k-kaggle-notebook.md`:

- **Môi trường Kaggle đã xác nhận trong log Cell `[3]`:** Python `3.13.16`, PyTorch `2.11.0+cu130`, `NVIDIA Tesla T4` (`cuda:0`, Kaggle cấp 2× T4 16 GB nhưng cấu hình chạy ổn định trên 1 GPU trước).
- **Biến điều khiển chính (Cell `[3]`):**
  - `ACTION`: `"smoke"` (mặc định kiểm thử nhanh) | `"train_srcnn"` (huấn luyện SRCNN và xuất `best.pt`) | `"evaluate"` (chạy benchmark).
  - `PROFILE`: `"pilot"` (5 ảnh đầu) | `"full"` (toàn bộ tập).
  - `SCALE = 2`, `SEED = 42`.
  - `EVAL_DATASET`: `"div2k"` | `"set5"` | `"set14"` | `"self_collected"`.
  - `OUTPUT_ROOT = Path("/kaggle/working/isr")`.
- **Giao thức suy giảm & chấm điểm thống nhất (`Pillow synthetic LR`, khác MATLAB bicubic gốc của DIV2K):**
  - 4 ca suy giảm trên cùng ảnh HR sau `modcrop`:
    - **D0 (Sạch):** Bicubic downsampling $\times 2$.
    - **D1 (Mờ):** Gaussian blur $\sigma = 1.2$ px trên lưới HR $\to$ Bicubic $\times 2$.
    - **D2 (Nhiễu):** Bicubic $\times 2 \to$ cộng nhiễu Gaussian $\sigma = 10/255$ trên LR 8-bit.
    - **D3 (Mờ + nhiễu):** Blur ($\sigma=1.2$) $\to$ Bicubic $\times 2 \to$ cộng nhiễu Gaussian $\sigma = 10/255$ (dùng cùng mẫu nhiễu theo SHA-256 seed với D2 để cô lập tác động của bước làm mờ).
  - 2 chế độ đầu vào: **RGB** (chấm cả PSNR/SSIM trên RGB lẫn kênh $Y$ giới hạn theo ITU-R BT.601) và **Grayscale** (chấm trực tiếp trên 1 kênh độ sáng toàn dải).
  - Bỏ biên `shave = 2` px mỗi cạnh; SSIM dùng cửa sổ Gaussian $11\times 11$, $\sigma = 1.5$, `use_sample_covariance=False`.
  - Đối chiếu SHA-256 đầu vào LR để đảm bảo cả 5 phương pháp nhận cùng một mảng điểm ảnh.
- **Cấu trúc 6 mục của notebook:**
  1. **Mục 1:** Thiết lập, kiểm tra môi trường & cấu hình (`ACTION`, `PROFILE`, `EVAL_DATASET`).
  2. **Mục 2:** Đọc DIV2K & `make_lr_cases` tạo D0–D3.
  3. **Mục 3:** Triển khai tách 2 trục trên NumPy (CPU) cho `Bilinear`, `Bicubic` (Keys $a=-0.5$), `Lanczos-3`, kèm hàm đo `psnr_rgb`, `ssim_rgb`, `psnr_y_or_gray`, `ssim_y_or_gray`.
  4. **Mục 4:** `SRCNN 9–1–5` (kênh $Y$, valid conv với padding biên 6, Cb/Cr phóng Bicubic), chuẩn bị patch DIV2K (`0001–0780` train, `0781–0800` chọn checkpoint), đo thử 10/100 update, huấn luyện 5.000 bước (Adam `1e-4`, batch 4, MSE Loss, đánh giá mỗi 500 bước), lưu `best.pt`, thử trên ảnh `0801`.
  5. **Mục 5:** `EDSR Baseline ×2` (16 ResBlock, 64 kênh, `EDSRMeanShift`, Global Skip, PixelShuffle), nạp checkpoint công bố của tác giả `edsr_baseline_x2-1bc95232.pt`, suy luận theo ô (tiling có halo), thử trên ảnh `0801`.
  6. **Mục 6:** Vòng benchmark đầy đủ:
     - `6.1`–`6.2`: Pilot (5 ảnh = 200 dòng) & Full (`DIV2K val` 100 ảnh = 4.000 dòng; `Set5` = 200 dòng; `Set14` = 560 dòng; `Custom30` = 1.200 dòng), xuất `per_image_metrics.csv`, `summary_metrics.csv` và bảng chênh lệch ghép cặp.
     - `6.3`–`6.4`: Hướng dẫn & chạy cho `Set5`, `Set14`, `Custom30`.
     - `6.5`: Đo độ trễ suy luận (`measure_latency`, median theo ảnh sau warm-up, đồng bộ CUDA) và đếm số tham số học được (`latency.csv`).
     - `6.6`: Xuất lưới trực quan 5 phương pháp (`visual_comparison_5methods.png`).
     - `6.7`: Tổng hợp `report_quality.csv` và xuất biểu đồ `psnr_ssim_time_chart.png` dùng thẳng cho báo cáo.
- **Trạng thái chạy thực tế:** Hiện notebook trong repo mới có output chạy thử ở Cell `[3]` và `[9]`. **Chưa có checkpoint `best.pt` của SRCNN và chưa có các file CSV/PNG kết quả benchmark chung.**

---

### 4.3. Bộ dữ liệu kiểm thử (`source/test/`) — Đã hoàn tất và kiểm tra trực quan

- **`source/test/Set5/`** (5 ảnh PNG HR gốc từ `jbhuang0604/SelfExSR`, 828 KB): `baby`, `bird`, `butterfly`, `head`, `woman`.
- **`source/test/Set14/`** (14 ảnh PNG HR gốc từ `jbhuang0604/SelfExSR`, 4.8 MB): `baboon`, `barbara`, `bridge`, `coastguard`, `comic`, `face`, `flowers`, `foreman`, `lenna`, `man`, `monarch`, `pepper`, `ppt3`, `zebra`.
- **`source/test/Custom30/`** (30 ảnh RGB PNG HR không watermark, kích thước $644\text{--}1280\text{ px}$, đã `modcrop` chia hết cho 4, tổng 45 MB, kèm `metadata.csv`):
  - `01–05`: Y tế (`medical`)
  - `06–10`: Giao thông (`traffic`) — *Lưu ý nhỏ:* mục `06_traffic_busy_street.png` trong `metadata.csv` hiện thiếu liên kết nguồn & giấy phép cụ thể (đã ghi chú trung thực trong Mục 3.1 của báo cáo; nên bổ sung link/license hoặc thay ảnh nếu muốn metadata sạch 100%).
  - `11–15`: Đời sống (`daily_life`)
  - `16–20`: Điện ảnh & Nghệ thuật (`cinema_art`)
  - `21–25`: Viễn thám & Kiến trúc (`remote_arch`)
  - `26–30`: Thiên nhiên & Văn bản (`nature_text`)

---

### 4.4. Slide thuyết trình (`slide/`) — Chưa đồng bộ với bản báo cáo mới

- Thư mục `slide/` hiện còn nguyên trạng từ `19/11/2026`: có `main.tex`, `boicanh.tex`, `bi_linear.tex`, `bicubic.tex`, `lanczos.tex`, `srcnn.tex`, `reference.tex`.
- **Còn thiếu:** Phần trình bày **EDSR**, bảng/biểu đồ **so sánh 5 phương pháp** từ benchmark chung, kết quả trên `Custom30` và slide kết luận/demo.

---

## 5. Lệnh vận hành hay dùng

### Biên dịch báo cáo LaTeX (giữ file phụ gọn trong `report/build/`)
```bash
cd report && \
pdflatex -interaction=nonstopmode -output-directory=build main.tex && \
biber build/main && \
pdflatex -interaction=nonstopmode -output-directory=build main.tex && \
pdflatex -interaction=nonstopmode -output-directory=build main.tex
```
Đầu ra: `report/build/main.pdf`.

### Kiểm tra tính hợp lệ của tài liệu tham khảo
```bash
python3 .agents/skills/citation-management/scripts/validate_citations.py report/references.bib
```

---

## 6. Lộ trình công việc còn lại (Theo thứ tự ưu tiên)

1. **Chạy huấn luyện SRCNN & Benchmark đầy đủ $\times 2$ trên Kaggle (`source/image-super-resolution.ipynb`):**
   - Chạy `ACTION = "train_srcnn"` trên `DIV2K_train_HR` để thu được checkpoint `best.pt` (hoặc nạp checkpoint tương thích từ Công nếu khớp kiến trúc & dải giá trị).
   - Chạy `ACTION = "evaluate"`, `PROFILE = "pilot"` để kiểm tra thông suốt, sau đó chạy `PROFILE = "full"` lần lượt cho 4 tập: `div2k` (100 ảnh), `set5` (5 ảnh), `set14` (14 ảnh), `self_collected` (`Custom30`, 30 ảnh).
   - Chạy Mục `6.5` (đo thời gian suy luận + tham số), `6.6` (xuất lưới trực quan 5 phương pháp) và `6.7` (tổng hợp `report_quality.csv` + `psnr_ssim_time_chart.png`).
   - Tải toàn bộ CSV, checkpoint và hình xuất về lưu có tổ chức trong repo (ví dụ `source/results/`).
2. **(Nhánh mở rộng có điều kiện) Khảo sát hàm mất mát trên EDSR & hệ số $\times 4$:**
   - Tự huấn luyện/fine-tune `EDSR Baseline ×2` với 3 hàm mất mát (`MSE Loss`, `L1 Loss`, `L1 + SSIM Loss`) trên cùng seed/patch để điền `Bảng 3.3` và xuất `edsr_loss_curves.png` (nếu đủ thời gian & quota GPU Kaggle; nếu không chạy thì điều chỉnh Mục 3.5 thành hướng mở rộng trong báo cáo cuối).
   - Mở rộng benchmark sang $\times 4$ nếu kịp tiến độ.
3. **Điền số liệu thật & hoàn thiện Báo cáo (`report/`):**
   - Điền số liệu thật vào `Bảng 3.2` (và `Bảng 3.3` nếu chạy ablation) trong `report/sections/chap3_1_thiet_lap_so_sanh.tex`; viết phân tích kết quả theo đúng dữ liệu đo được (so sánh D0–D3, RGB vs. xám, đánh đổi chất lượng–thời gian).
   - Đặt các hình xuất từ Kaggle vào `report/pictures/chap3_experiments/` (`psnr_ssim_time_chart.png`, `visual_comparison_5methods.png`, `edsr_loss_curves.png`).
   - Cập nhật số liệu tóm tắt cuối cùng vào `report/sections/00-tom-tat-tong-hop.tex` và `report/sections/chap3_8_ket_luan.tex`.
   - *(Khuyến nghị)* Bổ sung nguồn/giấy phép cho `06_traffic_busy_street.png` trong `source/test/Custom30/metadata.csv` và cập nhật lại câu ghi chú ở Mục 3.1.
   - Biên dịch lại PDF và rà soát toàn bộ báo cáo (có thể dùng skill `peer-review`).
4. **Cập nhật Slide & Demo cuối kỳ:**
   - Bổ sung phần **EDSR**, bảng/biểu đồ kết quả 5 phương pháp và kết luận vào `slide/` (ít chữ, ưu tiên hình minh họa/biểu đồ/ảnh phóng lớn đúng yêu cầu `AGENTS.md`).
   - Xây dựng ứng dụng demo trực quan (tải ảnh LR $\to$ so sánh các phương pháp + phóng vùng chi tiết) và quay video demo.

---

## 7. Gợi ý câu lệnh nạp bối cảnh nhanh cho phiên AI mới

Khi mở một cuộc hội thoại mới, có thể gửi ngay đoạn sau:

> *"Đọc kỹ `PROJECT_CONTEXT.md` và `AGENTS.md` để nắm toàn bộ bối cảnh, phạm vi 5 phương pháp và các quy tắc bất biến của dự án `image-super-resolution`. Đặc biệt không sửa 4 file SRCNN gốc của Công (`03`–`06`) và không bịa số liệu. Hôm nay mình muốn làm tiếp phần: [điền đầu việc cụ thể]."*
