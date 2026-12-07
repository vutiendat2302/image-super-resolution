# Kế hoạch triển khai notebook Python siêu phân giải ảnh trên Kaggle

> Triển khai lần lượt theo checklist. Khi bắt đầu viết notebook, dùng hướng dẫn `superpowers:executing-plans` để kiểm tra đầu ra và tiêu chí đạt của từng phần.

**Mục tiêu** — Một notebook chạy từ đầu đến cuối trên Kaggle, so sánh Bilinear, Bicubic, Lanczos-3, SRCNN và EDSR trên DIV2K, Set5, Set14 và tập ảnh tự thu thập, cho ảnh màu và ảnh xám dưới các điều kiện suy giảm được kiểm soát.

**Kiến trúc** — Mọi phương pháp nhận cùng cặp LR–HR qua một giao diện chung. Các cell cấu hình, dữ liệu, mô hình, huấn luyện, đánh giá và xuất kết quả tách rõ. Notebook có thể chạy đánh giá từ checkpoint hoặc tự huấn luyện trên Kaggle.

**Công cụ** — Python, Jupyter, PyTorch, NumPy, Pillow, SciPy, scikit-image, pandas và Matplotlib. Dùng phiên bản sẵn có trên Kaggle, ghi phiên bản thực tế vào metadata và chỉ bổ sung gói nếu cell kiểm tra xác định thiếu.

**Phạm vi** — Kế hoạch này dựa trên yêu cầu của nhóm và [chương thực nghiệm hiện tại](../../../report/sections/chap3_1_thiet_lap_so_sanh.tex). Mốc chính là ×2 và năm phương pháp, với kết quả trình bày riêng cho từng tập. ×4, VDSR và ablation loss là các nhánh mở rộng có điều kiện.

## 1. Tệp, cấu hình và cách đọc notebook

| Đường dẫn | Vai trò |
|---|---|
| `source/div2k_super_resolution.ipynb` | Deliverable khi triển khai. Chứa toàn bộ Python, hướng dẫn, kiểm thử, huấn luyện tùy chọn, đánh giá, biểu đồ và chức năng xuất kết quả. |
| `/kaggle/input/...` | Dataset và checkpoint gắn vào phiên Kaggle. Đọc từ đây qua các đường dẫn cấu hình. |
| `/kaggle/working/isr/<run_id>/` | Thư mục ghi log, CSV, biểu đồ và checkpoint của một lần chạy. Mỗi lần chạy mới dùng một `run_id` riêng. |

- `ACTION = "evaluate"` chạy benchmark. `"train_srcnn"` và `"train_edsr"` chạy một mô hình trên Kaggle và lưu checkpoint. `"smoke"` chạy hình tổng hợp nhỏ, kiểm tra cả các mô hình khởi tạo thử và không xuất các hàng đó vào bảng benchmark.
- `EVAL_DATASET` chọn một trong `"div2k"` (mặc định), `"set5"`, `"set14"` hoặc `"self_collected"`. Bốn lựa chọn dùng chung pipeline và chỉ tiêu, mỗi tập có manifest và bảng riêng.
- Với DIV2K, `PROFILE = "pilot"` đánh giá 5 ảnh validation có ID `0801–0805`, đủ 4 ca suy giảm và 2 chế độ màu. Kỳ vọng **200 hàng chính** nếu cả 5 phương pháp chạy thành công.
- Với DIV2K, `PROFILE = "full"` đánh giá D0–D3 trên cùng 100 ảnh `0801–0900`. Kỳ vọng **4.000 hàng chính**. D0 là mốc sạch để tính mức giảm điểm của từng ảnh ở D1–D3.
- Cấu hình mặc định của notebook khi import là `ACTION="smoke"`, `SCALE=2` và suy luận FP32. `SEED=42` và phép sinh seed ổn định theo ảnh giúp tái tạo LR. Mỗi lần chạy chốt cấu hình và danh sách ID trước khi đo.
- Cell Python đầu tiên chứa toàn bộ câu lệnh import và cấu hình. Các cell sau dùng lại thư viện đã import. Khi thêm thư viện, cập nhật danh sách ở đầu notebook. Mỗi mục có một cell Markdown nêu mục đích, đầu vào và đầu ra, sau đó là cell định nghĩa, cell chạy, bảng hoặc hình kết quả. Đầu ra nặng nằm trong thư mục phiên chạy với bảng xem trước ngay trong notebook. Lưu bản notebook vào Git với kết quả chạy đã được dọn khỏi cell.

## 2. Giao thức dữ liệu và các ca suy giảm

DIV2K có HR train `0001–0800` và HR validation `0801–0900` theo nguồn gốc. Dùng validation công khai làm tập benchmark của đề tài. Nếu tự huấn luyện, dùng `0001–0780` để cập nhật trọng số và `0781–0800` để chọn checkpoint, giữ `0801–0900` cho benchmark cuối. Ghi nguồn và quy trình chọn checkpoint của mô hình pretrain nếu biết. [Trang dữ liệu DIV2K](https://data.vision.ee.ethz.ch/cvl/DIV2K/)

1. Đọc từng ảnh HR, giữ thứ tự kênh RGB, kiểm tra ảnh lỗi, ID trùng, thiếu ID và cấu trúc đường dẫn. Crop đáy và phải để kích thước chia hết cho `SCALE`, giữ nguyên căn chỉnh của toàn ảnh.
2. Tạo hai nguồn HR từ cùng ID. Nhánh **màu** giữ RGB 3 kênh. Nhánh **xám** lấy độ chói toàn dải từ kênh Y của ảnh RGB chuyển sang YCbCr bằng Pillow, rồi lưu thành ảnh một kênh. Sinh suy giảm riêng cho mỗi nhánh. Bảng xám và bảng màu ghi rõ đây là hai chế độ đầu vào.
3. Tạo LR từ HR đã crop bằng phép giảm kích thước bicubic của Pillow trên từng kênh float32. Với ca mờ, lọc Gaussian trên hai trục không gian trước khi giảm kích thước, dùng `mode="reflect"` và `truncate=4.0`. Với ca nhiễu, cộng Gaussian trên lưới LR, độc lập theo điểm ảnh và kênh. Clip về [0,1] sau bicubic, clip lại rồi làm tròn bằng `np.rint(255 * lr)` và chuyển uint8 sau khi cộng nhiễu. HR sạch đã crop luôn là đích đối chiếu. [Pillow và các bộ lọc resize](https://pillow.readthedocs.io/en/stable/handbook/concepts.html#filters) · [SciPy Gaussian filter](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.gaussian_filter.html)
4. Chuyển chuỗi `(SEED, dataset, image_id, scale, mode, noise_sigma)` thành seed bằng SHA-256 và dùng `np.random.default_rng`. D2 và D3 dùng cùng mẫu nhiễu trong mỗi ảnh/chế độ để so sánh ảnh hưởng của việc thêm mờ. LR được sinh **một lần cho từng job** và truyền cho cả năm phương pháp. Có thể lưu hash LR và ảnh minh họa để đối chiếu.

| Mã | Tạo LR từ HR sạch | Câu hỏi cần kiểm tra |
|---|---|---|
| D0 · Bicubic sạch | Bicubic giảm kích thước | Chất lượng SR khi ảnh chỉ bị mất mẫu |
| D1 · Mờ | Gaussian σ = 1,2 pixel HR → bicubic | Độ bảo toàn cạnh và texture khi ảnh bị mềm trước lấy mẫu |
| D2 · Nhiễu | Bicubic → Gaussian σ = 10/255 trên LR | Mức nhạy với nhiễu cảm biến được mô phỏng |
| D3 · Mờ + nhiễu | Gaussian σ = 1,2 pixel HR → bicubic → Gaussian σ = 10/255 trên LR | Chất lượng khi hai yếu tố cùng xuất hiện |

Đặt tên giao thức là `DIV2K-HR / Pillow synthetic LR`. Cặp LR bicubic chính thức của DIV2K được tạo bằng MATLAB. Nếu cần kiểm tra tương thích với bài báo, thêm nhánh đánh giá riêng cho cặp chính thức, dùng ID và kích thước khớp và ghi giao thức trong bảng. Các mức σ ở trên là mức đề xuất của nhóm. Kết quả kiểm tra độ bền áp dụng cho suy giảm tổng hợp đã chọn. [Quy trình giảm kích thước của DIV2K](https://data.vision.ee.ethz.ch/cvl/DIV2K/)

### Hai tập chuẩn Set5 và Set14

1. Gắn bộ benchmark vào Kaggle và đặt `SET5_HR`, `SET14_HR` trỏ tới thư mục ảnh gốc, thường có dạng `benchmark/Set5/HR` và `benchmark/Set14/HR`. Kiểm tra đủ 5 và 14 ảnh, giữ tên gốc làm ID, lưu nguồn ảnh và kích thước trong manifest. [Gói benchmark của nhóm EDSR](https://github.com/sanghyun-son/EDSR-PyTorch#quickstart-demo) · [Cấu trúc thư mục HR trong mã tác giả](https://github.com/sanghyun-son/EDSR-PyTorch/blob/master/src/data/benchmark.py)
2. Sinh lại LR ×2 từ HR theo D0–D3 như DIV2K, dùng cùng checkpoint và các chỉ số PSNR/SSIM. Tập Set5 và Set14 chỉ dùng để đánh giá. Ghi giao thức là `Pillow synthetic LR` trong bảng. Cặp LR đóng gói sẵn thuộc một giao thức khác và chỉ dùng trong một lần chạy riêng nếu cần đối chiếu với số liệu công bố.
3. Chạy cả nhánh RGB và xám. Khi ảnh gốc là xám, nhánh RGB dùng bản lặp ba kênh và manifest ghi `is_grayscale_source`. Nhãn kết quả ghi `đầu vào RGB`, còn nhận xét riêng về màu sắc chỉ dựa trên ảnh gốc có màu.
4. Profile pilot dùng 5 ảnh đầu theo thứ tự ID đã sắp xếp. Full dùng đủ 5 ảnh Set5 hoặc 14 ảnh Set14 ở cả bốn ca, cho **200 hàng Set5** và **560 hàng Set14**. Mỗi tập có bảng, biểu đồ và ảnh đối chiếu riêng. Báo số ảnh đi cùng trung bình vì hai tập có kích thước nhỏ.

### Tập ảnh nhóm tự thu thập

1. Thu **30–50 ảnh HR** ở các cảnh có cạnh rõ, chữ, họa tiết lặp hoặc chi tiết tự nhiên. Gắn vào Kaggle dưới dạng thư mục PNG/JPEG và đặt `SELF_COLLECTED_HR` trỏ tới thư mục đó. Notebook chuẩn hóa hướng ảnh theo EXIF trước khi đọc sang RGB, kiểm tra ảnh hỏng và ảnh trùng, rồi ghi manifest có ID `SC001`, `SC002`, tên tệp, kích thước, SHA-256 và nhóm cảnh nếu có.
2. Chốt danh sách ảnh và vùng crop minh họa trước khi xem điểm. Giữ tập này dành riêng cho kiểm thử. Dùng cùng checkpoint đã chốt từ DIV2K trong cả bốn ca và cả hai chế độ màu. Tạo D0–D3 từ từng ảnh HR tự chụp, áp dụng cùng quy tắc crop và chỉ số ở ×2. Như vậy có thể đo ảnh hưởng của cảnh mới trong cùng giao thức suy giảm tổng hợp.
3. `PROFILE="pilot"` kiểm 5 ảnh đầu theo ID, tương ứng 200 hàng. `PROFILE="full"` kiểm toàn bộ ảnh hợp lệ với đủ bốn ca, tương ứng `N × 2 × 4 × 5` hàng. Với 30–50 ảnh, kỳ vọng **1.200–2.000 hàng**. Ghi `dataset=self_collected` vào bảng để số liệu của hai tập tách biệt.
4. Với ảnh LR chụp sẵn có chất lượng thấp, lưu riêng vào thư mục tùy chọn `SELF_COLLECTED_LR`. Khi thiếu ảnh HR cùng cảnh đã căn chỉnh, chỉ xuất lưới so sánh trực quan và ghi rõ `no_reference` trong metadata. PSNR/SSIM cần ảnh HR tham chiếu nên các ảnh này nằm ngoài bảng điểm và số hàng kỳ vọng.

## 3. Triển khai từng nhóm cell

Toàn bộ các giao diện dưới đây nằm trong `source/div2k_super_resolution.ipynb`. `ImageU8` là NumPy `uint8`, hình dạng `H×W` đối với xám và `H×W×3` đối với RGB. `ModelSpec` ghi model ID, scale, variant, nguồn trọng số, preprocessing và device. Ký hiệu `s` chỉ hệ số phóng đại.

### Phần 00–01 · Hướng dẫn, cấu hình và preflight

- [ ] Thêm hướng dẫn Kaggle ngay đầu notebook. Tập trung import của thư viện chuẩn, NumPy, Pillow, SciPy, scikit-image, pandas, Matplotlib và PyTorch trong cell Python đầu tiên. Hiển thị các biến người dùng cần chỉnh gồm `ACTION`, `PROFILE`, `SCALE`, `EVAL_DATASET`, `DIV2K_TRAIN_HR`, `DIV2K_VALID_HR`, `SET5_HR`, `SET14_HR`, `SELF_COLLECTED_HR`, `SELF_COLLECTED_LR`, `SRCNN_WEIGHTS`, `EDSR_WEIGHTS` và `OUTPUT_ROOT`.
- [ ] Viết `validate_config(config) -> RunConfig` và kiểm tra môi trường. Chế độ smoke chấp nhận CPU. Các action huấn luyện hoặc đánh giá thật yêu cầu GPU khả dụng. In Python, package, CUDA, GPU đang dùng, VRAM, dung lượng ghi và cấu hình. Khi Kaggle cấp nhiều GPU, dùng một GPU trước.
- [ ] Kiểm thử cấu hình thiếu đường dẫn, thiếu GPU ở action cần GPU, scale không hợp lệ và profile sai. Lỗi phải nêu đúng đường dẫn hoặc mục cài đặt cần sửa.
- [ ] **Đầu ra** gồm bảng môi trường, cấu hình đã chốt và `run_config.json`.

### Phần 02 · Manifest, tạo cặp LR–HR và xem ảnh

- [ ] Viết `index_div2k(root: Path, expected_ids: set[str]) -> list[ImageRecord]`, `modcrop(image: ImageU8, scale: int) -> ImageU8` và `make_pair(record: ImageRecord, job: EvalJob) -> ImagePair`. Tách `validate_image`, `resize_bicubic_f32` và quantization để tái sử dụng cho huấn luyện.
- [ ] Viết `index_benchmark_hr(root: Path, dataset: str) -> list[ImageRecord]` cho Set5 và Set14. Nhận thư mục HR riêng của tập đang chọn và đưa danh sách ID đã sắp xếp vào `make_pair`. Kiểm thử số ảnh sai, trùng ID, trỏ nhầm thư mục `LR_bicubic`, ảnh nguồn xám và tên ID giống nhau ở hai tập.
- [ ] Xây `EvalJob` từ tổ hợp ID, mode, scale và degradation. Đọc theo ảnh, tạo hai nhánh và bốn ca theo yêu cầu của profile. Giữ một cặp trong bộ nhớ cho các phương pháp dùng chung, giải phóng sau khi hoàn tất job.
- [ ] Cho phép giới hạn ID DIV2K bằng `EVAL_ID_RANGE=(first, last)` với hai đầu bao gồm để chia `full` thành các phiên. Tạo danh sách full trước rồi lọc range để mỗi ảnh trong mỗi đợt có đủ D0–D3. Khi gộp, so cấu hình ngoài `run_id` và range, kiểm checkpoint, loại khả năng trùng khóa `(dataset, image_id, scale, mode, degradation, method)` và đối chiếu với tập job full.
- [ ] Kiểm thử ảnh lẻ kích thước `65×67` cho HR `64×66` và LR `32×33` ở ×2, ảnh xám/RGB đúng dtype và shape, chạy D2 hai lần giống từng byte. Test ảnh hằng để kiểm tra blur giữ mức sáng. Test vùng phẳng giữa dải để xác nhận σ nhiễu gần cấu hình và D3 dùng đúng mẫu nhiễu của D2.
- [ ] Kiểm thử riêng khả năng thay đổi tham số. Với `blur_sigma=0`, D1 trùng D0. Với `noise_level=0`, D2 trùng D0 và D3 trùng D1. Chạy cả hai kiểm tra trên ảnh RGB và ảnh xám.
- [ ] **Đầu ra** gồm bảng số ảnh theo split, thông tin vài ảnh, `dataset_manifest.csv` và lưới HR, D0, D1, D2, D3 theo hai chế độ. Phóng riêng một vùng cạnh để nhìn được sự khác biệt.

### Phần 03 · Baseline nội suy

- [ ] Viết `interpolate(lr: ImageU8, scale: int, method: str) -> ImageU8` với `Image.Resampling.BILINEAR`, `BICUBIC` và `LANCZOS`. Ghi phiên bản Pillow. Bộ lọc Lanczos của Pillow có bán kính 3, khớp tên trong report. [Mã bộ lọc Pillow](https://github.com/python-pillow/Pillow/blob/main/src/libImaging/Resample.c)
- [ ] Kiểm thử hình dạng HR đúng ở cả xám/RGB, ảnh hằng giữ nguyên giá trị, cả ba nhận cùng LR và không sửa mảng đầu vào. Dùng ảnh ramp hoặc cạnh sắc để thử nhánh xử lý biên.
- [ ] **Đầu ra** gồm ảnh LR, ba ảnh phóng, HR và bảng kiểm dimension/dtype của ba phương pháp trên một ID mẫu.

### Phần 04 · SRCNN

- [ ] Triển khai `SRCNN9_1_5(nn.Module)` với ba lớp convolution 9–1–5, số kênh đặc trưng 64 và 32, ReLU sau hai lớp đầu. Adapter `predict_srcnn(lr, scale, model) -> ImageU8` phóng Y bằng bicubic trước CNN. Với RGB, phóng Cb/Cr bằng bicubic rồi ghép với Y dự đoán và chuyển lại RGB. Với xám, xuất Y dự đoán trực tiếp.
- [ ] Giữ CNN valid convolution và đệm phản xạ 6 pixel ở biên lưới đầu vào đã phóng trong adapter để đầu ra bằng kích thước HR. Với lưới quá nhỏ để phản xạ 6 pixel theo yêu cầu của PyTorch, dùng đệm lặp lại pixel biên. Ghi quy ước biên này trong metadata. Khi dùng tile HR, đệm một lần ở biên ngoài và giữ halo 6 pixel để ghép lõi. [Bài SRCNN và mã tác giả](https://mmlab.ie.cuhk.edu.hk/projects/SRCNN.html)
- [ ] Dùng checkpoint từ Công khi kiến trúc, scale và dải giá trị khớp. Nhánh tự huấn luyện là đường chạy dự phòng trên Kaggle. Chỉ nhập trọng số định dạng gốc nếu đối chiếu được tên lớp, trục kernel, bias và đầu ra trên mẫu chuẩn. Ghi SHA-256 và kiểm tra khớp toàn bộ tham số. Thiếu checkpoint phải dừng benchmark với thông báo hướng dẫn.
- [ ] Kiểm thử RGB một màu và ảnh xám, input nhỏ hoặc không vuông, sai scale và sai kiến trúc checkpoint. So đầy ảnh với ghép tile trên cùng đầu vào mẫu, gồm biên và đường ghép.
- [ ] **Đầu ra** gồm bảng layer, số tham số, nguồn trọng số và lưới Bicubic/SRCNN/HR. Smoke ghi rõ dùng mô hình khởi tạo thử.

### Phần 05 · EDSR Baseline

- [ ] Triển khai `EDSRBaseline(nn.Module)` với 16 residual block, 64 feature channels, MeanShift, global skip, PixelShuffle và đầu ra RGB. Baseline dùng hệ số nhánh dư 1,0. Mốc ×2 dùng checkpoint baseline ×2 của tác giả hoặc checkpoint tự train cùng biến thể.
- [ ] Viết `predict_edsr(lr, scale, model, tile_lr=128, halo_lr=40) -> ImageU8`. Nhánh RGB đưa ảnh LR trực tiếp vào mạng. Nhánh xám lặp một kênh thành RGB trước mô hình, sau đó đưa đầu ra về một kênh bằng cùng phép đổi màu. Ghi rõ đây là **adapter của mô hình RGB**. Đọc `rgb_range` theo metadata checkpoint và chuyển về uint8 sau suy luận. Đối chiếu tên tensor/shape và phép MeanShift với mã tham chiếu. [Kiến trúc EDSR](https://arxiv.org/abs/1707.02921) · [Mã và URL checkpoint của tác giả](https://github.com/sanghyun-son/EDSR-PyTorch/blob/master/src/model/edsr.py)
- [ ] Chạy `model.eval()` trong `torch.inference_mode()`, batch 1. Với ảnh lớn, dùng tile trên LR có halo và ghép phần lõi, giảm kích thước lõi theo `128 → 96 → 64` nếu hết VRAM. Ghi cấu hình thực tế vào mỗi hàng. Nếu cả ba thất bại, ghi lỗi và dừng mốc benchmark để xử lý, giữ log đã thực hiện. [PyTorch inference mode](https://docs.pytorch.org/docs/stable/generated/torch.autograd.grad_mode.inference_mode.html)
- [ ] Kiểm thử ×2, đầu vào RGB/xám, vùng sát biên, kích thước lẻ và tile cuối nhỏ hơn lõi. So đầu ra toàn ảnh với hai tile nhỏ trên ảnh tổng hợp trước lượng tử hóa với `atol=1e-4` trên miền [0,1], kiểm thêm sai khác tối đa 1 mức sau lượng tử hóa. Kiểm tra checkpoint lỗi không bị bỏ qua.
- [ ] **Đầu ra** gồm biến thể, số tham số, checkpoint, ảnh đầu vào/đầu ra và báo cáo kiểm tra tile.

### Phần 06 · Huấn luyện và tiếp tục trên Kaggle

- [ ] Viết `PairedPatchDataset` và `train_model(config, train_items, tune_items) -> TrainingResult`. Sinh patch 48×48 LR và `48s×48s` HR đồng vị trí. Khi sinh LR từ patch HR, lấy thêm vùng đệm căn theo scale tối thiểu `2s` pixel quanh patch để không thay đổi phép lọc tại cạnh patch. Lật hoặc xoay 90° cùng biến đổi cho cả cặp. Đọc từng ảnh theo nhu cầu.
- [ ] Cấu hình chính cho tự huấn luyện là D0. SRCNN dùng MSE trên Y của ảnh màu và crop target tương ứng khi chạy valid convolution. EDSR dùng \(L_1\) trên RGB. Chạy optimizer Adam với LR khởi đầu `1e-4`, batch thử `4`, rồi tăng theo VRAM nếu cần. Ghi rõ đây là cấu hình thực nghiệm của nhóm. Chạy 10 update để kiểm thử, 100 update để đo thông lượng, sau đó chốt ngân sách số update và lịch validation **trước khi** chạy chính. Chọn checkpoint bằng PSNR-Y trên tập `0781–0800`.
- [ ] Lưu `last.pt` ở mốc validation và `best.pt` khi cải thiện. Lưu model, optimizer, RNG, bước huấn luyện và cấu hình tương thích để resume. Ghi checkpoint bằng file tạm rồi đổi tên. Tách checkpoint dùng tiếp tục huấn luyện và trọng số dùng suy luận nếu metadata hoặc optimizer khiến artifact khó tải. Dùng `torch.load(..., map_location="cpu", weights_only=True)` với checkpoint tương thích từ nguồn tin cậy.
- [ ] Kiểm thử patch cặp bằng lưới toạ độ, bước train có loss hữu hạn và tham số học được thay đổi, lưu–nạp đầu ra nhất quán. Tiếp tục checkpoint 10 update thêm một update và kiểm tra bộ đếm trở thành 11. Chạy cùng kiến trúc ở cả chế độ train và inference.
- [ ] **Đầu ra** gồm `training_history.csv`, đường loss theo update, checkpoint, PSNR validation trong quá trình train và config. Benchmark đánh nhãn riêng `pretrained` và `self_trained`. Muốn so độ bền ngoài D0, trước hết giữ nguyên checkpoint trong D0–D3.

### Phần 07 · Chỉ số, phép đo thời gian và vòng benchmark

| Chỉ số | Dùng để trả lời | Quy ước triển khai |
|---|---|---|
| **PSNR (dB)** | Ảnh SR lệch bao nhiêu so với HR ở mức điểm ảnh | Đo MSE trên miền [0,1], rồi tính `10·log10(1/MSE)`. Hai ảnh giống hệt có PSNR vô hạn và được đếm riêng khi tổng hợp. |
| **SSIM** | Độ sáng, tương phản và cấu trúc cục bộ giống HR tới mức nào | Dùng `structural_similarity` với `data_range=1.0`, `gaussian_weights=True`, `sigma=1.5`, `win_size=11` và `use_sample_covariance=False`. Đầu vào phải còn ít nhất 11 pixel mỗi chiều sau crop. |
| **Thời gian (ms/ảnh)** | Đánh đổi giữa chất lượng và chi phí suy luận | Dùng `perf_counter`, đồng bộ CUDA trước/sau lần đo GPU. Bảng chính bao gồm preprocessing của adapter, forward và trả ảnh ra CPU, loại I/O, load checkpoint, tính chỉ số và vẽ hình. Ghi device, precision và tile. |
| **Số tham số học được** | Mô hình học sâu nặng tới mức nào | Đếm `numel` của các tham số có `requires_grad=True`. Ghi `N/A` cho nội suy. |

- [ ] Viết `score(sr: ImageU8, hr: ImageU8, scale: int) -> ScoreRow`. Dùng cùng HR đã modcrop và crop tiếp `s` pixel HR ở mỗi cạnh cho cả SR và HR. **Mọi kết quả ảnh màu có HR đều bắt buộc có cả PSNR/SSIM trên RGB và PSNR/SSIM trên Y**, áp dụng cho năm phương pháp, D0–D3 và cả bốn tập dữ liệu. PSNR-RGB tính từ MSE chung trên toàn mảng `H×W×3`. SSIM-RGB dùng `channel_axis=-1` để tính và lấy trung bình qua ba kênh. Kênh BT.601 Y video-range dùng `(16 + 65.481R + 128.553G + 24.966B)/255` với R/G/B thuộc [0,1]. Với nhánh xám, đo trực tiếp trên một kênh toàn dải. Ghi rõ miền đo trong bảng.
- [ ] Viết `run_benchmark(config, jobs, methods) -> DataFrame`. Gắn mỗi row với đúng job, checkpoint và hash LR. Lặp mỗi job qua năm phương pháp, kiểm shape và dtype trước khi tính chỉ số. Ghi trạng thái/lý do lỗi, không điền số thay thế. Khi bảo toàn so sánh cặp, chỉ tổng hợp trên các ID thành công ở đủ năm phương pháp và báo riêng số ID bị loại. Mốc hoàn tất chính yêu cầu toàn bộ job thành công.
- [ ] Viết `measure_latency(method, lr, repeats=5, warmups=2) -> list[float]`. Đo trên ba ID đầu của manifest từng tập, đủ D0–D3, cùng scale, cho ảnh màu và xám. Với DIV2K, ba ID là `0801–0803`. Báo median và IQR của các lần đo, cùng kích thước ảnh. Tách cột CPU/GPU hoặc tách bảng theo device. Muốn so tốc độ thuần phương pháp, chạy thêm cả năm trên cùng CPU và cùng cấu hình threads. Ba phép nội suy chạy CPU trong cấu hình chính, SRCNN/EDSR chạy GPU.
- [ ] Kiểm thử HR=SR cho SSIM gần 1 và PSNR vô hạn, sai khác đều 0,1 ở hàm PSNR lõi cho 20 dB, ảnh toàn đỏ cho giá trị Y đúng công thức, tráo kênh RGB làm thay đổi RGB score, kích thước sai và crop không đủ cửa sổ gây lỗi rõ. Test bộ lọc theo ID, gộp hai range và từ chối range trùng, số hàng kỳ vọng pilot/full. Đo một adapter giả lập để kiểm tra chỉ thu đúng 5 lần sau warm-up và nhánh CUDA gọi đồng bộ quanh phép đo.
- [ ] Kiểm tra một sai khác màu mà Y gần như giữ nguyên. Dùng ảnh HR có mọi pixel là `[128, 128, 128]` và ảnh SR là `[148, 118, 128]`. PSNR-Y phải cao hơn PSNR-RGB ít nhất 20 dB và SSIM-RGB phải thấp hơn SSIM-Y. Kiểm tra mỗi hàng RGB chạy thành công có đủ bốn điểm và các hàng chỉ có ảnh xám để trống hai cột RGB.
- [ ] **Đầu ra** gồm bảng PSNR/SSIM xem trước, `per_image_metrics.csv` và `latency.csv`. Số đo latency chỉ xuất sau khi chạy phiên Kaggle.

### Phần 08 · Bảng, biểu đồ và xuất dữ liệu

- [ ] Tạo bảng theo `dataset × scale × mode × degradation × model_variant × weight_source`. Bảng ảnh màu trình bày **cả hai cặp PSNR/SSIM RGB và Y**. Bảng ảnh xám dùng cặp chỉ số một kênh. Ghi số ảnh, trung bình và độ lệch chuẩn giữa ảnh, số điểm hữu hạn và số điểm trùng khớp hoàn toàn. Dùng cùng danh sách ID cho mọi so sánh cặp. Tính chênh chất lượng so với Bicubic và chênh D1–D3 so với D0 của chính phương pháp trên các ảnh có đủ bốn ca. Với DIV2K full, tập chung có 100 ảnh.
- [ ] Vẽ lưới cùng ID và toạ độ crop gồm LR, Bilinear, Bicubic, Lanczos-3, SRCNN, EDSR, HR. Dùng một cảnh có cạnh nổi bật và một cảnh có texture theo ID và vùng cố định được ghi trong cấu hình trước khi xem điểm. Cố định khoảng hiển thị cho ảnh xám. Hiển thị LR nhỏ hoặc phóng nearest-neighbor chỉ để trình bày và ghi rõ trong chú thích.
- [ ] Vẽ biểu đồ suy giảm của PSNR và SSIM theo D0–D3. Tách ảnh xám/ảnh màu và dùng màu nhất quán theo phương pháp. Xuất PNG 300 dpi và một CSV tổng hợp dùng trực tiếp cho report. Hướng dẫn đọc gợn quanh cạnh, độ mượt, mất texture và lý do điểm ảnh có thể khác đánh giá bằng mắt.
- [ ] **Đầu ra** gồm `summary_metrics.csv`, `paired_deltas.csv`, `visuals/*.png`, `run_config.json`, `dataset_manifest.csv` và danh sách lỗi nếu có. Mỗi hàng số liệu chính có `run_id, dataset, image_id, split, scale, mode, degradation_id, blur_sigma_hr, noise_sigma_lr, lr_hash, method, variant, weight_source, checkpoint_sha256, device, precision, tile_lr, crop_border_hr, psnr_y_or_gray, ssim_y_or_gray, psnr_rgb, ssim_rgb, status`. Chỉ lưu một số ảnh mẫu, tránh lưu toàn bộ dự đoán vào Output.

### Phần 09 · Kiểm thử ảnh tự thu thập

- [ ] Viết `index_self_collected(root: Path) -> list[ImageRecord]` nhận PNG/JPEG. Dùng ID cố định từ manifest cùng SHA-256 để phát hiện tệp bị thay giữa các lần chạy. Tái sử dụng `make_pair`, `run_benchmark` và `score` cho ảnh HR. Dùng `dataset` làm khóa nhận dạng khi gộp các lần chạy.
- [ ] Kiểm thử ảnh JPEG xoay theo EXIF, ảnh hỏng, file trùng và ảnh kích thước lẻ. Xác nhận manifest tự thu thập chỉ được chuyển vào vòng đánh giá và hai loader huấn luyện/chọn checkpoint vẫn nhận đúng các ID DIV2K đã chốt. Kiểm thử thiếu HR thì chỉ tạo ảnh minh họa và hàng metadata `no_reference`.
- [ ] **Đầu ra** gồm manifest, CSV và lưới ảnh có nhãn tập tự thu thập. Báo riêng PSNR/SSIM của tập này cùng chênh lệch so với Bicubic qua từng ca D0–D3. Nếu có ảnh LR chụp thật, đặt lưới của chúng trong thư mục `visuals/real_lr/`.

## 4. Các mốc kiểm thử để chốt kết quả

| Mốc | Chạy trên Kaggle | Điều kiện đạt |
|---|---|---|
| K0 · Kiểm tra notebook | Import file và chạy smoke trên CPU hoặc GPU | Các cell chạy theo thứ tự, không phụ thuộc biến của phiên trước. Test shape, seed, màu, chỉ số và tile đều đạt. Mô hình khởi tạo thử chỉ xuất trạng thái kiểm tra. |
| K1 · Kiểm tra dữ liệu và trọng số | Attach DIV2K validation và checkpoint | Manifest hợp lệ, định danh checkpoint khớp scale/variant, RGB và xám có đủ hình mẫu D0–D3. Thiếu đầu vào báo đúng cách khắc phục. |
| K2 · Pilot | 5 ảnh × 2 chế độ × 4 ca × 5 phương pháp | Đủ 200 hàng chính và CSV đọc lại được. Hash LR trùng giữa phương pháp trong cùng job. Lưới hình khớp crop. Ghi thời gian phiên và VRAM để dự trù full. |
| K3 · Kiểm tra train/resume | Chỉ khi nhóm tự train, 10 update và nạp lại | Loss hữu hạn, checkpoint phục hồi đủ state, update 11 chạy được. Nhánh pretrained không phụ thuộc vào cell train. |
| K4 · Benchmark chính | 100 ảnh, đủ D0–D3, ×2 | Đủ 4.000 hàng, mỗi nhóm có đúng 100 ID khớp giữa cả bốn ca. Chạy lại pilot cùng môi trường và checkpoint cho cùng hash LR, đối chiếu chỉ số theo sai số float. |
| K4A · Set5 và Set14 | `PROFILE="full"` và ×2, một phiên cho mỗi tập | Set5 đủ 200 hàng và Set14 đủ 560 hàng. Mỗi ID có cả bốn ca và hai chế độ. Có bảng riêng, đủ nhãn nguồn ảnh xám và xác nhận cùng checkpoint. |
| K4B · Tập ảnh tự thu thập | `EVAL_DATASET="self_collected"`, chạy pilot rồi full ở ×2 | Pilot đủ 200 hàng. Full đủ `N × 40` hàng có HR, kết quả tách khỏi DIV2K và xác nhận cùng checkpoint. Lưới ảnh LR thật thiếu HR không có điểm PSNR/SSIM. |
| K5 · Kiểm tra xuất bản | Mở Output của phiên đã lưu | Tải được CSV, hình, config và checkpoint nếu có. Đối chiếu ngẫu nhiên một nhóm bằng CSV thô và đối chiếu một ảnh trong lưới với ID, scale và degradation ghi trong CSV. |

Các mốc K2 và K4–K4B chỉ đạt khi mọi hàng đánh giá RGB có HR và trạng thái thành công đều có đủ `psnr_rgb`, `ssim_rgb`, `psnr_y_or_gray` và `ssim_y_or_gray`. Đây là bốn cột trên cùng một hàng, nên số hàng benchmark giữ theo các mốc ở trên.

Ưu tiên kiểm thử các rủi ro ảnh hưởng trực tiếp đến kết luận gồm rò rỉ split (phần 02/06), dữ liệu đầu vào khác nhau giữa phương pháp (phần 02/07), lệch tọa độ hoặc màu (phần 02/04/07), sai checkpoint hoặc đứt đường tile (phần 04/05) và đo GPU chưa đồng bộ (phần 07). Khi phát hiện sai giao thức, tạo run mới với cấu hình đã sửa. Báo riêng lỗi và số ảnh bị ảnh hưởng trong mỗi lần chạy.

## 5. Hướng dẫn Đạt chạy trên Kaggle

1. Tạo Kaggle Notebook và **Import Notebook** tệp `source/div2k_super_resolution.ipynb`. Ở **Add Input**, gắn bộ có `DIV2K_valid_HR`. Khi chọn tự huấn luyện, gắn thêm `DIV2K_train_HR`. Dùng dữ liệu đúng cấu trúc ID hoặc chỉ đường dẫn thư mục tương ứng trong config.
2. Gắn checkpoint SRCNN và EDSR dưới dạng input, hoặc gắn Output của phiên train trước đó. Điền đường dẫn do Kaggle hiển thị. Các bước đánh giá hoạt động với input đã gắn và có thể để Internet tắt.
3. Chạy `ACTION="smoke"` trước. Chọn GPU có sẵn trong **Settings → Accelerator** rồi chạy `ACTION="evaluate"`, `PROFILE="pilot"`, `SCALE=2`. Xem số ảnh, 200 hàng kết quả, lưới ảnh và thời gian. Khi các ô kiểm tra đạt, chuyển sang `PROFILE="full"`. Nếu pilot cho thấy run full vượt ngân sách phiên, chạy hai đợt cùng cấu hình trên các ID không trùng, rồi kiểm đủ ID duy nhất trước khi gộp.
4. Nếu chưa có checkpoint phù hợp, chạy riêng `ACTION="train_srcnn"` hoặc `"train_edsr"`. Sau lần train, lưu phiên kèm output, tải checkpoint hoặc gắn output vào phiên kế tiếp. Quay về `"evaluate"` và chỉ định checkpoint đã lưu. Dùng tuỳ chọn lưu có output để giữ kết quả đã chạy. **Save & Run All** sẽ chạy lại notebook, nên kiểm tra `ACTION` và ngân sách thời gian trước khi chọn.
5. Gắn bộ benchmark qua **Add Input**. Điền `SET5_HR` và `SET14_HR`. Chạy `EVAL_DATASET="set5"` rồi `EVAL_DATASET="set14"` trong hai phiên đánh giá với `PROFILE="full"`. Dùng lại checkpoint ×2 đã chốt.
6. Gắn ảnh tự thu thập qua **Add Input**. Điền `SELF_COLLECTED_HR`, chuyển `EVAL_DATASET="self_collected"` rồi chạy pilot và full trong phiên riêng. Giữ đường dẫn và hash checkpoint giống phiên DIV2K.
7. Tải `summary_metrics.csv`, `paired_deltas.csv`, `per_image_metrics.csv`, `latency.csv`, `run_config.json` và `visuals/` từ Output của các phiên đã lưu. Ghi tên từng phiên và nguồn checkpoint vào phần thực nghiệm của báo cáo. [Tài liệu Kaggle Notebooks](https://www.kaggle.com/docs/notebooks) · [Lưu phiên với thiết lập accelerator](https://www.kaggle.com/page/GPU-tips-and-tricks)

## 6. Mở rộng sau mốc chính

- **×4** — Chỉ bật khi có checkpoint riêng ở ×4 cho hai mô hình. Chạy lại pilot, giữ protocol và ghi scale tách biệt. Nếu khởi tạo EDSR ×4 từ ×2, đối chiếu các lớp tương thích và khởi tạo mới phần upsampling khác shape.
- **Mức suy giảm khác** — Thêm mức blur/nhiễu thứ hai, mờ chuyển động hoặc JPEG khi muốn kiểm tra giả thuyết cụ thể. Ghi tham số và vị trí mô phỏng trong pipeline.
- **Ablation loss** — Giữ cố định kiến trúc, init, seed, patch, optimizer, split và số update. So \(L_1\), MSE và \(L_1 + \lambda(1-\mathrm{SSIM})\) với biến thể SSIM khả vi và \(\lambda\) đã chốt. Bảng ghi rõ tính chất mở rộng của nhóm.
- **VDSR** — Khi nhóm xác nhận phạm vi, thêm adapter VDSR dùng cùng `EvalJob` và xuất số liệu theo tập dữ liệu và giao thức.

## Tài liệu cốt lõi

1. Pascal Getreuer (2011), *Linear Methods for Image Interpolation*, phần bilinear, bicubic và windowed sinc. [IPOL](https://www.ipol.im/pub/art/2011/g_lmii/)
2. Chao Dong và cộng sự (2016), *Image Super-Resolution Using Deep Convolutional Networks*. [Bài SRCNN](https://arxiv.org/abs/1501.00092)
3. Bee Lim và cộng sự (2017), *Enhanced Deep Residual Networks for Single Image Super-Resolution*. [Bài EDSR](https://arxiv.org/abs/1707.02921)
4. Eirikur Agustsson và Radu Timofte (2017), nguồn và giao thức DIV2K. [Trang DIV2K](https://data.vision.ee.ethz.ch/cvl/DIV2K/)
5. Zhou Wang và cộng sự (2004), bài gốc về SSIM và tài liệu API dùng cho phép đo. [Bài SSIM](https://ece.uwaterloo.ca/~z70wang/publications/ssim.pdf) · [scikit-image metrics](https://scikit-image.org/docs/stable/api/skimage.metrics.html)
6. Set5 của Bevilacqua và cộng sự, Set14 của Zeyde và cộng sự. [Nguồn và gói benchmark trong repo EDSR](https://github.com/sanghyun-son/EDSR-PyTorch#quickstart-demo)
