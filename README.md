# Trường Alo: Sáng mai có tiết dạy

Project game 3D cho môn học, dùng Unity và Blender. Repository hiện lưu **mã nguồn, cảnh thử nghiệm, tài nguyên và hồ sơ thiết kế** để tiếp tục làm trên máy khác; **chưa có game hoàn chỉnh hoặc bản WebGL đã kiểm tra**.

## Mở trên máy khác

```bash
git clone https://github.com/builevi/landing-page.git
cd landing-page
```

1. Cài Unity Editor **6000.3.28f1** qua Unity Hub. Cài thêm WebGL Build Support nếu cần build cho trình duyệt. Mỗi máy tự đăng nhập và kích hoạt license Unity phù hợp.
2. Trong Unity Hub, chọn **Add project from disk** và mở thư mục **`TruongAlo`**. Unity sẽ tự tạo Library và tải các package từ manifest/lockfile.
3. Mở `TruongAlo/Assets/Scenes/BedroomReview.unity` để xem cảnh blockout cũ. Đây là bản thử nghiệm đã bị đánh giá chưa đạt về nhân vật, không phải tạo hình cuối cùng.
4. Dùng **Blender 4.3.2** để mở `Docs/Design/RoomV2/meshes/bedroom-v2.blend` và tiếp tục sửa bản phòng 3D. Các file `.blend` của từng món là thư viện tài nguyên; có thể đưa collection vào cảnh qua **File → Append**.

Mã dựng cảnh thử Unity ở `TruongAlo/Assets/Editor/BedroomStageBuilder.cs`. Lệnh menu **Truong Alo → Build Stage 1 Bedroom** tạo lại cảnh blockout và thay thế cảnh đang mở; lưu các chỉnh sửa riêng trước khi dùng lệnh này.

## Trạng thái cần giữ khi code tiếp

- Chủ dự án đã duyệt ảnh mẫu nhân vật/nội thất và bố trí phòng. Tham chiếu nhân vật đúng là `Docs/Design/RoomV2/images/character.png`, dựa theo ảnh được cung cấp và mô tả người khoảng 80 kg, bụng bia vừa phải.
- **Nhân vật 3D chưa đạt mẫu đã duyệt.** Bản dựng thủ công và các thử nghiệm tái dựng/texture còn lỗi, đặc biệt ở góc nghiêng. Không dùng các bản thử làm nhân vật hoàn thiện hoặc hiểu việc duyệt ảnh mẫu là duyệt mesh.
- Các tài nguyên trong `Docs/Design/RoomV2/character-rework/` là thử nghiệm chưa được chấp nhận. Đọc `STATUS.md`, `projection-notes.json` và `milestone-reviews.json` trước khi sử dụng.
- Phạm vi hiện tại vẫn là **bước 1: phòng ngủ, nhân vật, camera**. Chờ chủ dự án kiểm tra đạt trước khi phát triển gameplay bước 2.
- **Ngân sách dịch vụ: 0 đồng.** Không gọi Meshy, tạo ảnh AI tiêu credit, mua asset, dùng hosting/build trả phí hoặc nâng gói trả phí. Chính sách nằm trong `Docs/Design/RoomV2/cost-policy.json`.

## Tài liệu và tài nguyên

| Đường dẫn | Nội dung |
| --- | --- |
| `Docs/Design/GAME_BRIEF.md` | Kịch bản 7 bước và hướng game |
| `Docs/Design/RoomV2/REVIEW.md` | Thiết kế phòng và cập nhật trạng thái |
| `Docs/Design/RoomV2/images/` | Ảnh tham chiếu và prompt |
| `Docs/Design/RoomV2/meshes/` | Nguồn Blender, script dựng và kiểm tra hình học |
| `Docs/Design/RoomV2/renders/` | Ảnh render thử từ Blender |
| `Docs/Design/RoomV2/milestone-reviews.json` | Phê duyệt thiết kế và trạng thái chưa đạt của mô hình |
| `TruongAlo/` | Project Unity và tài nguyên cảnh blockout |

Các script tái dựng cục bộ có đường dẫn máy đám mây `/workspace`; chúng không bắt buộc để mở và chỉnh sửa nguồn Blender đã lưu. Trọng số mô hình, môi trường Python, Unity Editor, token đăng nhập và cache không nằm trong repo. Tài nguyên font Noto Sans và công cụ TripoSR có giấy phép kèm theo trong các thư mục tương ứng.

Hai tệp ZIP landing page gốc được giữ nguyên để bảo toàn nội dung repository ban đầu.
