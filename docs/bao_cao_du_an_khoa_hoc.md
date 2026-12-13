# BÁO CÁO DỰ ÁN KHOA HỌC

**Đề tài:** Xây dựng hệ thống chấm bài tập cho môn Học máy (UET ML Autograder)

**Học phần:** Dự án khoa học

**Đơn vị:** Trường Đại học Công nghệ, Đại học Quốc gia Hà Nội

**Giảng viên hướng dẫn:** TS. Nghiêm Nguyễn Việt Dũng

**Sinh viên thực hiện:** Hoàng Khánh Nam

**Mã số sinh viên:** 23021640

**Kho lưu trữ mã nguồn:** github.com/H-K-Nam/uet-ml-autograder

---

## MỤC LỤC

1. Đặt vấn đề và Tổng quan
2. Phân tích và Thiết kế Hệ thống
3. Cài đặt Hệ thống
4. Thực nghiệm và Đánh giá
5. Kết luận

Tài liệu tham khảo

Phụ lục

---

## 1. Đặt vấn đề và Tổng quan

### 1.1. Bối cảnh và đặc thù bài tập môn Học máy

Các hệ thống chấm bài lập trình tự động truyền thống thường được thiết kế cho nhóm môn Cấu trúc dữ liệu và Giải thuật. Những hệ thống này chủ yếu nhận mã nguồn đơn lẻ, biên dịch và so khớp chính xác từng ký tự đầu ra với tập dữ liệu kiểm thử chuẩn. Khi áp dụng trực tiếp mô hình đó cho môn Học máy, quá trình đánh giá gặp bốn rào cản kỹ thuật đặc trưng.

Thứ nhất, thuật toán Học máy mang tính bất định. Nhiều bước tính toán như khởi tạo trọng số, chia tách tập dữ liệu hay lấy mẫu ngẫu nhiên có thể tạo ra kết quả khác nhau giữa các lần chạy nếu không kiểm soát bộ sinh số ngẫu nhiên.

Thứ hai, tiêu chí đánh giá không dựa trên so khớp chuỗi ký tự tuyệt đối. Hệ thống chấm cần kiểm tra tính đúng đắn của các hàm toán học trong phạm vi dung sai số học cho phép, đồng thời đánh giá chất lượng mô hình trên tập dữ liệu kiểm thử ẩn thông qua các độ đo định lượng như Accuracy, Macro F1 hoặc MSE theo bảng ngưỡng điểm.

Thứ ba, định dạng nộp bài phổ biến của sinh viên là sổ tay Jupyter Notebook có phần mở rộng ipynb. Tệp sổ tay chứa xen kẽ văn bản giải thích, biểu đồ trực quan, mã lệnh hệ thống và các khối mã nguồn cài đặt thuật toán.

Thứ tư, quá trình thực thi mã nguồn Học máy tiêu tốn nhiều tài nguyên tính toán và tiềm ẩn rủi ro mất an toàn hệ thống. Sinh viên có thể vô tình viết vòng lặp vô hạn, cấp phát mảng vượt quá bộ nhớ vật lý hoặc thực hiện truy vấn mạng ra bên ngoài để gian lận kết quả.

### 1.2. Khảo sát hiện trạng và khoảng trống kỹ thuật

Trên thế giới, một số nền tảng chấm bài tự động phổ biến gồm Gradescope và Otter-Grader do Đại học UC Berkeley phát triển (UC Berkeley Data Science Education Program, 2024). Gradescope là dịch vụ thương mại đóng mã nguồn, khó tùy biến cho hạ tầng nội bộ của bộ môn. Otter-Grader hỗ trợ tốt sổ tay Jupyter nhưng có kiến trúc phức tạp với nhiều phụ thuộc phần mềm, đòi hỏi cấu hình sâu khi muốn ngắt hoàn toàn kết nối mạng và kiểm soát chi tiết giới hạn bộ nhớ trên từng container.

| Tiêu chí đánh giá | Gradescope | Otter-Grader | UET ML Autograder |
| :--- | :--- | :--- | :--- |
| Mô hình mã nguồn | Thương mại đóng | Mã nguồn mở | Mã nguồn mở tinh gọn |
| Hỗ trợ Jupyter Notebook | Có | Có | Có |
| Kiểm soát Sandbox | Phụ thuộc nền tảng đám mây | Qua cấu hình trung gian | Trực tiếp qua Docker SDK |
| Ngắt mạng và giới hạn RAM | Khó tùy biến sâu | Cấu hình phức tạp | Mặc định network none, 512MB RAM |
| Giao diện và API nội bộ | Dịch vụ bên ngoài | Chủ yếu dòng lệnh | CLI, FastAPI và Streamlit |

**Bảng 1:** So sánh đối chiếu giữa các giải pháp chấm bài tự động và hệ thống đề xuất.

Từ phân tích trên, đề tài lựa chọn hướng tự thiết kế và cài đặt lõi chấm bài tinh gọn bằng ngôn ngữ Python kết hợp trực tiếp với Docker SDK. Giải pháp này giúp làm chủ hoàn toàn quy trình trích xuất mã nguồn, cô lập tài nguyên thực thi và tích hợp linh hoạt giao diện web phục vụ giảng dạy tại Trường Đại học Công nghệ.

### 1.3. Mục tiêu, phạm vi và phương pháp luận phát triển

Mục tiêu của dự án là xây dựng hoàn chỉnh hệ thống chấm bài tập tự động cho môn Học máy với tên gọi UET ML Autograder. Hệ thống tập trung giải quyết ba yêu cầu trọng tâm gồm cô lập môi trường thực thi bằng Docker, kiểm soát tính bất định bằng cơ chế tiêm seed ngẫu nhiên, và hỗ trợ chấm đồng thời tệp Python thuần cùng sổ tay Jupyter Notebook.

Về phạm vi bài tập, đề tài tập trung vào các bài toán lập trình thuật toán Học máy kinh điển từ đầu bằng thư viện NumPy và các bài toán xây dựng quy trình xử lý dữ liệu bằng thư viện Scikit-learn. Các bài toán học sâu đòi hỏi tăng tốc phần cứng GPU hoặc hàng đợi xử lý bất đồng bộ quy mô lớn được xếp vào hướng mở rộng trong tương lai.

Về phương pháp luận kỹ thuật, dự án áp dụng quy trình phát triển dựa trên đặc tả (Spec-Driven Development) kết hợp bộ công cụ Spec Kit. Toàn bộ các nguyên tắc an toàn bất biến được xác lập trong tệp hiến pháp kỹ thuật tại thư mục bộ nhớ dự án. Mỗi giai đoạn phát triển đều trải qua ba bước gồm viết đặc tả yêu cầu, lập kế hoạch kiến trúc và phân rã đầu việc trước khi cài đặt mã nguồn và kiểm thử xác minh.

---

## 2. Phân tích và Thiết kế Hệ thống

### 2.1. Yêu cầu chức năng và phi chức năng

Về mặt chức năng, hệ thống đáp ứng năm nhóm yêu cầu chính:
1. Hỗ trợ tiếp nhận và trích xuất mã nguồn từ cả tệp Python và sổ tay Jupyter Notebook, tự động loại bỏ các lệnh đặc thù của môi trường tương tác.
2. Cho phép cấu hình linh hoạt thời gian giới hạn, dung lượng bộ nhớ tối đa và giá trị seed ngẫu nhiên cho từng bài tập thông qua tệp cấu hình YAML.
3. Đánh giá bài làm theo hai hình thức kết hợp gồm kiểm thử đơn vị cho từng hàm toán học với dung sai sai số và đánh giá độ đo chất lượng mô hình theo bậc thang ngưỡng điểm.
4. Phân loại rõ ràng năm trạng thái kết quả khi bài nộp không đạt gồm lỗi biên dịch cú pháp, lỗi thực thi runtime, sai kết quả thuật toán, vượt quá giới hạn thời gian và vượt quá giới hạn bộ nhớ.
5. Cung cấp đầy đủ ba kênh tương tác gồm giao diện dòng lệnh CLI xuất kết quả dạng văn bản hoặc JSON, dịch vụ REST API và giao diện web trực quan cho sinh viên.

Về mặt phi chức năng, quá trình chấm bài trong môi trường chính thức bắt buộc phải cách ly mạng hoàn toàn, giới hạn tài nguyên CPU và bộ nhớ chặt chẽ, đồng thời hỗ trợ chế độ chạy cục bộ dự phòng để thuận tiện cho việc kiểm thử nhanh trên máy cá nhân.

### 2.2. Kiến trúc tổng thể và luồng xử lý dữ liệu

Hệ thống được thiết kế theo kiến trúc phân tầng nhằm tách biệt giữa giao diện tiếp nhận, tầng điều phối nghiệp vụ và môi trường thực thi cô lập.

Ba kênh giao diện gồm công cụ dòng lệnh CLI, máy chủ FastAPI và giao diện web Streamlit đều gọi chung về một tầng dịch vụ chấm bài duy nhất. Cách tổ chức này loại bỏ hoàn toàn tình trạng trùng lặp logic và đảm bảo kết quả chấm nhất quán trên mọi kênh sử dụng.

Quy trình xử lý một bài nộp diễn ra tuần tự qua sáu bước:
1. Tiếp nhận tệp bài nộp và kiểm tra phần mở rộng hợp lệ là py hoặc ipynb.
2. Nạp cấu hình bài tập từ tệp config.yaml để lấy thời gian giới hạn, ngưỡng bộ nhớ và giá trị seed.
3. Trích xuất mã nguồn sạch từ sổ tay nếu đầu vào là tệp ipynb, sau đó kiểm tra cú pháp Python bằng hàm compile trước khi thực thi.
4. Ghép nối phần đầu tiêm seed và theo dõi bộ nhớ, mã nguồn sinh viên và bộ kiểm thử của giảng viên thành tệp runner.py trong thư mục tạm thời kèm bản sao dữ liệu ẩn.
5. Thực thi tệp runner.py bên trong container Docker cô lập hoặc tiến trình con cục bộ.
6. Thu thập nhật ký đầu ra, phân tích điểm số, tách giá trị bộ nhớ đỉnh, phân loại trạng thái kết quả và trả về báo cáo JSON có cấu trúc chuẩn.

### 2.3. Thiết kế cấu trúc bài tập, đặc tả JSON và phân loại trạng thái

Mỗi bài tập trong hệ thống được đóng gói thành một thư mục độc lập trong thư mục assignments. Cấu trúc chuẩn của một bài tập gồm tệp mô tả đề bài problem.md, tệp cấu hình config.yaml, thư mục dữ liệu data chứa tập huấn luyện và kiểm thử ẩn, cùng tệp kiểm thử tests/test_suite.py. Nhờ cấu trúc tự mô tả này, giảng viên có thể bổ sung bài tập mới mà không cần chỉnh sửa mã nguồn lõi.

| Trường dữ liệu | Kiểu dữ liệu | Ý nghĩa mô tả |
| :--- | :--- | :--- |
| submission | Chuỗi ký tự | Tên tệp bài nộp của sinh viên |
| assignment | Chuỗi ký tự | Mã định danh thư mục bài tập được chấm |
| mode | Chuỗi ký tự | Môi trường thực thi thực tế là docker hoặc local |
| status | Chuỗi ký tự | Trạng thái kết quả chuẩn hóa trong sáu trạng thái |
| score | Số thực | Điểm số đạt được trích xuất từ kết quả kiểm thử |
| max_score | Số thực | Điểm tối đa cấu hình cho bài tập |
| execution_time_seconds | Số thực | Tổng thời gian thực thi đo bằng giây |
| peak_memory_mb | Số thực hoặc null | Lượng bộ nhớ đỉnh tiêu thụ tính theo megabyte |
| exit_code | Số nguyên | Mã thoát của tiến trình thực thi |
| stdout | Chuỗi ký tự | Nhật ký kết quả từng test case và ma trận nhầm lẫn |
| stderr | Chuỗi ký tự | Thông báo lỗi cú pháp, lỗi runtime hoặc lỗi hệ thống |

**Bảng 2:** Đặc tả cấu trúc đối tượng JSON trả về sau mỗi lượt chấm bài.

Hệ thống phân loại kết quả thực thi thành sáu trạng thái cụ thể như trình bày trong Bảng 3.

| Trạng thái | Điều kiện kích hoạt | Ý nghĩa phản hồi cho sinh viên |
| :--- | :--- | :--- |
| PASSED | Mã thoát bằng 0, không vượt thời gian và bộ nhớ | Bài làm vượt qua toàn bộ kiểm thử |
| COMPILATION_ERROR | Phát hiện ngoại lệ SyntaxError khi gọi hàm compile | Mã nguồn sai cú pháp Python, cần sửa trước khi chạy |
| TIME_LIMIT_EXCEEDED | Quá trình chờ vượt quá timeout_seconds | Thuật toán chạy quá chậm hoặc dính vòng lặp vô hạn |
| MEMORY_LIMIT_EXCEEDED | Cờ OOMKilled từ Docker bằng true hoặc mã thoát 137 | Chương trình cấp phát bộ nhớ vượt quá giới hạn cho phép |
| WRONG_ANSWER | Mã thoát khác 0 nhưng đầu ra có dòng Final Score | Chương trình chạy hoàn tất nhưng kết quả chưa đạt ngưỡng |
| RUNTIME_ERROR | Mã thoát khác 0 và không có dòng Final Score | Chương trình gặp ngoại lệ đột ngột trong lúc chạy |

**Bảng 3:** Phân loại sáu trạng thái kết quả và điều kiện xác định.

---

## 3. Cài đặt Hệ thống

### 3.1. Mô đun trích xuất mã nguồn Jupyter Notebook

Mô đun trích xuất được cài đặt tại tệp notebook_extractor.py sử dụng thư viện nbformat để đọc sổ tay theo chuẩn phiên bản 4 (Project Jupyter, 2024). Khi duyệt qua danh sách các cell trong sổ tay, mô đun bỏ qua toàn bộ các cell văn bản Markdown và chỉ xét các cell mã nguồn.

Hệ thống áp dụng cơ chế lọc linh hoạt theo hai lớp để hỗ trợ nhiều thói quen soạn đề khác nhau của giảng viên. Một cell mã nguồn được giữ lại nếu danh sách metadata tags của cell đó chứa từ khóa grade, hoặc nếu nội dung mã nguồn có chứa chú thích đánh dấu quy ước như # GRADE_CELL hoặc # BEGIN SOLUTION. Đối với từng dòng lệnh trong cell được chọn, bộ lọc tự động kiểm tra các dòng bắt đầu bằng ký tự phần trăm hoặc dấu chấm than như %matplotlib inline hay !pip install và chuyển chúng thành dòng chú thích vô hiệu hóa. Cơ chế này ngăn chặn triệt để lỗi cú pháp khi thực thi bằng trình thông dịch Python tiêu chuẩn.

### 3.2. Mô đun sinh kịch bản và kiểm soát tính tất định

Mô đun sinh kịch bản tại tệp runner_generator.py chịu trách nhiệm lắp ráp phần đầu kiểm soát môi trường, mã nguồn đã trích xuất của sinh viên và mã nguồn kiểm thử của giảng viên thành tệp thực thi duy nhất runner.py.

Ở phần đầu tệp, hệ thống thực hiện hai nhiệm vụ kỹ thuật quan trọng. Nhiệm vụ thứ nhất là cố định bộ sinh số ngẫu nhiên bằng giá trị seed lấy từ cấu hình bài tập (mặc định bằng 42) cho thư viện chuẩn random, thư viện NumPy và thư viện PyTorch thông qua khối kiểm tra import an toàn. Nhiệm vụ thứ hai là kích hoạt bộ theo dõi cấp phát bộ nhớ tracemalloc ngay khi khởi động và đăng ký hàm thu hồi qua thư viện chuẩn atexit. Khi tiến trình kết thúc, hàm này in ra dòng đánh dấu nội bộ chứa dung lượng bộ nhớ đỉnh tính theo megabyte. Tại tầng dịch vụ điều phối, hàm trích xuất sẽ đọc giá trị số này và loại bỏ hoàn toàn dòng đánh dấu nội bộ khỏi đầu ra chuẩn trước khi hiển thị cho người dùng.

### 3.3. Mô đun đánh giá độ đo định lượng

Mô đun đánh giá tại tệp metric_evaluator.py chuẩn hóa các phép đo chất lượng mô hình Học máy dựa trên thư viện Scikit-learn (Pedregosa et al., 2011). Đối với bài toán phân loại, hàm compute_classification_metrics tính toán bốn chỉ số gồm Accuracy, Precision, Recall và Macro F1 với tham số zero_division bằng 0 để tránh lỗi chia cho không khi một lớp không xuất hiện trong dự đoán. Đối với bài toán hồi quy, hàm compute_regression_metrics tính toán ba chỉ số gồm MSE, MAE và hệ số xác định R2.

Cơ chế chấm điểm bậc thang được hiện thực hóa thông qua lớp dữ liệu bất biến ThresholdRule gồm ngưỡng giá trị, số điểm đạt được và nhãn xếp loại. Hàm score_by_thresholds tự động sắp xếp danh sách ngưỡng theo chiều giảm dần đối với tiêu chí càng lớn càng tốt như F1 hoặc theo chiều tăng dần đối với tiêu chí càng nhỏ càng tốt như MSE, sau đó trả về mức điểm cao nhất mà mô hình đạt được. Ngoài ra, hàm format_confusion_matrix tạo bảng ma trận nhầm lẫn dạng văn bản căn lề tự động theo độ rộng nhãn lớp, giúp sinh viên nhận diện trực quan các lớp bị phân loại nhầm.

### 3.4. Mô đun quản lý Docker Sandbox

Môi trường thực thi cách ly được đóng gói trong tệp Dockerfile.grader trên nền image python:3.11-slim. Image cài đặt cố định phiên bản các thư viện khoa học cốt lõi gồm numpy 1.26.4, scipy 1.12.0, scikit-learn 1.4.1.post1 và pandas 2.2.1 nhằm đảm bảo môi trường chạy ổn định. Biến môi trường PYTHONDONTWRITEBYTECODE và PYTHONUNBUFFERED được bật để ngăn tạo tệp biên dịch tạm và đẩy nhật ký đầu ra theo thời gian thực. Để tăng cường bảo mật, container chạy dưới tài khoản người dùng không đặc quyền mang tên grader với mã định danh 1001 tại thư mục làm việc /sandbox.

Lớp DockerSandbox trong tệp docker_manager.py sử dụng thư viện Docker SDK (Docker Inc., 2024) để khởi tạo container dùng một lần với bốn tham số cô lập:
1. Thiết lập network_mode bằng none nhằm vô hiệu hóa hoàn toàn giao diện mạng bên trong container.
2. Gắn thư mục tạm chứa tệp runner.py và dữ liệu bài tập ở chế độ chỉ đọc để ngăn mã nguồn sinh viên chỉnh sửa dữ liệu kiểm thử hoặc ghi tệp ra máy chủ.
3. Thiết lập mem_limit và memswap_limit cùng bằng 512 MB nhằm cấm sử dụng bộ nhớ hoán đổi trên đĩa cứng.
4. Giới hạn năng lực xử lý ở mức một nhân CPU thông qua tham số nano_cpus bằng một tỷ.

Trong quá trình kiểm toán mã nguồn, nhóm thực hiện phát hiện một lỗi kỹ thuật quan trọng liên quan đến kiểm tra tràn bộ nhớ. Thuộc tính container.attrs ngay sau bước khởi tạo đã chứa sẵn một từ điển khác rỗng với cờ OOMKilled bằng false, khiến biểu thức kiểm tra cũ không gọi lại API thanh tra container sau khi chạy xong. Lỗi này đã được khắc phục bằng cách gọi trực tiếp phương thức container.reload() ngay sau container.wait(), đồng thời kiểm tra kết hợp với mã thoát 137 của hệ điều hành Linux.

### 3.5. Tầng dịch vụ dùng chung, API và giao diện Web

Tầng dịch vụ dùng chung tại tệp grader_service.py cung cấp ba hàm cốt lõi gồm load_assignment_config để đọc tham số từ config.yaml kèm giá trị mặc định an toàn, list_assignments để quét tự động các bài tập hợp lệ trong thư mục assignments, và grade_submission để điều phối toàn bộ quá trình chấm.

Công cụ dòng lệnh CLI tại tệp cli.py được xây dựng bằng thư viện Click, hỗ trợ các tùy chọn gồm đường dẫn bài nộp, thư mục bài tập, cờ chạy cục bộ, thời gian giới hạn tùy chỉnh, định dạng đầu ra text hoặc json và đường dẫn lưu tệp báo cáo.

Máy chủ REST API tại tệp api.py xây dựng bằng FastAPI (FastAPI, 2024) cung cấp ba điểm cuối chính gồm GET /health để kiểm tra kết nối Docker Engine, GET /assignments để trả về danh sách bài tập kèm nội dung đề bài, và POST /grade để tiếp nhận tệp tải lên qua multipart form. Máy chủ thực hiện xác thực phần mở rộng tệp và sự tồn tại của bài tập, trả về mã lỗi HTTP 400 hoặc 404 khi đầu vào không hợp lệ.

Giao diện web tại tệp app.py xây dựng bằng Streamlit (Streamlit, 2024) bổ sung đường dẫn gốc dự án vào danh sách tìm kiếm mô đun để hoạt động ổn định khi khởi chạy trực tiếp. Giao diện hỗ trợ kết nối tới máy chủ FastAPI và tự động chuyển sang chế độ gọi trực tiếp tầng dịch vụ nếu máy chủ API chưa bật, kiểm tra trạng thái phản hồi HTTP trước khi phân tích dữ liệu, và hiển thị trực quan bốn thẻ chỉ số gồm trạng thái, điểm số, thời gian chạy và bộ nhớ đỉnh.

---

## 4. Thực nghiệm và Đánh giá

### 4.1. Môi trường và bộ bài tập thực nghiệm

Quá trình thực nghiệm được tiến hành trên máy trạm chạy hệ điều hành Windows với bộ xử lý Intel Core i7-11800H, Python 3.15.2 ở chế độ cục bộ và Docker Desktop phiên bản 29.9.3 với image Linux Python 3.11 ở chế độ Sandbox.

Hệ thống được kiểm chứng trên bộ ba bài tập mẫu đại diện cho lộ trình môn Học máy như tổng hợp trong Bảng 4.

| Bài tập | Yêu cầu thuật toán và hàm chấm | Kích thước dữ liệu | Phân bổ điểm và tiêu chí |
| :--- | :--- | :--- | :--- |
| Bài tập 1 | compute_mse, fit_linear_regression (Normal Equation), gradient_descent bằng NumPy | 50 mẫu tổng hợp sinh với seed 42 | 20 điểm MSE, 40 điểm Normal Equation, 40 điểm Gradient Descent |
| Bài tập 2 | euclidean_distance, gini_impurity, predict_knn, predict_decision_tree bằng NumPy | Tập phân loại 3 lớp gồm 105 mẫu huấn luyện và 45 mẫu kiểm thử | 20 điểm khoảng cách, 20 điểm Gini, 30 điểm KNN và 30 điểm Decision Tree theo ngưỡng Macro F1 |
| Bài tập 3 | build_and_predict xây dựng Scikit-learn Pipeline xử lý dữ liệu khuyết | Tập nhị phân 6 đặc trưng gồm 210 mẫu huấn luyện và 90 mẫu kiểm thử có 8% giá trị NaN | 30 điểm kiểm tra đối tượng Pipeline hợp lệ, 70 điểm đánh giá Macro F1 theo ngưỡng |

**Bảng 4:** Tổng hợp cấu trúc và tiêu chí đánh giá của ba bài tập thực nghiệm mẫu.

### 4.2. Kết quả kiểm thử tự động và kiểm thử giao diện

Bộ kiểm thử tự động gồm 20 kịch bản đơn vị và tích hợp viết bằng pytest đã vượt qua toàn bộ với tỷ lệ thành công 100 phần trăm trong thời gian 8,99 giây. Phạm vi bao phủ của bộ kiểm thử được phân bổ như sau:
1. Tệp test_api.py gồm 6 kịch bản kiểm tra điểm cuối kiểm tra sức khỏe hệ thống, liệt kê bài tập, chấm bài Python và Jupyter Notebook qua HTTP, cùng kiểm tra từ chối phần mở rộng sai và bài tập không tồn tại.
2. Tệp test_hardening.py gồm 7 kịch bản kiểm tra phân loại đủ năm trạng thái lỗi, giả lập kiểm tra container.reload() khi xảy ra tràn bộ nhớ Docker và kiểm tra đọc tệp cấu hình YAML.
3. Tệp test_metric_evaluator.py gồm 5 kịch bản kiểm tra tính toán chỉ số phân loại, hồi quy, chấm điểm bậc thang theo hai chiều và định dạng ma trận nhầm lẫn.
4. Tệp test_extractor.py và test_runner_generator.py gồm 2 kịch bản kiểm tra bóc tách cell theo nhãn, loại bỏ magic commands và tiêm seed cố định.

Trong phiên kiểm thử trực tiếp trên trình duyệt với giao diện Streamlit kết nối tới FastAPI cho bài nộp sổ tay của Bài tập 2, hệ thống hiển thị chính xác trạng thái đạt, điểm số 100 trên 100, thời gian thực thi 4,859 giây, bộ nhớ đỉnh 86,55 MB cùng bảng ma trận nhầm lẫn hoàn chỉnh như minh họa ở Hình 3.

### 4.3. Kết quả đo đạc hiệu năng và an toàn hệ thống

Mỗi kịch bản trên ba bài tập mẫu được chạy lặp lại hai lần ở cả hai chế độ cục bộ và Docker Sandbox thông qua kịch bản benchmark tự động để ghi nhận thời gian thực thi trung bình và bộ nhớ đỉnh. Kết quả tổng hợp được trình bày trong Bảng 5.

| Bài tập | Tệp nộp mẫu | Kết quả chấm | Local (giây) | Docker (giây) | RAM Local (MB) | RAM Docker (MB) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| Bài 1 | sample_solution_correct.py | Đạt (100/100) | 0,404 | 0,861 | 0,986 | 0,007 |
| Bài 1 | sample_solution_correct.ipynb | Đạt (100/100) | 0,190 | 0,722 | 0,986 | 0,007 |
| Bài 1 | sample_solution_wrong.py | Sai kết quả (0/100) | 0,151 | 0,681 | 0,984 | 0,012 |
| Bài 1 | sample_solution_timeout.py | Quá thời gian (0/100) | 3,010 | 3,282 | N/A | N/A |
| Bài 2 | sample_correct.py | Đạt (100/100) | 4,605 | 3,866 | 86,551 | 34,535 |
| Bài 2 | sample_correct.ipynb | Đạt (100/100) | 4,631 | 3,598 | 86,552 | 34,538 |
| Bài 2 | sample_low_f1.py | Sai kết quả (40/100) | 4,341 | 3,115 | 86,553 | 34,537 |
| Bài 3 | sample_correct.py | Đạt (100/100) | 5,178 | 4,927 | 93,699 | 59,970 |
| Bài 3 | sample_correct.ipynb | Đạt (100/100) | 5,201 | 4,755 | 93,699 | 59,972 |
| Bài 3 | sample_no_preprocessing.py | Sai kết quả (0/100) | 4,424 | 3,202 | 90,054 | 37,515 |

**Bảng 5:** So sánh thời gian thực thi và bộ nhớ đỉnh giữa chế độ cục bộ và Docker Sandbox.

Số liệu thực nghiệm cho thấy sự khác biệt rõ rệt về đặc tính hiệu năng giữa hai môi trường. Đối với các bài toán nhẹ chỉ sử dụng thư viện NumPy như Bài tập 1, chế độ Docker tốn thêm khoảng 0,53 giây chi phí khởi tạo và thu hồi container. Ngược lại, đối với các bài toán nạp thư viện Scikit-learn như Bài tập 2 và Bài tập 3, môi trường container Linux thực thi nhanh hơn từ 10 phần trăm đến 22 phần trăm và tiêu tốn ít bộ nhớ đỉnh hơn đáng kể so với môi trường Windows chủ (34,538 MB so với 86,552 MB ở Bài tập 2). Nguyên nhân là do cơ chế nạp thư viện động và quản lý trang nhớ của nhân Linux hiệu quả hơn so với hệ thống tệp Windows khi khởi tạo tiến trình Python mới. Cơ chế ngắt vòng lặp vô hạn hoạt động chính xác quanh ngưỡng cấu hình 3 giây với độ lệch chuẩn thấp (dưới 0,01 giây) ở cả hai chế độ.

Bên cạnh hiệu năng, hệ thống đã vượt qua toàn bộ bốn kịch bản kiểm thử an toàn và xử lý ngoại lệ trong Docker Sandbox như trình bày ở Bảng 6.

| Kịch bản kiểm thử an toàn | Kết quả kỳ vọng | Kết quả ghi nhận thực tế | Đánh giá |
| :--- | :--- | :--- | :---: |
| Mã nguồn lỗi cú pháp | COMPILATION_ERROR | COMPILATION_ERROR | Đạt |
| Mã nguồn lỗi chia cho không | RUNTIME_ERROR | RUNTIME_ERROR | Đạt |
| Kết nối mạng ra Internet trong Docker | Bị chặn | Bị chặn với lỗi URLError | Đạt |
| Ghi đè tệp vào thư mục gắn chỉ đọc | Bị chặn | Bị chặn với lỗi OSError | Đạt |

**Bảng 6:** Kết quả kiểm thử an toàn và cô lập tài nguyên trong Docker Sandbox.

### 4.4. Thảo luận hạn chế và hướng phát triển

Hệ thống hiện tại vẫn tồn tại ba hạn chế kỹ thuật cần tiếp tục hoàn thiện ở các phiên bản sau. Thứ nhất, kiến trúc xử lý đang thực thi đồng bộ theo từng yêu cầu, có thể gây nghẽn nếu hàng trăm sinh viên nộp bài đồng thời. Thứ hai, image sandbox mới cấu hình cho CPU, chưa tích hợp trình điều khiển GPU cho các bài tập học sâu quy mô lớn. Thứ ba, giao diện web chưa tích hợp cơ chế xác thực tài khoản và lưu trữ lịch sử bài nộp vào cơ sở dữ liệu lâu dài.

Trong tương lai, đề tài có thể mở rộng theo hướng bổ sung hàng đợi tác vụ bất đồng bộ bằng Redis kết hợp Celery, hỗ trợ chấm bài bằng tệp dự đoán CSV theo mô hình thi đấu dữ liệu, và bổ sung kết nối cơ sở dữ liệu để quản lý điểm số theo lớp học phần.

---

## 5. Kết luận

Dự án đã hoàn thành toàn bộ các mục tiêu đề ra ban đầu trong khung thời gian thực hiện. Hệ thống UET ML Autograder phiên bản 1.1.0 giải quyết hiệu quả các bài toán đặc thù của môn Học máy thông qua mô đun bóc tách sổ tay Jupyter Notebook, cơ chế cố định seed ngẫu nhiên, đánh giá định lượng theo ngưỡng điểm kèm ma trận nhầm lẫn và cô lập thực thi an toàn bằng Docker Sandbox.

Kết quả kiểm thử tự động đạt 20 trên 20 kịch bản thành công, bộ số liệu thực nghiệm trên cả ba bài tập mẫu chứng minh tính ổn định về độ trễ, mức tiêu thụ bộ nhớ hợp lý và khả năng ngăn chặn triệt để các rủi ro truy cập mạng cũng như ghi đè hệ thống tệp. Toàn bộ mã nguồn, tài liệu đặc tả và kết quả benchmark đã được quản lý chặt chẽ theo quy trình phát triển dựa trên đặc tả và sẵn sàng triển khai thử nghiệm cho hoạt động giảng dạy thực tế.

---

## Tài liệu tham khảo

Docker Inc. (2024) *Docker SDK for Python Documentation*. Available at: https://docker-py.readthedocs.io.

FastAPI (2024) *FastAPI Documentation*. Available at: https://fastapi.tiangolo.com.

Pedregosa, F. et al. (2011) 'Scikit-learn: Machine Learning in Python', *Journal of Machine Learning Research*, 12, pp. 2825-2830.

Project Jupyter (2024) *nbformat Documentation*. Available at: https://nbformat.readthedocs.io.

Streamlit (2024) *Streamlit Documentation*. Available at: https://docs.streamlit.io.

UC Berkeley Data Science Education Program (2024) *Otter-Grader Documentation*. Available at: https://otter-grader.readthedocs.io.

---

## Phụ lục

### A. Cấu trúc thư mục mã nguồn dự án

```text
uet-ml-autograder/
├── assignments/
│   ├── 01_linear_regression/
│   ├── 02_knn_decision_tree/
│   └── 03_sklearn_pipeline/
├── benchmarks/
│   ├── results.json, summary.md
│   └── docker/
├── docker/
│   └── Dockerfile.grader
├── docs/
│   └── bao_cao_du_an_khoa_hoc.pdf
├── scripts/
│   └── run_benchmark.py
├── specs/
│   ├── 001-core-grader-engine/
│   ├── 002-metric-evaluation/
│   ├── 003-web-interface/
│   └── 004-benchmark-assignment03/
├── src/
│   ├── cli.py
│   ├── evaluator/
│   ├── extractor/
│   ├── sandbox/
│   ├── service/
│   └── web/
└── tests/
```

### B. Mẫu tệp cấu hình bài tập (config.yaml)

```yaml
assignment_id: 02_knn_decision_tree
timeout_seconds: 20
mem_limit: 512m
random_seed: 42
max_score: 100
metrics:
  primary: macro_f1
  thresholds:
    - min: 0.80
      points: 70
      label: EXCELLENT
```

### C. Hướng dẫn cài đặt và vận hành nhanh

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
docker build -t uet-ml-sandbox:latest -f docker/Dockerfile.grader .
.venv\Scripts\python.exe -m src.cli --submission assignments/02_knn_decision_tree/sample_correct.ipynb --assignment assignments/02_knn_decision_tree
.venv\Scripts\uvicorn.exe src.web.api:app --host 127.0.0.1 --port 8000
.venv\Scripts\streamlit.exe run src/web/app.py --server.port 8501
```
