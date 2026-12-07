# HANDOFF — IMAGE SUPER-RESOLUTION (CẬP NHẬT NGÀY 04/12/2026)

Tài liệu này bàn giao toàn bộ các hạng mục đã hoàn thiện cho phần **Báo cáo LaTeX (`report/`)**, **Tài liệu tham khảo (`docs/`, `references.bib`)** và **Bộ dữ liệu đánh giá (`source/test/`)**, đồng thời chốt lại các quy chuẩn bắt buộc và các đầu việc còn lại để tiếp tục triển khai liền mạch.

---

## 1. Phạm vi & nguyên tắc đã khóa

- **Tên đề tài:** *Khảo sát và thực nghiệm các phương pháp tăng độ phân giải ảnh* (*Survey and Experimental Evaluation of Image Super-Resolution Methods*).
- **Thành viên:**
  - **Vũ Tiến Đạt** (`23000111`) — Phụ trách **EDSR**, **Traditional Methods** (`Bilinear`, `Bicubic`, `Lanczos`, gánh thay phần Phạm Thu Huyền), tổng hợp báo cáo & benchmark chung.
  - **Lê Thành Công** (`23000100`) — Phụ trách **SRCNN** (đã hoàn tất phần báo cáo SRCNN).
  - **Phạm Thu Huyền** (`23000126`) — Traditional Methods (đã bàn giao lại cho Vũ Tiến Đạt triển khai).
- **5 phương pháp chốt trong phạm vi thực nghiệm:** `Bilinear`, `Bicubic`, `Lanczos`, `SRCNN`, `EDSR`.
- **Nguyên tắc bất biến (Hard Constraints):**
  1. **Không chỉnh sửa 4 file SRCNN gốc của Lê Thành Công** (`03-phuong-phap-srcnn.tex`, `04-huan-luyen.tex`, `05-thuc-nghiem.tex`, `06-danh-gia.tex`). Mọi điều chỉnh cấp mục/tiêu đề đều được bọc cục bộ trong `report/main.tex`.
  2. **Không bịa số liệu thực nghiệm hay tài liệu tham khảo:** Mọi ô số liệu ở Bảng 3.2, Bảng 3.3 đang để trạng thái chờ `"--"` cho tới khi chạy thực nghiệm thật.
  3. **Tách biệt tuyệt đối tập train và tập test:** Train/fine-tune trên **DIV2K**; đánh giá trên **Set5**, **Set14** và **Custom30** (không đưa ảnh test vào tập train).
  4. **Thống nhất thuật ngữ toàn báo cáo:** Dùng thẳng tên tiếng Anh cho các phương pháp và thuật ngữ chuyên ngành (`Bilinear`, `Bicubic`, `Lanczos`, `SRCNN`, `EDSR`, `Deep Learning`, `Batch Normalization`, `Residual Block`, `Residual Scaling`, `Global Skip Connection`, `MeanShift`, `PixelShuffle`, `ringing`, `aliasing`, `texture`...) — không dịch sang tiếng Việt rồi mở ngoặc giải thích lặp lại.

---

## 2. Những hạng mục đã hoàn thiện

### 2.1. Cấu trúc báo cáo LaTeX 3 chương chuẩn HUS (`report/`)

Báo cáo đã được tái cấu trúc hoàn chỉnh từ bản phân tích riêng SRCNN thành báo cáo tổng hợp **3 chương cân đối** (48 trang, biên dịch sạch `0` lỗi, xuất ra `report/build/main.pdf`):

- **Trang bìa ([report/title.tex](report/title.tex), [report/references.tex](report/references.tex)):**
  - Thiết kế đúng form gọn chuẩn HUS (`spruce_budworm`): khung viền đôi TikZ, logo [report/pictures/logo_hus.png](report/pictures/logo_hus.png), Trường ĐHKHTN – Khoa Toán - Cơ - Tin học, tiêu đề cân đối 2 dòng (`15.5pt`), bảng 3 sinh viên + MSSV, `Hà Nội, 19/11/2026`.
- **Preamble & giao diện ([report/premaer.tex](report/premaer.tex)):**
  - Giữ font gốc **Latin Modern (`lmodern`)** cỡ `12pt` + `microtype`, màu sắc liên kết & mục lục xanh navy **`srcnnblue` (`RGB 30,79,121`)** và **`srcnnred` (`RGB 190,45,45`)**.
  - Chuyển hệ thống tài liệu tham khảo sang **`biblatex` + `biber`** (`style=ieee`, `autolang=none`).
  - Đánh số Phương trình, Hình ảnh và Bảng biểu liên tục theo Chương (`1.1`, `2.1`, `3.1`, ...).
  - Định nghĩa 2 kiểu trang `mainpage` và `frontnopage` để kiểm soát đánh số trang đầu báo cáo.
  - Nâng cấp `\safeincludegraphics` (hỗ trợ `\detokenize` tránh lỗi ký tự `_`, khung chờ gọn `3.0cm` nền xám nhạt, tìm ảnh lần lượt trong `pictures/`, `images/`, `imagess/`).
- **Quy tắc đánh số trang đầu báo cáo ([report/main.tex](report/main.tex)):**
  - Trang bìa: ẩn số trang.
  - **Tóm tắt** (đặt **trước** Mục lục): đánh **`I`**.
  - **Mục lục**: ẩn số trang hoàn toàn; hiển thị liên tục **`I` $\rightarrow$ `II` $\rightarrow$ `III` $\rightarrow$ `IV` $\rightarrow$ `1`**.
  - **Danh mục hình ảnh** (`II`), **Danh mục bảng biểu** (`III`), **Danh mục ký hiệu, chữ viết tắt và thuật ngữ** (`IV`): **chỉ đánh số La Mã ở trang đầu của mỗi danh mục**, các trang tràn tiếp theo giữ nguyên header nhưng ẩn số trang để không làm nhảy bộ đếm.
  - **Chương 1 đến Tài liệu tham khảo:** Số Ả Rập **`1, 2, 3, ...`**.
- **Bố cục 3 chương hiện tại:**
  - **Tóm tắt:** [report/sections/00-tom-tat-tong-hop.tex](report/sections/00-tom-tat-tong-hop.tex) — Viết lại theo văn phong thân thiện, dễ hiểu cho người đọc phổ thông nắm ngay tổng quan đề tài.
  - **Danh mục ký hiệu & viết tắt:** [report/symbols.tex](report/symbols.tex).
  - **Chương 1. Giới thiệu:** [report/sections/chap1_gioi_thieu.tex](report/sections/chap1_gioi_thieu.tex) (`1.1` Bối cảnh $\rightarrow$ `1.4` Mục tiêu, phạm vi 5 phương pháp & bố cục).
  - **Chương 2. Cơ sở lý thuyết** (cân đối 4 mục):
    - `2.1.` [report/sections/chap2_1_nen_tang_chung.tex](report/sections/chap2_1_nen_tang_chung.tex) (Nyquist--Shannon, RGB/YCbCr, MSE/L1/L1+SSIM Loss, PSNR/SSIM/Time).
    - `2.2.` [report/sections/chap2_2_truyen_thong.tex](report/sections/chap2_2_truyen_thong.tex) (`2.2.1. Bilinear Interpolation`, `2.2.2. Bicubic Interpolation`, `2.2.3. Lanczos Interpolation`, `2.2.4. So sánh lý thuyết Bilinear, Bicubic và Lanczos`).
    - `2.3.` [report/sections/03-phuong-phap-srcnn.tex](report/sections/03-phuong-phap-srcnn.tex) (**nguyên bản của Công — 0 byte chỉnh sửa**).
    - `2.4.` [report/sections/chap2_5_edsr.tex](report/sections/chap2_5_edsr.tex) (EDSR Lim et al., 2017: bỏ Batch Normalization, Residual Scaling $0.1$, Global Skip Connection, PixelShuffle, Baseline vs. Full, chiến lược chuyển giao $\times 2 \to \times 4$).
  - **Chương 3. Thực nghiệm và kết quả đánh giá:**
    - `3.1`–`3.5`: [report/sections/chap3_1_thiet_lap_so_sanh.tex](report/sections/chap3_1_thiet_lap_so_sanh.tex) (Dữ liệu & Kaggle 2$\times$ T4, giao thức đánh giá thống nhất, khung bảng kết quả 5 phương pháp, khung đánh giá trực quan, khung ablation loss EDSR).
    - `3.6.` [report/sections/04-huan-luyen.tex](report/sections/04-huan-luyen.tex) — *Dữ liệu và quy trình huấn luyện SRCNN* (**nguyên bản của Công — 0 byte chỉnh sửa**).
    - `3.7.` [report/sections/05-thuc-nghiem.tex](report/sections/05-thuc-nghiem.tex) — *Phân tích thực nghiệm SRCNN* (**nguyên bản của Công — 0 byte chỉnh sửa**).
    - `3.8.` [report/sections/06-danh-gia.tex](report/sections/06-danh-gia.tex) — *Đánh giá và thảo luận về SRCNN* (**nguyên bản của Công — 0 byte chỉnh sửa**).
    - `3.9.` [report/sections/chap3_8_ket_luan.tex](report/sections/chap3_8_ket_luan.tex) (Thảo luận tổng hợp, kết luận, hạn chế & hướng phát triển).
- **Chống nhảy bảng & dọn file thừa:**
  - Đã chuyển **toàn bộ 6 bảng** trong các chương mới (`Bảng 1.1`, `2.1`, `2.3`, `3.1`, `3.2`, `3.3`) sang **`longtable`** tự động ngắt trang kèm lặp lại header (không kèm chữ *(Tiếp theo)*), loại bỏ hoàn toàn khoảng trắng xấu khi bảng bị đẩy sang trang sau.
  - Đã xóa 6 file cũ không còn dùng trong `report/sections/` (`00-tom-tat.tex`, `01-gioi-thieu.tex`, `02-co-so-ly-thuyet.tex`, `07-ket-luan.tex`, `chap2_4_edsr.tex`, `chap3_thuc_nghiem.tex`).

### 2.2. Tài liệu tham khảo tinh gọn & trích dẫn rõ số trang (`report/references.bib`)

- Rút gọn từ 18 xuống còn **11 tài liệu chọn lọc** (vừa gọn đúng 1 trang cuối — trang 37), đã xác minh `11/11` hợp lệ qua `validate_citations.py` (`0` lỗi, `0` trùng lặp):
  - **6 bài báo gốc có toàn văn trong `docs/`:** `li2024survey`, `getreuer2011linear`, `keys1981cubic`, `lim2017edsr`, `thevenaz2000interpolation`, `jahnavi2024comparative`.
  - **5 bài giữ lại do phần SRCNN của Công trích dẫn:** `dong2016srcnn`, `kim2016vdsr`, `shi2016espcn`, `ledig2017srgan`, `cui2014deep`.
- Toàn bộ trích dẫn trong các chương mới đều ghi rõ **số trang, mục, phương trình, hình hoặc bảng** đã đối chiếu trực tiếp từ 6 PDF trong `docs/` (ví dụ `\cite[tr.~138, Mục~3.1, Hình~2]{lim2017edsr}`, `\cite[tr.~243, Hình~6]{getreuer2011linear}`).

### 2.3. Hệ thống hình ảnh phân mục (`report/pictures/`)

```text
report/pictures/
├── logo_hus.png                             # Logo HUS (trang bìa)
├── chap1_intro/
│   └── sisr_lr_to_hr.png                    # [ĐÃ CÓ] Trích 300 DPI từ docs/li2024 (tr. 2, Hình 1)
├── chap2_traditional/
│   ├── bilinear_diagram.png                 # [ĐÃ CÓ] Từ slide/
│   ├── bilinear_frequency_response.png      # [ĐÃ CÓ] Từ slide/
│   ├── bilinear_butterfly_hr.png            # [ĐÃ CÓ] Từ slide/
│   ├── bilinear_butterfly_blur.png          # [ĐÃ CÓ] Từ slide/
│   ├── bicubic_grid_4x4.png                 # [ĐÃ CÓ] Từ slide/
│   └── lanczos_kernel_a2_a3_a4.png          # [ĐÃ CÓ] Từ slide/
├── chap2_edsr/
│   ├── edsr_resblock_comparison.png         # [ĐÃ CÓ] Trích 300 DPI từ docs/Lim 2017 (tr. 138, Hình 2)
│   ├── edsr_architecture.png                # [ĐÃ CÓ] Trích 300 DPI từ docs/Lim 2017 (tr. 138, Hình 3)
│   └── edsr_pretrain_transfer.png           # [ĐÃ CÓ] Trích 300 DPI từ docs/Lim 2017 (tr. 139, Hình 4)
└── chap3_experiments/                       # [4 KHUNG CHỜ — thả đúng tên file PNG vào sẽ tự hiện]
    ├── eval_pipeline.png                    # Hình 3.1: Sơ đồ quy trình & giao thức đánh giá
    ├── psnr_ssim_time_chart.png             # Hình 3.2: Biểu đồ PSNR/SSIM theo thời gian suy luận
    ├── visual_comparison_5methods.png       # Hình 3.3: So sánh trực quan vùng cắt phóng lớn 5 phương pháp & HR
    └── edsr_loss_curves.png                 # Hình 3.4: Đường cong hội tụ EDSR (MSE vs L1 vs L1+SSIM)
```

### 2.4. Bộ dữ liệu đánh giá chuẩn hóa (`source/test/`)

Đã chuẩn bị và kiểm tra trực quan từng ảnh cho đầy đủ **3 bộ test** khớp 100% với Chương 3 của báo cáo:

```text
source/test/
├── Set5/        # 5 ảnh benchmark chuẩn gốc (828 KB): baby, bird, butterfly, head, woman
├── Set14/       # 14 ảnh benchmark chuẩn gốc (4.8 MB): baboon, barbara, bridge, coastguard, comic,
│                # face, flowers, foreman, lenna, man, monarch, pepper, ppt3, zebra
└── Custom30/    # 30 ảnh HR thực tế đa lĩnh vực (45 MB) + metadata.csv (nguồn & giấy phép mở)
                 # - 01..05: Y tế (medical) — X-ray ngực, MRI não, võng mạc, mô học, CT phổi
                 # - 06..10: Giao thông (traffic) — phố đông xe, cầu, biển báo, ngã tư, tàu điện
                 # - 11..15: Đời sống (daily_life) — chợ hoa quả, cà phê, thư viện, chợ đêm, quán phố
                 # - 16..20: Điện ảnh & Nghệ thuật (cinema_art) — phim trường, rạp chiếu, nhà hát, sân khấu, phố đêm neon
                 # - 21..25: Viễn thám & Kiến trúc (remote_arch) — ảnh vệ tinh NASA, toàn cảnh đô thị, nhà kính, cầu dây văng, nhà thờ
                 # - 26..30: Thiên nhiên & Văn bản (nature_text) — cánh bướm, cú tuyết, hồ núi, hoa hướng dương, trang sách in
```

- Toàn bộ 30 ảnh `Custom30` đều là RGB PNG, không watermark, kích thước $644\text{--}1280\text{ px}$ và đã `modcrop` chia hết cho 4 để dùng trực tiếp cho cả $\times 2$ và $\times 4$.

---

## 3. Lệnh biên dịch báo cáo LaTeX

Chạy đủ chu trình `pdflatex -> biber -> pdflatex -> pdflatex` để giữ toàn bộ file phụ gọn trong `report/build/`:

```bash
cd report && \
pdflatex -interaction=nonstopmode -output-directory=build main.tex && \
biber build/main && \
pdflatex -interaction=nonstopmode -output-directory=build main.tex && \
pdflatex -interaction=nonstopmode -output-directory=build main.tex
```

File PDF đầu ra: `report/build/main.pdf`.

---

## 4. Các đầu việc còn lại cần triển khai tiếp

1. **Triển khai mã nguồn đánh giá thống nhất (`source/`):**
   - Viết module chuẩn dùng chung: tạo cặp LR--HR (modcrop + Bicubic downsampling $\times 2, \times 4$), tính PSNR/SSIM đồng nhất (kênh $Y$ trong YCbCr chuẩn ITU-R BT.601, cắt biên `shave = scale`), đo thời gian suy luận sau warm-up.
   - Chạy benchmark **Bilinear, Bicubic, Lanczos ($a=3$)** trên `Set5`, `Set14`, `Custom30` ($\times 2$ và $\times 4$).
2. **Huấn luyện & đánh giá EDSR trên Kaggle (2$\times$ NVIDIA Tesla T4):**
   - Hoàn thiện notebook (`source/image-super-resolution.ipynb`, tham khảo kế hoạch tại `docs/superpowers/plans/2026-12-02-div2k-kaggle-notebook.md`) huấn luyện EDSR trên **DIV2K** ($\times 2$ trước, sau đó chuyển giao sang $\times 4$).
   - Chạy đánh giá EDSR (tách riêng kết quả pretrained nếu đối chiếu và kết quả tự huấn luyện) trên cùng 3 bộ test `Set5`, `Set14`, `Custom30`.
   - *(Mở rộng)* Chạy ablation study 3 hàm mất mát (`MSE Loss`, `L1 Loss`, `L1 + SSIM Loss`) trên EDSR $\times 2$.
3. **Tổng hợp kết quả SRCNN của Công vào cùng chuẩn đánh giá:**
   - Nhận trọng số/output SRCNN từ Công, chạy qua đúng script đo PSNR/SSIM/Time chung để bảo đảm so sánh công bằng tuyệt đối.
4. **Cập nhật số liệu & hình thật vào báo cáo và slide:**
   - Điền số liệu thật vào `Bảng 3.2`, `Bảng 3.3` ([report/sections/chap3_1_thiet_lap_so_sanh.tex](report/sections/chap3_1_thiet_lap_so_sanh.tex)) và tóm lược kết quả cuối vào [report/sections/00-tom-tat-tong-hop.tex](report/sections/00-tom-tat-tong-hop.tex) & [report/sections/chap3_8_ket_luan.tex](report/sections/chap3_8_ket_luan.tex).
   - Xuất 4 hình thật vào `report/pictures/chap3_experiments/` (`eval_pipeline.png`, `psnr_ssim_time_chart.png`, `visual_comparison_5methods.png`, `edsr_loss_curves.png`).
   - Đồng bộ `slide/` (bổ sung phần EDSR, kết quả so sánh 5 phương pháp) và hoàn thiện demo + video demo.
