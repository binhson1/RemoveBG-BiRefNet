from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "milo_birefnet_combined_report_revised.pdf"
FONT_DIR = Path(r"C:\Windows\Fonts")
pdfmetrics.registerFont(TTFont("Arial", str(FONT_DIR / "arial.ttf")))
pdfmetrics.registerFont(TTFont("Arial-Bold", str(FONT_DIR / "arialbd.ttf")))


def page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("Arial", 8)
    canvas.setFillColor(colors.HexColor("#5F6B7A"))
    canvas.drawString(1.7 * cm, 1.15 * cm, "Báo cáo kỹ thuật — Milo + BiRefNet")
    canvas.drawRightString(A4[0] - 1.7 * cm, 1.15 * cm, f"Trang {doc.page}")
    canvas.restoreState()


styles = getSampleStyleSheet()
styles.add(
    ParagraphStyle(
        name="TitleVN",
        parent=styles["Title"],
        fontName="Arial-Bold",
        fontSize=20,
        leading=25,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=8,
    )
)
styles.add(
    ParagraphStyle(
        name="SubTitleVN",
        parent=styles["Normal"],
        fontName="Arial",
        fontSize=10,
        leading=14,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#536878"),
        spaceAfter=14,
    )
)
styles.add(
    ParagraphStyle(
        name="H1VN",
        parent=styles["Heading1"],
        fontName="Arial-Bold",
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=8,
        spaceAfter=7,
    )
)
styles.add(
    ParagraphStyle(
        name="H2VN",
        parent=styles["Heading2"],
        fontName="Arial-Bold",
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#1F4E79"),
        spaceBefore=6,
        spaceAfter=5,
    )
)
styles.add(
    ParagraphStyle(
        name="BodyVN",
        parent=styles["BodyText"],
        fontName="Arial",
        fontSize=9.2,
        leading=13,
        spaceAfter=5,
    )
)
styles.add(
    ParagraphStyle(
        name="SmallVN",
        parent=styles["BodyText"],
        fontName="Arial",
        fontSize=7.7,
        leading=10,
    )
)
styles.add(
    ParagraphStyle(
        name="TableHeadVN",
        parent=styles["BodyText"],
        fontName="Arial-Bold",
        fontSize=8,
        leading=10,
        textColor=colors.white,
    )
)


def p(text, style="BodyVN"):
    return Paragraph(str(text), styles[style])


def table(headers, rows, widths):
    data = [[p(h, "TableHeadVN") for h in headers]]
    data += [[p(cell, "SmallVN") for cell in row] for row in rows]
    result = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    result.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E79")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#B8C5D1")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F7FA")]),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return result


story = [
    Spacer(1, 1.2 * cm),
    p("Milo + BiRefNet", "TitleVN"),
    p("Báo cáo tổng hợp: cấu hình cục bộ, kết quả RemoveBG và đối chiếu mô hình chỉnh sửa ảnh", "SubTitleVN"),
    p("Cập nhật ngày 17/07/2026 • Các chỉ số trực tuyến là ảnh chụp dữ liệu tại thời điểm lập báo cáo.", "SubTitleVN"),
    p("Tóm tắt điều hành", "H1VN"),
    p(
        "Máy thử nghiệm dùng NVIDIA GeForce GTX 1080 Ti (11 GiB VRAM). SDXL img2img chạy ổn định; "
        "BiRefNet xử lý được 3/8 tác vụ RemoveBG trên CPU FP32. Các mô hình chỉnh sửa ảnh hiện đại hơn "
        "(FLUX.2 và HunyuanImage 3.0 Instruct) vượt xa giới hạn VRAM của cấu hình này nếu chạy cục bộ."
    ),
    p("Điểm chính", "H2VN"),
    table(
        ["Hạng mục", "Kết quả / nhận định"],
        [
            ["Milo / SDXL", "Đã tạo thành công 4 ảnh; hai lượt cuối ước tính khoảng 2 phút/lượt sau khi mô hình đã warm-up."],
            ["RemoveBG / BiRefNet", "3/8 job thành công (37,5%); độ trễ trung bình 25,63 giây/ảnh, chạy CPU FP32."],
            ["Mô hình dẫn đầu open weights", "HunyuanImage 3.0 Instruct (Fal) đạt Elo 1.224, hạng 8 toàn bảng chỉnh sửa ảnh."],
            ["Lựa chọn thực tế cho máy 11 GiB", "Tiếp tục SDXL + BiRefNet. FLUX.2 klein 4B chỉ nên thử khi tối ưu/quantize; 9B, dev và HunyuanImage không phù hợp VRAM này."],
        ],
        [4.1 * cm, 12.2 * cm],
    ),
    p("1. Cấu hình máy và log Milo", "H1VN"),
    table(
        ["Thông số", "Giá trị"],
        [
            ["GPU / VRAM", "NVIDIA GeForce GTX 1080 Ti / 11,0 GiB"],
            ["CUDA / PyTorch", "CUDA 12.4 / torch 2.6.0+cu124"],
            ["Kiểu tính toán", "float16; Pascal không hỗ trợ BF16 nguyên bản"],
            ["Lượng tử hóa đã thử", "NF4"],
            ["Máy chủ Milo", "127.0.0.1:7862"],
            ["Mô hình ổn định", "SDXL img2img"],
        ],
        [4.1 * cm, 12.2 * cm],
    ),
    Spacer(1, 7),
    table(
        ["Sự kiện", "Thời gian / kết quả"],
        [
            ["Tải FLUX.1-Kontext-dev", "Khoảng 27 phút do băng thông 1–8 kB/s; cache cuối cùng 22,17 GB."],
            ["Nạp FLUX.1-Kontext-dev (NF4)", "Lỗi ngay shard 0/3, exit -1073741819 trên GPU 11 GiB."],
            ["Qwen-Image-Edit", "Đã cache 42,63 GB nhưng lỗi nạp tương tự Kontext."],
            ["SDXL img2img", "Nạp lần đầu khoảng 10–15 giây; sinh ảnh ổn định."],
            ["FLUX.2 klein 9B cục bộ", "Thử nạp khoảng 45 giây nhưng không ổn định; thiếu VRAM."],
        ],
        [5.2 * cm, 11.1 * cm],
    ),
    PageBreak(),
    p("2. Thống kê RemoveBG với BiRefNet", "H1VN"),
    p(
        "Nguồn dữ liệu: metadata/*.json của ứng dụng FastAPI RemoveBG, dùng ZhengPeng7/BiRefNet. "
        "Các job ghi nhận thành công đều chạy CPU FP32; GPU GTX 1080 Ti chưa được dùng cho pipeline này."
    ),
    table(
        ["Chỉ số", "Giá trị"],
        [
            ["Tổng số job / thành công / thất bại", "8 / 3 / 5"],
            ["Tỷ lệ thành công", "37,5%"],
            ["Độ trễ tổng trung bình / trung vị", "25,63 giây / 25,33 giây"],
            ["Nhỏ nhất / lớn nhất", "24,22 giây / 27,35 giây"],
            ["Thời gian inference trung bình", "25,58 giây"],
            ["Tiền xử lý / hậu xử lý trung bình", "23,1 ms / 33,5 ms"],
            ["Thông lượng trung bình", "0,047 MP/s"],
            ["RAM đỉnh trung bình", "2.421,9 MB"],
            ["Mask coverage / mean alpha", "54,39% / 0,5419"],
            ["Tỷ lệ biên mềm", "1,38%"],
        ],
        [7.2 * cm, 9.1 * cm],
    ),
    p("Các job thành công", "H2VN"),
    table(
        ["Job", "Kích thước", "Tổng", "Inference", "Mask", "RAM"],
        [
            ["90b93f1a", "768×1376", "25,33 s", "25,28 s", "48,96%", "2.427,16 MB"],
            ["b582fd04", "1536×1024", "24,22 s", "24,15 s", "49,08%", "2.416,11 MB"],
            ["d68a1857", "720×1280", "27,35 s", "27,31 s", "65,14%", "2.422,53 MB"],
        ],
        [2.3 * cm, 2.5 * cm, 1.8 * cm, 2.1 * cm, 2.1 * cm, 3.5 * cm],
    ),
    p("Lỗi đã ghi nhận", "H2VN"),
    table(
        ["Lỗi", "Số lần", "Nhận định"],
        [
            ["DefaultCPUAllocator: not enough memory", "1", "Thiếu RAM hệ thống khi cấp phát tensor CPU."],
            ["Input type (float) and bias type (Half) should be the same", "4", "Lệch kiểu dữ liệu FP32/FP16; đã xử lý bằng cách chạy FP32."],
        ],
        [7.5 * cm, 2.0 * cm, 6.8 * cm],
    ),
    p("Thông tin BiRefNet trực tuyến", "H2VN"),
    table(
        ["Chỉ số", "Giá trị"],
        [
            ["Tác vụ", "Tách nền / dichotomous image segmentation"],
            ["Kho trọng số cục bộ", "Khoảng 0,41 GB; phù hợp với GTX 1080 Ti"],
            ["Tham số (safetensors)", "Khoảng 220,7 triệu, chủ yếu FP16"],
            ["Kích thước đầu vào khuyến nghị", "1024 × 1024"],
            ["Giấy phép", "MIT; không gated"],
        ],
        [7.2 * cm, 9.1 * cm],
    ),
    PageBreak(),
    p("3. Đối chiếu trực tuyến: các mô hình chỉnh sửa ảnh", "H1VN"),
    p(
        "Nguồn chính: Artificial Analysis, Image Editing Leaderboard (truy cập 17/07/2026). "
        "Elo được suy ra từ bình chọn mù của người dùng trong Image Arena; khoảng tin cậy 95% và số mẫu "
        "giúp đánh giá độ ổn định của thứ hạng. Giá API là chi phí tham chiếu cho 1.000 ảnh 1024×1024 "
        "theo thiết lập mặc định của nhà cung cấp, không phải chi phí chạy cục bộ."
    ),
    table(
        ["Mô hình", "Hạng", "Elo (KTC 95%)", "Mẫu", "Phát hành", "API / 1.000 ảnh"],
        [
            ["HunyuanImage 3.0 Instruct (Fal)<br/>Open Weights", "8", "1.224 (±8)", "8.244", "01/2026", "90 USD"],
            ["FLUX.2 [klein] 9B<br/>Open Weights", "29", "1.163 (±8)", "8.817", "01/2026", "17 USD"],
            ["FLUX.2 [dev]<br/>Open Weights", "39", "1.140 (±8)", "8.794", "11/2025", "24 USD"],
            ["FLUX.2 [klein] 4B<br/>Open Weights", "47", "1.113 (±8)", "8.192", "01/2026", "15 USD"],
        ],
        [5.2 * cm, 1.1 * cm, 2.5 * cm, 1.7 * cm, 2.0 * cm, 3.8 * cm],
    ),
    Spacer(1, 8),
    p(
        "Kết luận từ leaderboard: HunyuanImage 3.0 Instruct là mô hình open weights đứng đầu tại thời điểm "
        "trích xuất, cao hơn FLUX.2 klein 9B 61 Elo và cao hơn FLUX.2 dev 84 Elo. Đây là kết quả đánh giá "
        "chỉnh sửa ảnh trực tuyến, không phải phép đo tốc độ hay chất lượng riêng trên máy GTX 1080 Ti."
    ),
    p("FLUX.2 [klein] và FLUX.2 [dev]", "H2VN"),
    table(
        ["Biến thể", "Quy mô / chức năng", "Yêu cầu và giấy phép", "Khả năng với GTX 1080 Ti"],
        [
            ["klein 4B", "4B; text-to-image, chỉnh sửa một/nhiều ảnh tham chiếu; distilled 4 bước.", "Apache 2.0; BFL công bố chạy từ 13 GB VRAM.", "Gần ngưỡng 11 GiB; không nên kỳ vọng chạy ổn định nếu không tối ưu mạnh."],
            ["klein 9B", "9B + Qwen3 text embedder 8B; distilled 4 bước; có biến thể KV cho multi-reference.", "FLUX Non-Commercial License; thường cần từ 20 GB VRAM.", "Không khả thi với 11 GiB; kết quả thử nạp cục bộ không ổn định."],
            ["dev", "32B flow-matching transformer; sinh ảnh và chỉnh sửa đa tham chiếu.", "FLUX.2-dev Non-Commercial License; BFL yêu cầu cấu hình tương đương H100, bản quantized hướng đến RTX 4090.", "Không phù hợp; báo cáo trước đó ước tính tối thiểu khoảng 18–20 GiB khi lượng tử hóa."],
        ],
        [2.2 * cm, 4.6 * cm, 4.6 * cm, 4.9 * cm],
    ),
    PageBreak(),
    p("4. HunyuanImage-3.0-Instruct", "H1VN"),
    p(
        "Nguồn kỹ thuật: model card chính thức của Tencent trên Hugging Face và kho mã Tencent-Hunyuan. "
        "Đây là mô hình native multimodal cho sinh ảnh, image-to-image, chỉnh sửa theo chỉ dẫn và ghép nhiều ảnh."
    ),
    table(
        ["Thông số", "Giá trị"],
        [
            ["Kiến trúc", "Mixture-of-Experts (MoE), mô hình tự hồi quy đa phương thức."],
            ["Quy mô", "80B tham số tổng; khoảng 13B tham số được kích hoạt cho mỗi token."],
            ["Số chuyên gia", "64 chuyên gia; 8 chuyên gia kích hoạt cho mỗi token (kèm shared MLP)."],
            ["Chức năng Instruct", "Text-to-image; text-image-to-image; tự viết lại prompt; suy luận Chain-of-Thought."],
            ["VRAM khuyến nghị chính thức", "Từ 8 × 80 GB cho HunyuanImage-3.0-Instruct."],
            ["Môi trường được khuyến nghị", "Python 3.12+ và CUDA 12.8; FlashInfer có thể giúp suy luận nhanh hơn tới 3× theo tài liệu."],
            ["Bản Distil", "HunyuanImage-3.0-Instruct-Distil khuyến nghị 8 bước lấy mẫu, nhưng vẫn công bố yêu cầu từ 8 × 80 GB."],
        ],
        [6.2 * cm, 10.1 * cm],
    ),
    p("Đánh giá công bố", "H2VN"),
    p(
        "Trong đánh giá GSB của Tencent cho HunyuanImage 3.0, bộ đánh giá gồm hơn 1.000 ca chỉnh sửa ảnh đơn và "
        "đa ảnh, hơn 100 người đánh giá chuyên nghiệp, và mỗi prompt chỉ chạy một lần để tránh cherry-picking. "
        "Báo cáo kỹ thuật nêu lợi thế tỷ lệ thắng tương đối 14,10% so với HunyuanImage 2.1; các con số này là "
        "đánh giá của nhà phát triển và không thay thế cho Elo độc lập của Artificial Analysis."
    ),
    p("5. Khuyến nghị triển khai", "H1VN"),
    table(
        ["Mục tiêu", "Khuyến nghị"],
        [
            ["Chạy ngay trên máy hiện tại", "Giữ SDXL img2img cho tác vụ tạo/chỉnh sửa và BiRefNet cho tách nền. Thiết lập SDXL nên dùng 20–28 bước, guidance 7, strength 0,50–0,65, cạnh dài tối đa 768–1024."],
            ["Cải thiện RemoveBG", "Bật CUDA với dtype tương thích Pascal hoặc tiếp tục FP32; ghi lại preprocess/inference/postprocess để so sánh CPU–GPU. Theo dõi RAM để tránh lỗi DefaultCPUAllocator."],
            ["Cần chất lượng chỉnh sửa open weights cao", "Ưu tiên HunyuanImage 3.0 Instruct trên hạ tầng nhiều GPU hoặc dịch vụ lưu trữ; không cố nạp cục bộ trên 11 GiB."],
            ["Cần mô hình FLUX cục bộ", "Chỉ cân nhắc FLUX.2 klein 4B sau khi nâng VRAM lên ít nhất 13–16 GiB. Với 9B/dev, dùng GPU 20–24 GiB trở lên hoặc dịch vụ API."],
        ],
        [5.0 * cm, 11.3 * cm],
    ),
    p("Nguồn tham khảo", "H1VN"),
    p(
        "1. Artificial Analysis — Image Editing Leaderboard: https://artificialanalysis.ai/image/leaderboard/editing "
        "(truy cập 17/07/2026).<br/>"
        "2. Black Forest Labs — FLUX.2 [klein]: https://bfl.ai/blog/flux2-klein-towards-interactive-visual-intelligence<br/>"
        "3. Black Forest Labs — flux2 inference repository: https://github.com/black-forest-labs/flux2<br/>"
        "4. Tencent — HunyuanImage-3.0-Instruct model card: https://huggingface.co/tencent/HunyuanImage-3.0-Instruct<br/>"
        "5. Tencent-Hunyuan — HunyuanImage-3.0: https://github.com/Tencent-Hunyuan/HunyuanImage-3.0<br/>"
        "6. BiRefNet model card: https://huggingface.co/ZhengPeng7/BiRefNet"
    ),
]

document = SimpleDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    rightMargin=1.7 * cm,
    leftMargin=1.7 * cm,
    topMargin=1.45 * cm,
    bottomMargin=1.7 * cm,
    title="Milo + BiRefNet — Báo cáo tổng hợp",
    author="Cursor",
)
document.build(story, onFirstPage=page_number, onLaterPages=page_number)
print(OUTPUT)
"""
Legacy report generator retained below for reference only.
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import mean, median

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent
META_DIR = ROOT / "metadata"
OUT_PDF = ROOT / "milo_birefnet_combined_report.pdf"
TZ = timezone(timedelta(hours=7))


def load_jobs() -> list[dict]:
    jobs = []
    for p in sorted(META_DIR.glob("*.json")):
        jobs.append(json.loads(p.read_text(encoding="utf-8")))
    return jobs


def fmt_ms(ms: float | None) -> str:
    if ms is None:
        return "—"
    if ms >= 1000:
        return f"{ms / 1000:.2f} s"
    return f"{ms:.1f} ms"


def fmt_bytes(n: int | None) -> str:
    if n is None:
        return "—"
    if n >= 1024 * 1024:
        return f"{n / (1024 * 1024):.2f} MB"
    if n >= 1024:
        return f"{n / 1024:.1f} KB"
    return f"{n} B"


def short_id(job_id: str) -> str:
    return job_id[:8]


def aggregate(jobs: list[dict]) -> dict:
    done = [j for j in jobs if j.get("status") == "done" and j.get("timing")]
    failed = [j for j in jobs if j.get("status") == "failed"]
    totals = [j["timing"]["total_ms"] for j in done]
    infers = [j["timing"]["inference_ms"] for j in done]
    preps = [j["timing"]["preprocess_ms"] for j in done]
    posts = [j["timing"]["postprocess_ms"] for j in done]
    rams = [j["memory"]["peak_ram_mb"] for j in done if j.get("memory")]
    covs = [j["quality"]["mask_coverage_pct"] for j in done if j.get("quality")]
    softs = [j["quality"]["soft_edge_ratio_pct"] for j in done if j.get("quality")]
    alphas = [j["quality"]["mean_alpha"] for j in done if j.get("quality")]
    throughputs = [j["timing"]["throughput_mpps"] for j in done]

    devices: dict[str, int] = {}
    for j in done:
        m = j.get("model") or {}
        d = m.get("device") or "unknown"
        devices[d] = devices.get(d, 0) + 1

    errors: dict[str, int] = {}
    for j in failed:
        msg = (j.get("error_message") or "unknown")[:80]
        errors[msg] = errors.get(msg, 0) + 1

    return {
        "total": len(jobs),
        "done": len(done),
        "failed": len(failed),
        "success_rate": (len(done) / len(jobs) * 100) if jobs else 0.0,
        "avg_total_ms": mean(totals) if totals else 0.0,
        "med_total_ms": median(totals) if totals else 0.0,
        "min_total_ms": min(totals) if totals else 0.0,
        "max_total_ms": max(totals) if totals else 0.0,
        "avg_infer_ms": mean(infers) if infers else 0.0,
        "avg_prep_ms": mean(preps) if preps else 0.0,
        "avg_post_ms": mean(posts) if posts else 0.0,
        "avg_ram_mb": mean(rams) if rams else 0.0,
        "avg_coverage": mean(covs) if covs else 0.0,
        "avg_soft_edge": mean(softs) if softs else 0.0,
        "avg_alpha": mean(alphas) if alphas else 0.0,
        "avg_mpps": mean(throughputs) if throughputs else 0.0,
        "devices": devices,
        "errors": errors,
        "done_jobs": done,
        "failed_jobs": failed,
        "all_jobs": sorted(jobs, key=lambda j: j.get("created_at") or "", reverse=True),
    }


def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "TitleVN",
            parent=base["Title"],
            fontSize=16,
            leading=20,
            spaceAfter=6,
            textColor=colors.HexColor("#1a1a1a"),
        ),
        "h1": ParagraphStyle(
            "H1",
            parent=base["Heading1"],
            fontSize=12,
            leading=15,
            spaceBefore=12,
            spaceAfter=6,
            textColor=colors.HexColor("#111827"),
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Heading2"],
            fontSize=10.5,
            leading=13,
            spaceBefore=8,
            spaceAfter=4,
            textColor=colors.HexColor("#1f2937"),
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontSize=9,
            leading=12,
            spaceAfter=4,
            textColor=colors.HexColor("#374151"),
        ),
        "meta": ParagraphStyle(
            "Meta",
            parent=base["Normal"],
            fontSize=8,
            leading=10,
            textColor=colors.HexColor("#6b7280"),
            spaceAfter=10,
        ),
        "cell": ParagraphStyle(
            "Cell",
            parent=base["Normal"],
            fontSize=7.5,
            leading=9.5,
            textColor=colors.HexColor("#111827"),
        ),
        "cell_header": ParagraphStyle(
            "CellH",
            parent=base["Normal"],
            fontSize=7.5,
            leading=9.5,
            textColor=colors.white,
            fontName="Helvetica-Bold",
        ),
    }


def kv_table(rows: list[tuple[str, str]], col_widths=None) -> Table:
    s = styles()
    data = [
        [Paragraph("Thong so", s["cell_header"]), Paragraph("Gia tri", s["cell_header"])]
    ]
    for k, v in rows:
        data.append([Paragraph(str(k), s["cell"]), Paragraph(str(v), s["cell"])])
    t = Table(data, colWidths=col_widths or [70 * mm, 110 * mm])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2937")),
                ("BACKGROUND", (0, 1), (0, -1), colors.HexColor("#f3f4f6")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d1d5db")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    return t


def data_table(headers: list[str], rows: list[list[str]], col_widths=None) -> Table:
    s = styles()
    data = [[Paragraph(h, s["cell_header"]) for h in headers]]
    for row in rows:
        data.append([Paragraph(str(c), s["cell"]) for c in row])
    t = Table(data, colWidths=col_widths)
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2937")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d1d5db")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]
    for i in range(1, len(data)):
        bg = colors.HexColor("#f9fafb") if i % 2 else colors.white
        style_cmds.append(("BACKGROUND", (0, i), (-1, i), bg))
    t.setStyle(TableStyle(style_cmds))
    return t


def build() -> Path:
    s = styles()
    jobs = load_jobs()
    agg = aggregate(jobs)
    now = datetime.now(TZ).strftime("%Y-%m-%d %H:%M")

    doc = SimpleDocTemplate(
        str(OUT_PDF),
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
        title="Milo + BiRefNet Combined Report",
    )
    story = []

    story.append(Paragraph("Milo + BiRefNet — Bao cao tong hop", s["title"]))
    story.append(
        Paragraph(
            f"Ket hop milo_run_report.pdf + thong ke RemoveBG (metadata/) · {now}",
            s["meta"],
        )
    )

    # ---- Part A: Milo machine / models ----
    story.append(Paragraph("A. Cau hinh may & log Milo (tu milo_run_report)", s["h1"]))
    story.append(Paragraph("A1. Cau hinh may (tu log chay)", s["h2"]))
    story.append(
        kv_table(
            [
                ("GPU", "NVIDIA GeForce GTX 1080 Ti"),
                ("VRAM", "11.0 GiB"),
                ("CUDA / Torch", "12.4 / 2.6.0+cu124"),
                ("Compute dtype", "float16 (Pascal — bf16 khong native)"),
                ("Quantization", "nf4"),
                ("HF cache", "D:\\hf-cache\\hub"),
                ("Server (Milo)", "127.0.0.1:7862"),
                ("Model on dinh tren may", "SDXL img2img"),
            ]
        )
    )

    story.append(Paragraph("A2. Log generate thanh cong (outputs/)", s["h2"]))
    story.append(
        Paragraph(
            "4 anh da luu. Truoc khi instrument timing, khong co elapsed chinh xac; "
            "khoang cach 10:39 → 10:42 ngay 17/07 goi y ~2 phut/lan khi SDXL da warm.",
            s["body"],
        )
    )
    story.append(
        data_table(
            ["Thoi gian", "Seed", "File", "Size"],
            [
                ["2026-07-16 11:58:07", "1945742998", "20260716_115807_seed1945742998.png", "270 KB"],
                ["2026-07-16 17:11:55", "1702869857", "20260716_171155_seed1702869857.png", "281 KB"],
                ["2026-07-17 10:39:54", "511020542", "20260717_103954_seed511020542.png", "277 KB"],
                ["2026-07-17 10:42:03", "457544272", "20260717_104203_seed457544272.png", "279 KB"],
            ],
            col_widths=[38 * mm, 28 * mm, 85 * mm, 20 * mm],
        )
    )

    story.append(Paragraph("A3. Thoi gian da ton (session / terminal log)", s["h2"]))
    story.append(
        data_table(
            ["Su kien", "Thoi gian", "Ket qua"],
            [
                [
                    "Download FLUX.1-Kontext-dev (~20.6→23.8 GB)",
                    "~27 phut (mang cham ~1–8 kB/s)",
                    "OK — cache 22.17 GB",
                ],
                [
                    "Load FLUX.1-Kontext-dev (NF4)",
                    "Crash ngay shard 0/3",
                    "FAIL exit -1073741819 tren 11 GiB",
                ],
                [
                    "Download/cache Qwen-Image-Edit",
                    "(da cache san)",
                    "OK cache 42.63 GB — load FAIL giong Kontext",
                ],
                [
                    "Load SDXL img2img",
                    "~10–15 s lan dau",
                    "OK — cache 6.62 GB; generate on dinh",
                ],
                [
                    "Thu local FLUX.2 Klein 9B",
                    "load attempt ~45 s",
                    "Khong on dinh tren 11 GiB (OOM/crash)",
                ],
                [
                    "4 lan generate SDXL (outputs)",
                    "elapsed/file: n/a; 2 lan cuoi ~2 phut",
                    "OK — 4 PNG",
                ],
            ],
            col_widths=[60 * mm, 55 * mm, 55 * mm],
        )
    )

    story.append(Paragraph("A4. Trang thai cache weights (local)", s["h2"]))
    story.append(
        data_table(
            ["Model", "Cache", "Ghi chu"],
            [
                ["black-forest-labs/FLUX.1-Kontext-dev", "22.17 GB", "Da tai; load crash tren 1080 Ti"],
                ["Qwen/Qwen-Image-Edit", "42.63 GB", "Da tai; load crash tren 1080 Ti"],
                ["stabilityai/stable-diffusion-xl-base-1.0", "6.62 GB", "Dang dung — OK"],
                ["ZhengPeng7/BiRefNet", "0.41 GB", "Da cache — background removal"],
                ["black-forest-labs/FLUX.2-dev", "NOT CACHED", "Chua download (gated)"],
                ["local flux-2-klein-9b.safetensors", "16.91 GB", "models/"],
                ["local consistency LoRA", "0.31 GB", "models/"],
            ],
            col_widths=[75 * mm, 30 * mm, 65 * mm],
        )
    )

    story.append(Paragraph("A5. Thong so online — ZhengPeng7/BiRefNet", s["h2"]))
    story.append(
        Paragraph(
            "Nguon: huggingface.co/ZhengPeng7/BiRefNet (API Hub + model card)",
            s["meta"],
        )
    )
    story.append(
        kv_table(
            [
                ("Pipeline", "image-segmentation"),
                ("Library", "birefnet / transformers (AutoModelForImageSegmentation)"),
                ("Task chinh", "Background removal / dichotomous segmentation"),
                ("License", "MIT"),
                ("Gated", "No"),
                ("Downloads (Hub)", "703,220"),
                ("Likes", "606"),
                ("Parameters (safetensors)", "~220.7M (chu yeu F16)"),
                ("Input size goi y", "1024 x 1024"),
                ("Paper", "arXiv:2401.03407 — Bilateral Reference for High-Resolution DIS"),
                ("VRAM thuc te", "Nhe (~0.4 GB weights) — phu hop GTX 1080 Ti 11 GiB"),
            ]
        )
    )

    story.append(Paragraph("A6. Thong so online — black-forest-labs/FLUX.2-dev", s["h2"]))
    story.append(
        Paragraph(
            "Nguon: huggingface.co/black-forest-labs/FLUX.2-dev + BFL/NVIDIA docs",
            s["meta"],
        )
    )
    story.append(
        kv_table(
            [
                ("Pipeline", "image-to-image (gen + edit, multi-ref)"),
                ("Library", "diffusers (Flux2Pipeline)"),
                ("Parameters", "32B (rectified / flow-matching transformer)"),
                ("Gated", "Yes (can accept license + HF token)"),
                ("Downloads (Hub)", "840,789"),
                ("Likes", "1,917"),
                ("License", "FLUX.2-dev Non-Commercial"),
                ("Full precision VRAM", "~90–120 GB (H100-class)"),
                ("4-bit + remote TE", "~18 GB (RTX 4090 class)"),
                ("4-bit + CPU offload", "~20 GB"),
                ("8-bit", "~32–40 GB"),
                ("Default guidance / steps", "guidance ~4.0 · steps ~28–50"),
                ("Tren GTX 1080 Ti 11 GiB", "Khong kha thi — can >= ~18–20 GiB (quant)"),
                ("Quant repo goi y", "diffusers/FLUX.2-dev-bnb-4bit"),
            ]
        )
    )

    # ---- Part B: BiRefNet RemoveBG live stats ----
    story.append(Paragraph("B. Thong ke tong hop RemoveBG BiRefNet (project)", s["h1"]))
    story.append(
        Paragraph(
            "Nguon: metadata/*.json tu app FastAPI RemoveBG (ZhengPeng7/BiRefNet). "
            "Chay tren CPU fp32 (GTX 1080 Ti khong dung GPU cho pipeline nay trong cac job ghi nhan).",
            s["body"],
        )
    )

    story.append(Paragraph("B1. Tong quan", s["h2"]))
    device_str = ", ".join(f"{k}: {v}" for k, v in agg["devices"].items()) or "—"
    story.append(
        kv_table(
            [
                ("Tong so job", str(agg["total"])),
                ("Thanh cong", str(agg["done"])),
                ("That bai", str(agg["failed"])),
                ("Success rate", f"{agg['success_rate']:.1f}%"),
                ("Anh xu ly OK", str(agg["done"])),
                ("Device usage", device_str),
                ("Model", "BiRefNet · ZhengPeng7/BiRefNet"),
                ("Precision (job OK)", "fp32"),
                ("Infer size", "1024"),
            ]
        )
    )

    story.append(Paragraph("B2. Timing tong hop (chi job thanh cong)", s["h2"]))
    story.append(
        kv_table(
            [
                ("Avg total latency", fmt_ms(agg["avg_total_ms"])),
                ("Median total", fmt_ms(agg["med_total_ms"])),
                ("Min / Max total", f"{fmt_ms(agg['min_total_ms'])} / {fmt_ms(agg['max_total_ms'])}"),
                ("Avg inference", fmt_ms(agg["avg_infer_ms"])),
                ("Avg preprocess", fmt_ms(agg["avg_prep_ms"])),
                ("Avg postprocess", fmt_ms(agg["avg_post_ms"])),
                ("Avg throughput", f"{agg['avg_mpps']:.3f} MP/s"),
                ("Avg peak RAM", f"{agg['avg_ram_mb']:.1f} MB"),
            ]
        )
    )

    story.append(Paragraph("B3. Chat luong mask (trung binh)", s["h2"]))
    story.append(
        kv_table(
            [
                ("Mask coverage", f"{agg['avg_coverage']:.2f}%"),
                ("Mean alpha", f"{agg['avg_alpha']:.4f}"),
                ("Soft edge ratio", f"{agg['avg_soft_edge']:.2f}%"),
            ]
        )
    )

    story.append(Paragraph("B4. Chi tiet tung job thanh cong", s["h2"]))
    ok_rows = []
    for j in agg["done_jobs"]:
        img = j.get("image") or {}
        t = j.get("timing") or {}
        q = j.get("quality") or {}
        m = j.get("memory") or {}
        ok_rows.append(
            [
                short_id(j["job_id"]),
                (img.get("filename") or "—")[:28],
                f"{img.get('width')}x{img.get('height')}",
                fmt_ms(t.get("total_ms")),
                fmt_ms(t.get("inference_ms")),
                f"{q.get('mask_coverage_pct', '—')}%",
                f"{m.get('peak_ram_mb', '—')} MB",
            ]
        )
    story.append(
        data_table(
            ["Job", "File", "Size", "Total", "Infer", "Cover", "RAM"],
            ok_rows,
            col_widths=[18 * mm, 48 * mm, 22 * mm, 22 * mm, 22 * mm, 20 * mm, 22 * mm],
        )
    )

    story.append(Paragraph("B5. Job that bai & loi", s["h2"]))
    if agg["errors"]:
        err_rows = [[msg, str(cnt)] for msg, cnt in agg["errors"].items()]
        story.append(
            data_table(
                ["Error message", "Count"],
                err_rows,
                col_widths=[150 * mm, 20 * mm],
            )
        )
    fail_rows = []
    for j in agg["failed_jobs"]:
        img = j.get("image") or {}
        fail_rows.append(
            [
                short_id(j["job_id"]),
                (img.get("filename") or "—")[:32],
                (j.get("error_message") or "—")[:55],
            ]
        )
    if fail_rows:
        story.append(Spacer(1, 4 * mm))
        story.append(
            data_table(
                ["Job", "File", "Error"],
                fail_rows,
                col_widths=[18 * mm, 55 * mm, 97 * mm],
            )
        )

    story.append(Paragraph("B6. Timeline tat ca job (moi → cu)", s["h2"]))
    tl_rows = []
    for j in agg["all_jobs"]:
        created = (j.get("created_at") or "")[:19].replace("T", " ")
        img = j.get("image") or {}
        t = j.get("timing") or {}
        tl_rows.append(
            [
                created + "Z",
                short_id(j["job_id"]),
                j.get("status", "—"),
                (img.get("filename") or "—")[:30],
                fmt_ms(t.get("total_ms")) if t else "—",
            ]
        )
    story.append(
        data_table(
            ["Created (UTC)", "Job", "Status", "File", "Total"],
            tl_rows,
            col_widths=[38 * mm, 18 * mm, 18 * mm, 70 * mm, 26 * mm],
        )
    )

    # ---- Part C: Combined conclusion ----
    story.append(Paragraph("C. Ket luan tong hop", s["h1"]))
    story.append(
        Paragraph(
            "<b>Milo / gen:</b> Da chay OK SDXL — 4 outputs. Chua chay duoc FLUX.1 Kontext / "
            "Qwen (crash load), FLUX.2-dev (chua tai + VRAM thieu). Ton thoi gian lon nhat: "
            "download Kontext ~27 phut. Config khuyen dung: SDXL steps 20–28; guidance 7; "
            "strength 0.5–0.65; max side 768–1024.",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            f"<b>RemoveBG BiRefNet:</b> {agg['done']}/{agg['total']} job OK "
            f"({agg['success_rate']:.0f}%). Avg latency ~{fmt_ms(agg['avg_total_ms'])} tren CPU fp32; "
            f"avg mask coverage {agg['avg_coverage']:.1f}%; peak RAM ~{agg['avg_ram_mb']:.0f} MB. "
            "Model cache 0.41 GB — phu hop GTX 1080 Ti. Loi pho bien luc dau: dtype float vs Half "
            "(fp16 mismatch) — da fix bang chay fp32. De nhanh hon: can GPU CUDA + dtype phu hop Pascal.",
            s["body"],
        )
    )
    story.append(
        Paragraph(
            "<b>Goi y tiep:</b> Giữ SDXL cho img2img; dung BiRefNet cho remove-bg. "
            "Khong nen load FLUX.2-dev tren 11 GiB. Theo doi timing preprocess/inference/postprocess "
            "trong dashboard app de so sanh CPU vs GPU sau khi bat CUDA.",
            s["body"],
        )
    )

    doc.build(story)
    return OUT_PDF


if __name__ == "__main__":
    path = build()
    print(f"Wrote: {path}")
"""
