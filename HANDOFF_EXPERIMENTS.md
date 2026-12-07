# Bàn giao thực nghiệm Image Super-Resolution ×2 và ×4

Cập nhật ngày 07/12/2026. Tài liệu này dành cho người tiếp nhận phần notebook, Kaggle và số liệu thực nghiệm. [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) ghi bối cảnh và quy chuẩn dự án. [HANDOFF.md](HANDOFF.md) ghi phần bàn giao báo cáo, slide và dữ liệu ngày 04/12/2026.

## 1. Trạng thái khi bàn giao

| Hạng mục | Đã có | Còn phải làm |
|---|---|---|
| Notebook | 67 cell, gồm 42 cell code. Có tạo LR, 5 phương pháp SR ×2, PSNR/SSIM, benchmark, latency, hình đối chiếu và tổng hợp CSV ở mục 6.7. Bản trong repo có output ở hai cell. | Sửa luồng `ACTION`, kiểm tra chạy từ kernel mới và lấy kết quả Kaggle về. |
| SRCNN ×2 | Log Đạt gửi từ Kaggle ghi 5.000 update. Mốc tốt nhất đạt **31,83 dB PSNR-Y**, so với Bicubic **30,71 dB** trên 20 patch validation sạch dùng để chọn checkpoint. | Lấy checkpoint và log gốc. Khi bàn giao, thư mục `source/` chưa có checkpoint này hoặc CSV benchmark chung. |
| EDSR | Có code EDSR Baseline ×2, nạp checkpoint chính thức và suy luận theo tile. | Train hai nhánh fine-tune ở mỗi scale. Thêm loader, mô hình và benchmark ×4. |
| Bộ test | `source/test/` có 5 ảnh Set5, 14 ảnh Set14, 30 ảnh Custom30. Custom30 có `metadata.csv`. | Khóa manifest, gắn nhãn nội dung trước khi xem điểm. |
| Báo cáo và slide | Có nguồn LaTeX, Beamer, PDF build và hình preview DIV2K 0801. | Đưa vào bảng, hình và nhận định được đối chiếu với đầu ra thật. |

**Bắt đầu từ đâu?** Mở [notebook](source/image-super-resolution.ipynb), đối chiếu mục 2 bên dưới và sửa luồng `ACTION` trước. [Kế hoạch Kaggle trước đây](docs/superpowers/plans/2026-12-02-div2k-kaggle-notebook.md) mô tả pipeline hiện có. Bản bàn giao này ghi quyết định mới cho phạm vi ×4 và fine-tune.

- Giữ 5 phương pháp trong benchmark chính gồm Bilinear, Bicubic, Lanczos-3, SRCNN và EDSR Baseline. Các biến thể EDSR vào bảng ablation riêng.
- Đạt tự chạy train, benchmark và xuất hình trên Kaggle. Người viết code có thể kiểm tra tĩnh notebook và cấu hình tại repo.
- Giữ nguyên bốn file của Công trong `report/sections/`: `03-phuong-phap-srcnn.tex`, `04-huan-luyen.tex`, `05-thuc-nghiem.tex` và `06-danh-gia.tex`. Ô số liệu chưa có đầu ra để kiểm chứng giữ dấu `--`.

## 2. Đợt 1 · Sửa notebook và kiểm tra pilot

| Ưu tiên | Việc cần làm | Điều kiện nghiệm thu |
|---|---|---|
| P0 | Tách `smoke`, `train_srcnn`, `train_edsr` và `evaluate`. | Run All ở `smoke` trên CPU từ kernel mới dùng ảnh tổng hợp. `evaluate` trên Set5, Set14 hoặc Custom30 chạy được với tập test và checkpoint đã gắn. |
| P1 | Chia sẻ preset tạo LR giữa preview, benchmark, latency và hình đối chiếu. | Cùng HR, scale, ca, mode và seed cho cùng hash LR. Preview minh họa ở mức khác ghi thông số trên hình. |
| P1 | Khóa Custom30 theo `metadata.csv`. | Đối chiếu đúng 30 tên trước khi cắt pilot. Báo tên ảnh thiếu, thừa, trùng hoặc ảnh hỏng. |
| P1 | Sửa resume SRCNN. | Chỉ resume tại bội số của `validate_every`, nơi lượt train liền mạch cũng tạo iterator mới. Kiểm tra thứ tự batch sau resume và từ chối resume ở mốc lẻ. Checkpoint mốc lẻ vẫn dùng được để suy luận. |
| P1 | Cố định quy tắc tổng hợp PSNR và SSIM. | Đếm ca khớp tuyệt đối, báo mẫu số và PSNR từ MSE trung bình trên cùng tập ảnh. Ghép thời gian với điểm theo ID, scale, ca, mode, phương pháp và hash LR/checkpoint. |
| P2 | Mở scale ×4 xuyên suốt notebook. | EDSR Baseline ×4 có hai tầng PixelShuffle ×2. Cả hai scale kiểm tra checkpoint sai scale, ảnh chữ nhật kích thước lẻ và ghép tile so với suy luận toàn ảnh. |

Bilinear, Bicubic và Lanczos-3 phóng ảnh bằng NumPy. Pillow dùng để đọc/ghi ảnh và tạo Bicubic LR. EDSR Baseline dùng 16 residual block, 64 kênh và residual scaling 1,0. Bảng chính so sánh các cấu hình được triển khai, có cột nguồn trọng số và quy trình huấn luyện. Ablation dùng cùng kiến trúc EDSR để khảo sát tác động của dữ liệu fine-tune. [Mã và checkpoint EDSR của tác giả](https://github.com/sanghyun-son/EDSR-PyTorch/blob/master/src/model/edsr.py)

## 3. Đợt 2 · Khóa checkpoint và chạy benchmark

### Huấn luyện và chọn trọng số

1. **SRCNN ×2.** Lấy `best.pt`, `last.pt`, `history.csv` và `run_config.json` của lượt đã chạy. Log ghi thư mục `/kaggle/working/isr/srcnn_x2/20261202T024804378110Z`. Nếu phiên đã đóng, tìm trong bản Output hoặc bản đã tải của lượt đó. Ghi SHA-256 của `best.pt` trước khi đánh giá.
2. **SRCNN ×4.** Tạo checkpoint riêng, train trên D0 theo giao thức SRCNN ×2, mục tiêu 5.000 update sau pilot đo tốc độ.
3. **EDSR ×2 và ×4.** Ở mỗi scale có ba cấu hình gồm pretrained của tác giả, fine-tune D0 và fine-tune D0–D3. Hai nhánh fine-tune cùng khởi tạo từ pretrained đúng scale, dùng L1, Adam `1e-5`, batch 4 và seed 42. Giữ cùng lịch lấy ảnh, crop và augmentation. Nhánh trộn dùng một mẫu mỗi ca trong batch. Patch HR `96 × 96`, tương ứng LR `48 × 48` ở ×2 và `24 × 24` ở ×4. Giữ MeanShift cố định.
4. **Ngân sách EDSR.** Pilot 100 update mỗi nhánh và đo thêm thời gian validation. Ở mỗi scale, chọn cùng ngân sách cho cả cặp từ 3.000, 1.500 hoặc 750 update, lấy mốc lớn nhất có tổng thời gian dự kiến dưới 2 giờ GPU. Train chính bắt đầu lại từ pretrained. Nếu mốc 750 vượt ngân sách, lưu pilot và đánh dấu fine-tune ở scale đó còn thiếu.
5. **Chia dữ liệu.** Train trên DIV2K `0001–0780`. Chọn checkpoint trên `0781–0800` với crop và seed cố định. Mỗi 250 update, chấm D0–D3 và chọn theo PSNR-Y trung bình, ưu tiên mốc sớm hơn khi bằng điểm. Ghi rằng checkpoint tác giả có thể đã thấy các ảnh validation thích nghi. Dùng Set5, Set14 và Custom30 làm tập kiểm thử sau khi khóa checkpoint.

### Các lượt đánh giá

| Lượt | Phạm vi | Đầu ra |
|---|---|---|
| Benchmark chính | ×2 và ×4, đủ 5 phương pháp, D0–D3, RGB và ảnh xám. Dùng EDSR pretrained đúng scale. | Mỗi scale có 4.000 dòng DIV2K validation, 200 Set5, 560 Set14 và 1.200 Custom30. Tổng cộng 11.920 dòng hai scale. |
| Ablation EDSR | Set5, Set14 và Custom30 ở cả hai scale. So pretrained, fine-tune D0 và fine-tune D0–D3. | Lịch sử validation, điểm, chênh lệch ghép cặp và số ảnh thắng/hòa/thua. |
| Sensitivity | Set14 và Custom30 ở cả hai scale. Mờ σ 0,8 / 1,2 / 1,6 pixel HR. Nhiễu σ 5 / 10 / 20 trên thang 8-bit LR. | Đổi một yếu tố mỗi lượt. Dùng chung mẫu nhiễu chuẩn khi đổi mức nhiễu của cùng ảnh và mode. Khi hash khớp, tái sử dụng điểm mức giữa của D1/D2. |
| Suy giảm ngoài tập train | Set14 và Custom30 ở ×2. D4 JPEG `quality=50`, RGB 4:4:4. D5 motion blur ngang dài 9 pixel HR. D6 muối tiêu 2% vị trí LR. D7 Poisson `Poisson(30 × LR) / 30` trên LR chuẩn hóa. | Xuất riêng khỏi benchmark chính. |
| Cách tạo LR | Set14 và Custom30 ở cả hai scale. So Bicubic và BOX trên cùng HR và crop, giữ phương pháp SR cố định. | Chạy với Bicubic SR và EDSR pretrained từng scale. Báo chênh lệch theo pipeline. |
| Tiền xử lý lọc nhiễu | Set14 và Custom30 ở ×2. So LR nguyên trạng, Gaussian σ 0,6 pixel LR và Median `3 × 3` trên cùng đầu vào D0, D2, D3, D6, D7. | Chạy với Bicubic SR, EDSR pretrained và EDSR fine-tune trộn. Tính latency gồm bước lọc và báo riêng thay đổi trên D0 để thấy chi phí mất chi tiết. |

D0 dùng Bicubic downsampling. D1 thêm Gaussian Blur trước khi hạ mẫu. D2 thêm Gaussian Noise sau khi hạ mẫu. D3 làm mờ HR rồi thêm nhiễu LR, dùng cùng mẫu nhiễu với D2 để tính tác động của bước mờ. Khi đối chiếu ×2 với ×4, dùng cùng ID và vùng HR chung chia hết cho 4, ghi số pixel cắt biên theo scale.

**Tiêu chí cải tiến EDSR.** Trên Custom30, lấy chênh PSNR-Y giữa fine-tune trộn và fine-tune D0, trung bình D1–D3 trong từng ảnh rồi bootstrap theo ảnh. Báo riêng từng scale. Mốc cải thiện thực dụng là **+0,20 dB**, với cận dưới CI 95% lớn hơn 0. Báo riêng D0 và ghi đánh đổi nếu D0 giảm quá **0,20 dB**. Đối chiếu chiều thay đổi trên Set14. CI theo ảnh phản ánh độ biến thiên trên tập test ở seed train đã chạy.

## 4. Đợt 3 · Phân tích, lưu đầu ra và chốt báo cáo

- **Theo nội dung ảnh.** Giữ `domain` và gắn nhãn chồng nhau cho kiến trúc, chữ, chân dung, texture tự nhiên và vùng mịn trên Custom30 trước khi xem điểm. Xuất số ảnh, ΔPSNR/ΔSSIM với Bicubic, thắng/hòa/thua và mức giảm so với D0 theo nhóm, scale và ca. Dùng bootstrap ghép cặp 10.000 lượt theo ảnh với nhóm từ 10 ảnh. Nhóm dưới 5 ảnh dùng cho nhận xét thăm dò. Chỉ ghi phương pháp nhanh nhất theo nhóm khi có thời gian đo của chính nhóm đó.
- **Hiệu năng.** Lưu median và IQR của latency, kích thước đầu vào, thiết bị, tên phần cứng và tile. Ghi riêng chi phí tại LR `128 × 128`, gồm số tap nội suy, MAC của CNN và phần tính do chồng tile.
- **Báo cáo.** Hoàn thiện bốn bảng về chất lượng–thời gian, khả năng chịu suy giảm, kết quả theo loại ảnh và ưu/nhược điểm. Đưa ablation EDSR, sensitivity và đối chứng bộ lọc vào phần mở rộng hoặc phụ lục. Khi có đủ ca, chọn một ảnh thắng và một ảnh thua theo ΔPSNR-Y để minh họa, dùng cùng quy tắc crop. Ghi tập, ID, scale và ca bên cạnh nhận định. [Chương thực nghiệm](report/sections/chap3_1_thiet_lap_so_sanh.tex) · [Quy chuẩn trình bày](REPORT_STYLE_GUIDE.md)

### File cần tải từ Kaggle

| Loại lượt | File tối thiểu |
|---|---|
| Train | `best.pt`, `last.pt`, `history.csv`, `run_config.json` |
| Benchmark | `run_config.json`, `dataset_manifest.csv`, `per_image_metrics.csv`, `summary_metrics.csv`, `paired_deltas_vs_d0.csv`, `paired_deltas_vs_bicubic.csv` |
| Latency | `latency.csv`, `latency_repeats.csv` |
| Hình và tổng hợp | `visual_comparison_5methods.png`, `visual_comparison.json`, `report_quality.csv`, `report_quality_latency.csv`, `report_sources.json`, biểu đồ chất lượng theo ca và biểu đồ thời gian |

Ghi tập, scale, profile, nguồn checkpoint và mã lượt chạy khi lưu kết quả. Đối chiếu hash, số dòng và tập ID trước khi chép số vào báo cáo hoặc slide.

## 5. Việc làm tiếp ngay

- [ ] Thu hồi checkpoint và log SRCNN ×2 từ Kaggle.
- [ ] Sửa luồng `ACTION`, kiểm tra smoke CPU rồi chạy pilot ×2 với checkpoint thật.
- [ ] Mở đường chạy ×4, kiểm tra checkpoint và tile, train SRCNN ×4 và bốn lượt fine-tune EDSR.
- [ ] Chạy benchmark, sensitivity và các đối chứng theo manifest đã khóa.
- [ ] Kiểm tra đủ đầu ra rồi cập nhật LaTeX, slide và kết luận từ số liệu thật.
