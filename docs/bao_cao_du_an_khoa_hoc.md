# BÁO CÁO DỰ ÁN KHOA HỌC

**Đề tài:** Xây dựng hệ thống chấm bài tập cho môn Học máy (UET ML Autograder)

**Học phần:** Dự án khoa học

**Đơn vị:** Trường Đại học Công nghệ, Đại học Quốc gia Hà Nội

**Giảng viên hướng dẫn:** TS. Nghiêm Nguyễn Việt Dũng

**Sinh viên thực hiện:** Hoàng Khánh Nam

**Mã số sinh viên:** 23021640

---

## MỤC LỤC

1. Đặt vấn đề và Tổng quan
2. Phân tích và Thiết kế Hệ thống
3. Cài đặt Hệ thống
4. Thực nghiệm và Đánh giá
5. Kết luận

Tài liệu tham khảo

Phụ lục: Hướng dẫn cài đặt và vận hành hệ thống

---

## 1. Đặt vấn đề và Tổng quan

### 1.1. Bối cảnh và đặc thù bài tập môn Học máy

Các hệ thống chấm bài lập trình tự động truyền thống thường được thiết kế cho nhóm môn Cấu trúc dữ liệu và Giải thuật. Những hệ thống này chủ yếu nhận mã nguồn đơn lẻ, biên dịch và so khớp chính xác từng ký tự đầu ra với tập dữ liệu kiểm thử chuẩn. Khi áp dụng trực tiếp mô hình đó cho môn Học máy, quá trình đánh giá gặp bốn rào cản kỹ thuật đặc trưng.

Thứ nhất, thuật toán Học máy mang tính bất định. Nhiều bước tính toán như khởi tạo trọng số, chia tách tập dữ liệu hay lấy mẫu ngẫu nhiên có thể tạo ra kết quả khác nhau giữa các lần chạy nếu không kiểm soát bộ sinh số ngẫu nhiên.

Thứ hai, tiêu chí đánh giá không dựa trên so khớp chuỗi ký tự tuyệt đối. Hệ thống chấm cần kiểm tra tính đúng đắn của các hàm toán học trong phạm vi dung sai số học cho phép, đồng thời đánh giá chất lượng mô hình trên tập dữ liệu kiểm thử ẩn thông qua các độ đo định lượng như Accuracy, Macro F1 hoặc MSE theo bảng ngưỡng điểm.

Thứ ba, định dạng nộp bài phổ biến của sinh viên là sổ tay Jupyter Notebook có phần mở rộng ipynb. Tệp sổ tay chứa xen kẽ văn bản giải thích, biểu đồ trực quan, mã lệnh hệ thống và các khối mã nguồn cài đặt thuật toán.

Thứ tư, quá trình thực thi mã nguồn Học máy tiêu tốn nhiều tài nguyên tính toán và tiềm ẩn rủi ro mất an toàn hệ thống. Sinh viên có thể vô tình viết vòng lặp vô hạn, cấp phát mảng vượt quá bộ nhớ vật lý hoặc thực hiện truy vấn mạng ra bên ngoài để gian lận kết quả.

### 1.2. Khảo sát hiện trạng và khoảng trống kỹ thuật

Trên thế giới, một số nền tảng chấm bài tự động phổ biến gồm Gradescope và Otter-Grader do Đại học UC Berkeley phát triển. Gradescope là dịch vụ thương mại đóng mã nguồn, khó tùy biến cho hạ tầng nội bộ của bộ môn. Otter-Grader hỗ trợ tốt sổ tay Jupyter nhưng có kiến trúc cồng kềnh với nhiều phụ thuộc phức tạp, đòi hỏi cấu hình sâu khi muốn ngắt hoàn toàn kết nối mạng và kiểm soát chi tiết giới hạn bộ nhớ trên từng container.

Từ thực tế đó, đề tài lựa chọn hướng tự thiết kế và cài đặt một lõi chấm bài tinh gọn bằng ngôn ngữ Python kết hợp trực tiếp với Docker SDK. Giải pháp này giúp làm chủ hoàn toàn quy trình trích xuất mã nguồn, cô lập tài nguyên thực thi và tích hợp linh hoạt giao diện web phục vụ giảng dạy tại Trường Đại học Công nghệ.

### 1.3. Mục tiêu và phạm vi đề tài

Mục tiêu của dự án là xây dựng hoàn chỉnh hệ thống chấm bài tập tự động cho môn Học máy với tên gọi UET ML Autograder. Hệ thống tập trung giải quyết ba yêu cầu trọng tâm gồm cô lập môi trường thực thi bằng Docker, kiểm soát tính bất định bằng cơ chế tiêm seed ngẫu nhiên, và hỗ trợ chấm đồng thời tệp Python thuần cùng sổ tay Jupyter Notebook.

Về phạm vi bài tập, đề tài tập trung vào các bài toán lập trình thuật toán Học máy kinh điển từ đầu bằng thư viện NumPy và các bài toán xây dựng quy trình xử lý dữ liệu bằng thư viện Scikit-learn. Các bài toán học sâu đòi hỏi tăng tốc phần cứng GPU hoặc hàng đợi xử lý bất đồng bộ quy mô lớn được xếp vào hướng mở rộng trong tương lai.

---

## 2. Phân tích và Thiết kế Hệ thống

### 2.1. Yêu cầu chức năng và phi chức năng

Về mặt chức năng, hệ thống cần đáp ứng đầy đủ năm nhóm yêu cầu chính:
1. Hỗ trợ tiếp nhận và trích xuất mã nguồn từ cả tệp Python và sổ tay Jupyter Notebook, tự động loại bỏ các lệnh đặc thù của môi trường tương tác.
2. Cho phép cấu hình linh hoạt thời gian giới hạn, dung lượng bộ nhớ tối đa và giá trị seed ngẫu nhiên cho từng bài tập thông qua tệp cấu hình YAML.
3. Đánh giá bài làm theo hai hình thức kết hợp gồm kiểm thử đơn vị cho từng hàm toán học với dung sai sai số và đánh giá độ đo chất lượng mô hình theo bậc thang ngưỡng điểm.
4. Phân loại rõ ràng năm trạng thái kết quả khi bài nộp không đạt gồm lỗi biên dịch cú pháp, lỗi thực thi runtime, sai kết quả thuật toán, vượt quá giới hạn thời gian và vượt quá giới hạn bộ nhớ.
5. Cung cấp đầy đủ ba kênh tương tác gồm giao diện dòng lệnh CLI xuất kết quả dạng văn bản hoặc JSON, dịch vụ REST API và giao diện web trực quan cho sinh viên.

Về mặt phi chức năng, quá trình chấm bài trong môi trường chính thức bắt buộc phải cách ly mạng hoàn toàn, giới hạn tài nguyên CPU và bộ nhớ chặt chẽ, đồng thời hỗ trợ chế độ chạy cục bộ dự phòng để thuận tiện cho việc kiểm thử nhanh trên máy cá nhân.

### 2.2. Kiến trúc tổng thể hệ thống

Hệ thống được thiết kế theo kiến trúc phân tầng rõ ràng nhằm tách biệt hoàn toàn giữa giao diện tiếp nhận, tầng điều phối nghiệp vụ và môi trường thực thi cô lập.

Kiến trúc gồm năm thành phần chính:
1. Tầng giao diện tiếp nhận gồm giao diện dòng lệnh CLI, giao diện web Streamlit và máy chủ FastAPI.
2. Tầng dịch vụ dùng chung đảm nhiệm việc đọc cấu hình bài tập, gọi bộ trích xuất mã nguồn, kiểm tra cú pháp trước khi chạy và điều phối thực thi.
3. Mô đun trích xuất mã nguồn thực hiện phân tích cấu trúc JSON của sổ tay Jupyter để thu thập các khối mã cần chấm.
4. Mô đun sinh kịch bản và đánh giá thực hiện tiêm seed cố định, theo dõi bộ nhớ đỉnh và cung cấp các hàm tính độ đo phân loại, hồi quy.
5. Mô đun quản lý Sandbox chịu trách nhiệm khởi tạo, giám sát và thu hồi container Docker dùng một lần.

### 2.3. Thiết kế cấu trúc bài tập và phân loại trạng thái

Mỗi bài tập trong hệ thống được đóng gói thành một thư mục độc lập chứa bốn thành phần chuẩn gồm tệp mô tả đề bài, tệp cấu hình tham số, thư mục dữ liệu huấn luyện và kiểm thử ẩn, cùng bộ kiểm thử tự động. Việc tách biệt này giúp giảng viên dễ dàng bổ sung bài tập mới mà không cần chỉnh sửa mã nguồn lõi của hệ thống chấm.

Hệ thống phân loại kết quả thực thi thành sáu trạng thái cụ thể. Trạng thái đạt toàn bộ kiểm thử trả về mã thoát bằng không. Lỗi biên dịch cú pháp được phát hiện sớm trước khi nạp vào container. Lỗi vượt quá giới hạn thời gian xảy ra khi tiến trình vượt ngưỡng cấu hình. Lỗi vượt quá giới hạn bộ nhớ được xác định thông qua cờ tràn bộ nhớ của Docker. Trường hợp chương trình hoàn tất kiểm thử nhưng điểm số thấp hơn mức tối đa được gán nhãn sai kết quả, còn các ngoại lệ phát sinh khiến bộ kiểm thử dừng đột ngột được gán nhãn lỗi thực thi.

---

## 3. Cài đặt Hệ thống

### 3.1. Mô đun trích xuất mã nguồn Jupyter Notebook

Mô đun trích xuất được cài đặt bằng thư viện nbformat để đọc sổ tay theo chuẩn phiên bản 4. Hệ thống chỉ thu thập các khối mã nguồn có gắn thẻ metadata grade hoặc chứa chú thích đánh dấu quy ước trong mã nguồn. Đối với từng dòng lệnh trong khối mã được chọn, bộ lọc tự động nhận diện và vô hiệu hóa các lệnh ma thuật bắt đầu bằng ký tự phần trăm hoặc dấu chấm than nhằm ngăn chặn lỗi cú pháp khi thực thi bằng trình thông dịch Python tiêu chuẩn.

### 3.2. Mô đun sinh kịch bản và kiểm soát tính tất định

Trước khi thực thi, mô đun sinh kịch bản ghép nối phần đầu kiểm soát môi trường, mã nguồn đã trích xuất của sinh viên và bộ kiểm thử của giảng viên thành một tệp thực thi duy nhất. Phần đầu tự động khởi tạo giá trị seed cố định mặc định bằng 42 cho thư viện chuẩn random, thư viện NumPy và thư viện PyTorch nếu được cài đặt trong môi trường. Đồng thời, hệ thống kích hoạt thư viện tracemalloc kết hợp cơ chế ghi nhận khi thoát tiến trình để đo lượng bộ nhớ đỉnh tiêu thụ trong quá trình chạy mà không làm ảnh hưởng đến đầu ra chuẩn của bài nộp.

### 3.3. Mô đun đánh giá độ đo định lượng

Mô đun đánh giá độ đo cung cấp các hàm tính toán chuẩn hóa cho cả hai nhóm bài toán chính. Đối với bài toán phân loại, hệ thống tính toán các chỉ số Accuracy, Precision, Recall và Macro F1 dựa trên thư viện Scikit-learn, đồng thời sinh bảng ma trận nhầm lẫn dạng văn bản giúp sinh viên quan sát chi tiết sai sót giữa các lớp. Đối với bài toán hồi quy, hệ thống tính toán các chỉ số MSE, MAE và hệ số xác định R2. Cơ chế chấm điểm bậc thang cho phép giảng viên định nghĩa nhiều mức ngưỡng điểm khác nhau cho cả tiêu chí càng lớn càng tốt và càng nhỏ càng tốt.

### 3.4. Mô đun quản lý Docker Sandbox

Môi trường thực thi cách ly được xây dựng trên nền image Python 3.11 tối giản, cài đặt sẵn các thư viện khoa học chuẩn và thiết lập tài khoản người dùng không đặc quyền để hạn chế rủi ro leo thang đặc quyền. Khi khởi tạo container qua thư viện Docker SDK, hệ thống áp dụng đồng thời bốn lớp bảo vệ gồm vô hiệu hóa hoàn toàn card mạng, gắn thư mục bài làm ở chế độ chỉ đọc, giới hạn dung lượng bộ nhớ RAM và bộ nhớ hoán đổi tối đa 512 MB, và giới hạn tài nguyên xử lý ở mức một nhân CPU.

Sau khi lệnh chờ kết thúc, hệ thống thực hiện tải lại trạng thái mới nhất của container trước khi kiểm tra cờ tràn bộ nhớ và mã thoát hệ thống nhằm đảm bảo phát hiện chính xác các trường hợp bị nhân hệ điều hành ngắt do cấp phát vượt ngưỡng RAM. Toàn bộ container tạm thời đều được thu hồi và xóa bỏ ngay trong khối dọn dẹp sau khi lấy xong nhật ký thực thi.

### 3.5. Tầng dịch vụ dùng chung, API và giao diện Web

Tầng dịch vụ dùng chung thống nhất toàn bộ quy trình chấm bài giữa công cụ dòng lệnh CLI và máy chủ FastAPI. Giao diện dòng lệnh hỗ trợ tùy chọn đường dẫn bài nộp, thư mục bài tập, chế độ chạy cục bộ dự phòng, giới hạn thời gian và xuất báo cáo định dạng JSON có cấu trúc.

Máy chủ FastAPI cung cấp ba điểm cuối chính gồm kiểm tra trạng thái kết nối Docker, liệt kê danh sách bài tập kèm nội dung đề bài, và tiếp nhận tệp bài nộp để chấm điểm. Giao diện web xây dựng bằng Streamlit tự động kết nối tới máy chủ FastAPI hoặc chuyển sang gọi trực tiếp tầng dịch vụ ở chế độ độc lập, hiển thị trực quan trạng thái, điểm số, thời gian chạy, bộ nhớ đỉnh và nhật ký chi tiết của từng bài kiểm thử.

---

## 4. Thực nghiệm và Đánh giá

### 4.1. Môi trường và bộ bài tập thực nghiệm

Quá trình thực nghiệm được tiến hành trên máy trạm chạy hệ điều hành Windows với bộ xử lý Intel Core i7-11800H, Python 3.15.2 ở chế độ cục bộ và Docker Desktop phiên bản 29.9.3 với image Linux Python 3.11 ở chế độ Sandbox.

Nhóm nghiên cứu đã xây dựng bộ ba bài tập mẫu đại diện cho lộ trình môn Học máy:
1. Bài tập 1 yêu cầu cài đặt hàm mất mát MSE, nghiệm giải tích Normal Equation và thuật toán tối ưu Gradient Descent từ đầu bằng NumPy.
2. Bài tập 2 yêu cầu cài đặt hàm khoảng cách Euclid, độ bất thuần Gini, thuật toán phân loại K-Nearest Neighbors và cây quyết định CART trên tập dữ liệu phân loại ba lớp gồm 105 mẫu huấn luyện và 45 mẫu kiểm thử.
3. Bài tập 3 yêu cầu xây dựng Pipeline bằng Scikit-learn kết hợp xử lý giá trị khuyết, chuẩn hóa đặc trưng và bộ phân lớp trên tập dữ liệu nhị phân gồm 210 mẫu huấn luyện và 90 mẫu kiểm thử có chứa khoảng 8 phần trăm giá trị khuyết.

### 4.2. Kết quả kiểm thử tự động và kiểm thử giao diện

Bộ kiểm thử tự động gồm 20 kịch bản đơn vị và tích hợp viết bằng pytest đã vượt qua toàn bộ với tỷ lệ thành công 100 phần trăm trong thời gian 8,99 giây. Các kịch bản bao phủ đầy đủ mô đun bóc tách sổ tay, tiêm seed ngẫu nhiên, tính toán độ đo, chấm điểm theo ngưỡng, cấu hình YAML, kiểm tra cả năm trạng thái lỗi và kiểm thử các điểm cuối của FastAPI.

Trong phiên kiểm thử trực tiếp trên trình duyệt với giao diện Streamlit kết nối tới FastAPI cho bài nộp sổ tay của Bài tập 2, hệ thống hiển thị chính xác trạng thái đạt, điểm số 100 trên 100, thời gian thực thi 4,859 giây, bộ nhớ đỉnh 86,55 MB cùng bảng ma trận nhầm lẫn hoàn chỉnh (Hình 2).

![Kết quả chấm bài thực tế trên giao diện Web Streamlit](images/streamlit_demo_result.png)

*Hình 2: Kết quả chấm bài thực tế trên giao diện Web Streamlit kết nối FastAPI.*

### 4.3. Kết quả đo đạc hiệu năng và an toàn hệ thống

Mỗi kịch bản trên ba bài tập mẫu được chạy lặp lại hai lần ở cả hai chế độ cục bộ và Docker Sandbox để ghi nhận thời gian thực thi trung bình và bộ nhớ đỉnh. Kết quả tổng hợp được trình bày trong Bảng 1.

| Bài tập | Tệp nộp mẫu | Kết quả chấm | Thời gian Local (giây) | Thời gian Docker (giây) | RAM đỉnh Local (MB) | RAM đỉnh Docker (MB) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| Bài 1 | sample_solution_correct.py | Đạt (100/100) | 0,404 | 0,861 | 0,986 | 0,007 |
| Bài 1 | sample_solution_correct.ipynb | Đạt (100/100) | 0,190 | 0,722 | 0,986 | 0,007 |
| Bài 1 | sample_solution_wrong.py | Sai kết quả (0/100) | 0,151 | 0,681 | 0,984 | 0,012 |
| Bài 1 | sample_solution_timeout.py | Quá thời gian (0/100) | 3,010 | 3,282 | Không ghi nhận | Không ghi nhận |
| Bài 2 | sample_correct.py | Đạt (100/100) | 4,605 | 3,866 | 86,551 | 34,535 |
| Bài 2 | sample_correct.ipynb | Đạt (100/100) | 4,631 | 3,598 | 86,552 | 34,538 |
| Bài 2 | sample_low_f1.py | Sai kết quả (40/100) | 4,341 | 3,115 | 86,553 | 34,537 |
| Bài 3 | sample_correct.py | Đạt (100/100) | 5,178 | 4,927 | 93,699 | 59,970 |
| Bài 3 | sample_correct.ipynb | Đạt (100/100) | 5,201 | 4,755 | 93,699 | 59,972 |
| Bài 3 | sample_no_preprocessing.py | Sai kết quả (0/100) | 4,424 | 3,202 | 90,054 | 37,515 |

**Bảng 1:** So sánh thời gian thực thi và lượng bộ nhớ đỉnh giữa chế độ cục bộ và Docker Sandbox.

Số liệu thực nghiệm cho thấy sự khác biệt rõ rệt về đặc tính hiệu năng giữa hai môi trường. Đối với các bài toán nhẹ chỉ sử dụng thư viện NumPy như Bài tập 1, chế độ Docker tốn thêm khoảng 0,53 giây chi phí khởi tạo container. Ngược lại, đối với các bài toán nạp thư viện Scikit-learn như Bài tập 2 và Bài tập 3, môi trường container Linux thực thi nhanh hơn từ 10 phần trăm đến 22 phần trăm và tiêu tốn ít bộ nhớ đỉnh hơn đáng kể so với môi trường Windows chủ. Cơ chế ngắt vòng lặp vô hạn hoạt động chính xác quanh ngưỡng cấu hình 3 giây ở cả hai chế độ.

Bên cạnh hiệu năng, hệ thống đã vượt qua toàn bộ bốn kịch bản kiểm thử an toàn và xử lý ngoại lệ trong Docker Sandbox như trình bày ở Bảng 2.

| Kịch bản kiểm thử an toàn | Kết quả kỳ vọng | Kết quả ghi nhận thực tế | Đánh giá |
| :--- | :--- | :--- | :---: |
| Mã nguồn lỗi cú pháp | COMPILATION_ERROR | COMPILATION_ERROR | Đạt |
| Mã nguồn lỗi chia cho không | RUNTIME_ERROR | RUNTIME_ERROR | Đạt |
| Kết nối mạng ra Internet trong Docker | Bị chặn | Bị chặn với lỗi URLError | Đạt |
| Ghi đè tệp vào thư mục gắn chỉ đọc | Bị chặn | Bị chặn với lỗi OSError | Đạt |

**Bảng 2:** Kết quả kiểm thử an toàn và cô lập tài nguyên trong Docker Sandbox.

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

## Phụ lục: Hướng dẫn cài đặt và vận hành hệ thống

1. Tạo môi trường ảo và cài đặt thư viện phụ thuộc:

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

2. Xây dựng Docker image cho môi trường Sandbox:

```powershell
docker build -t uet-ml-sandbox:latest -f docker/Dockerfile.grader .
```

3. Chạy chấm một bài nộp qua giao diện dòng lệnh CLI:

```powershell
.venv\Scripts\python.exe -m src.cli --submission assignments/02_knn_decision_tree/sample_correct.ipynb --assignment assignments/02_knn_decision_tree
```

4. Khởi chạy máy chủ API và giao diện Web:

```powershell
.venv\Scripts\uvicorn.exe src.web.api:app --host 127.0.0.1 --port 8000
.venv\Scripts\streamlit.exe run src/web/app.py --server.port 8501
```
