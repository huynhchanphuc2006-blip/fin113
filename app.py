import random
import time
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Tài Xỉu Simulator - Mở Bát & Thống Kê Xác Suất",
    page_icon="🎲",
    layout="wide",
)

MIN_BET = 1_000
MAX_BET = 1_000_000_000
INITIAL_BALANCE = 50_000_000

# Khởi tạo trạng thái phiên
if "balance" not in st.session_state:
    st.session_state.balance = INITIAL_BALANCE
if "bet_amount" not in st.session_state:
    st.session_state.bet_amount = 100_000
if "choice" not in st.session_state:
    st.session_state.choice = "TÀI"
if "dice" not in st.session_state:
    st.session_state.dice = [4, 5, 6]
if "round_id" not in st.session_state:
    st.session_state.round_id = 934042
if "is_open_bowl" not in st.session_state:
    st.session_state.is_open_bowl = True
if "last_message" not in st.session_state:
    st.session_state.last_message = "Chọn mức điểm (1.000 - 1.000.000.000), chọn TÀI hoặc XỈU và bấm MỞ BÁT."
if "history" not in st.session_state:
    st.session_state.history = []

# ==========================================
# CSS GIAO DIỆN
# ==========================================
st.markdown(
    """
<style>
    .stApp {
        background: radial-gradient(circle at top, #2b170b 0%, #120904 75%);
        color: #f8e7c2;
    }
    .legal-warning-box {
        background: rgba(127, 29, 29, 0.35);
        border: 1.5px solid #f87171;
        border-left: 6px solid #ef4444;
        border-radius: 10px;
        padding: 12px 16px;
        margin-bottom: 14px;
        color: #fee2e2;
        font-size: 14px;
        font-weight: 600;
        line-height: 1.5;
    }
    .board-frame {
        background: linear-gradient(180deg, #4b2a11 0%, #241206 55%, #190c04 100%);
        border: 3px solid #d4a349;
        border-radius: 22px;
        padding: 18px 22px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.75), inset 0 0 14px rgba(255, 210, 115, 0.25);
        margin-bottom: 14px;
    }
    .board-header {
        text-align: center;
        color: #ffd875;
        font-weight: 800;
        letter-spacing: 1px;
        margin-bottom: 12px;
    }
    .side-box {
        background: rgba(16, 8, 3, 0.72);
        border: 2px solid #b5832c;
        border-radius: 14px;
        padding: 14px;
        text-align: center;
        min-height: 155px;
    }
    .side-active {
        border: 2.5px solid #ffdf6b;
        box-shadow: 0 0 16px rgba(255, 215, 90, 0.45);
    }
    .side-title-tai {
        font-size: 32px;
        font-weight: 900;
        color: #ff595e;
        text-shadow: 0 2px 6px rgba(0,0,0,0.8);
    }
    .side-title-xiu {
        font-size: 32px;
        font-weight: 900;
        color: #5bc0eb;
        text-shadow: 0 2px 6px rgba(0,0,0,0.8);
    }
    .status-banner {
        background: rgba(36, 18, 6, 0.9);
        border: 1.5px solid #c9973b;
        border-radius: 10px;
        padding: 10px 14px;
        text-align: center;
        color: #ffe599;
        font-weight: 600;
        margin-bottom: 12px;
    }
</style>
""",
    unsafe_allow_html=True,
)

# ==========================================
# CẢNH BÁO ĐẦU TRANG
# ==========================================
st.markdown(
    """
<div class="legal-warning-box">
    ⚠️ CẢNH BÁO: Đây là tài liệu học tập được dùng là sản phẩm thử nghiệm, không sử dụng mục đích thương mại và cờ bạc mạng là vi phạm pháp luật.
</div>
""",
    unsafe_allow_html=True,
)


def get_result_label(total: int) -> str:
    return "XỈU" if 3 <= total <= 10 else "TÀI"


def render_animated_bowl(dice_vals: list[int], total: int, opened: bool, rolling: bool):
    """Hiển thị hiệu ứng lắc / mở bát với 3 viên xúc sắc đỏ và các chấm nút rõ ràng."""
    pip_positions = {
        1: [(50, 50)],
        2: [(28, 28), (72, 72)],
        3: [(26, 26), (50, 50), (74, 74)],
        4: [(28, 28), (72, 28), (28, 72), (72, 72)],
        5: [(28, 28), (72, 28), (50, 50), (28, 72), (72, 72)],
        6: [(28, 24), (72, 24), (28, 50), (72, 50), (28, 76), (72, 76)],
    }

    def die_svg(val: int, idx: int) -> str:
        dots = "".join(
            f'<circle cx="{cx}" cy="{cy}" r="9.5" fill="#fff8eb" stroke="#5c0a0a" stroke-width="1.5"/>'
            for cx, cy in pip_positions.get(val, pip_positions[1])
        )
        anim_cls = "shaking" if rolling else ("pop-in" if opened else "covered")
        return f"""
        <div class="die-wrap {anim_cls}" style="animation-delay:{idx * 0.07}s;">
            <svg viewBox="0 0 100 100" class="die-svg">
                <defs>
                    <linearGradient id="redDie{idx}" x1="0%" y1="0%" x2="100%" y2="100%">
                        <stop offset="0%" stop-color="#ff4d4d"/>
                        <stop offset="60%" stop-color="#c91818"/>
                        <stop offset="100%" stop-color="#7a0909"/>
                    </linearGradient>
                </defs>
                <rect x="6" y="6" width="88" height="88" rx="18" ry="18"
                      fill="url(#redDie{idx})" stroke="#ffd27d" stroke-width="3"/>
                {dots}
            </svg>
            <div class="die-num">{val} nút</div>
        </div>
        """

    res_name = get_result_label(total)
    badge_color = "#ff595e" if res_name == "TÀI" else "#5bc0eb"

    if rolling:
        center_content = f"""
        <div class="bowl-title">ĐANG LẮC BÁT...</div>
        <div class="dice-row">
            {die_svg(dice_vals[0], 0)}
            {die_svg(dice_vals[1], 1)}
            {die_svg(dice_vals[2], 2)}
        </div>
        """
    elif not opened:
        center_content = """
        <div class="bowl-title">BÁT ĐANG ĐẬY</div>
        <div class="bowl-lid">🍲</div>
        <div class="bowl-sub">Bấm <b>MỞ BÁT</b> để lật kết quả xúc sắc</div>
        """
    else:
        center_content = f"""
        <div class="bowl-title">TỔNG: <span style="color:{badge_color};">{total} ĐIỂM ({res_name})</span></div>
        <div class="dice-row">
            {die_svg(dice_vals[0], 0)}
            {die_svg(dice_vals[1], 1)}
            {die_svg(dice_vals[2], 2)}
        </div>
        """

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        body {{
            margin: 0;
            background: transparent;
            font-family: 'Segoe UI', Tahoma, sans-serif;
            display: flex;
            justify-content: center;
            align-items: center;
        }}
        .bowl-circle {{
            width: 340px;
            height: 225px;
            border-radius: 26px;
            background: radial-gradient(circle at center, #3a1b09 0%, #190b04 85%);
            border: 2.5px solid #e0ad4c;
            box-shadow: inset 0 0 22px rgba(0,0,0,0.85), 0 0 18px rgba(224,173,76,0.25);
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            padding: 10px;
        }}
        .bowl-title {{
            color: #ffe394;
            font-size: 16px;
            font-weight: 800;
            margin-bottom: 10px;
            letter-spacing: 0.5px;
        }}
        .dice-row {{
            display: flex;
            gap: 14px;
            align-items: center;
            justify-content: center;
        }}
        .die-wrap {{
            display: flex;
            flex-direction: column;
            align-items: center;
        }}
        .die-svg {{
            width: 72px;
            height: 72px;
            filter: drop-shadow(0 5px 8px rgba(0,0,0,0.65));
        }}
        .die-num {{
            margin-top: 4px;
            font-size: 12px;
            font-weight: 700;
            color: #f6d58e;
        }}
        .bowl-lid {{
            font-size: 56px;
            line-height: 1.1;
            animation: pulseLid 1.4s ease-in-out infinite;
        }}
        .bowl-sub {{
            margin-top: 6px;
            font-size: 12px;
            color: #d9be82;
        }}
        @keyframes shaking {{
            0%   {{ transform: translate(0, 0) rotate(0deg); }}
            25%  {{ transform: translate(-5px, -4px) rotate(-10deg); }}
            50%  {{ transform: translate(5px, 3px) rotate(10deg); }}
            75%  {{ transform: translate(-4px, 4px) rotate(-7deg); }}
            100% {{ transform: translate(0, 0) rotate(0deg); }}
        }}
        @keyframes popIn {{
            0%   {{ transform: scale(0.75); opacity: 0.3; }}
            70%  {{ transform: scale(1.08); opacity: 1; }}
            100% {{ transform: scale(1); opacity: 1; }}
        }}
        @keyframes pulseLid {{
            0%, 100% {{ transform: scale(1); }}
            50% {{ transform: scale(1.07); }}
        }}
        .shaking {{
            animation: shaking 0.22s infinite;
        }}
        .pop-in {{
            animation: popIn 0.38s ease-out forwards;
        }}
    </style>
    </head>
    <body>
        <div class="bowl-circle">
            {center_content}
        </div>
    </body>
    </html>
    """
    components.html(html, height=245)


def execute_round(open_immediately: bool = True):
    """Chạy thuật toán ngẫu nhiên 3 viên xúc sắc và cập nhật điểm mô phỏng."""
    stake = int(st.session_state.bet_amount)
    if stake < MIN_BET or stake > MAX_BET:
        st.session_state.last_message = f"Mức tiền phải nằm trong khoảng {MIN_BET:,} đến {MAX_BET:,}."
        return
    if stake > st.session_state.balance:
        st.session_state.last_message = "Số dư hiện tại không đủ cho mức tiền đã chọn."
        return

    st.session_state.round_id += 1
    d1 = random.randint(1, 6)
    d2 = random.randint(1, 6)
    d3 = random.randint(1, 6)
    st.session_state.dice = [d1, d2, d3]
    total = d1 + d2 + d3
    outcome = get_result_label(total)

    if outcome == st.session_state.choice:
        st.session_state.balance += stake
        pnl = f"+{stake:,}"
        st.session_state.last_message = (
            f"Phiên #{st.session_state.round_id}: Tổng {total} ({outcome}) — "
            f"Trúng cửa {st.session_state.choice} ({pnl})."
        )
    else:
        st.session_state.balance -= stake
        pnl = f"-{stake:,}"
        st.session_state.last_message = (
            f"Phiên #{st.session_state.round_id}: Tổng {total} ({outcome}) — "
            f"Chưa trúng cửa {st.session_state.choice} ({pnl})."
        )

    st.session_state.is_open_bowl = open_immediately
    st.session_state.history.insert(
        0,
        {
            "Phiên": f"#{st.session_state.round_id}",
            "Xúc sắc": f"{d1} - {d2} - {d3}",
            "Tổng": total,
            "Kết quả": outcome,
            "Cửa chọn": st.session_state.choice,
            "Mức tiền": f"{stake:,}",
            "Biến động": pnl,
        },
    )
    st.session_state.history = st.session_state.history[:50]


# ==========================================
# THANH TRÊN CÙNG (SỐ DƯ & CÀI ĐẶT)
# ==========================================
top_l, top_m, top_r = st.columns([2, 2, 1.5])
with top_l:
    st.markdown("### 🎲 BÀN MÔ PHỎNG TÀI XỈU")
with top_m:
    st.metric("Số dư mô phỏng", f"{st.session_state.balance:,}")
with top_r:
    if st.button("♻️ Nạp lại 50,000,000", use_container_width=True):
        st.session_state.balance = INITIAL_BALANCE
        st.session_state.last_message = "Đã đặt lại số dư về 50,000,000."
        st.rerun()

st.markdown(f'<div class="status-banner">{st.session_state.last_message}</div>', unsafe_allow_html=True)

# ==========================================
# KHUNG BÀN TÀI - BÁT XÚC XẮC - XỈU
# ==========================================
st.markdown('<div class="board-frame">', unsafe_allow_html=True)
st.markdown(
    f'<div class="board-header">PHIÊN #{st.session_state.round_id} &nbsp;|&nbsp; '
    f'XỈU: 3 – 10 (50%) &nbsp;|&nbsp; TÀI: 11 – 18 (50%)</div>',
    unsafe_allow_html=True,
)

col_tai, col_bowl, col_xiu = st.columns([1.2, 1.6, 1.2])

tai_active = "side-active" if st.session_state.choice == "TÀI" else ""
xiu_active = "side-active" if st.session_state.choice == "XỈU" else ""

with col_tai:
    st.markdown(
        f"""
        <div class="side-box {tai_active}">
            <div class="side-title-tai">TÀI</div>
            <div style="color:#f5deb3; font-weight:700;">Tổng 11 – 18</div>
            <div style="color:#ffd27d; font-size:13px; margin-top:6px;">Xác suất lý thuyết: 50.0%</div>
            <div style="color:#90ee90; font-size:15px; font-weight:700; margin-top:8px;">
                Đang chọn: {f"{st.session_state.bet_amount:,}" if st.session_state.choice == "TÀI" else "0"}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Chọn cửa TÀI (11–18)", use_container_width=True, key="btn_choose_tai"):
        st.session_state.choice = "TÀI"
        st.rerun()

bowl_placeholder = col_bowl.empty()
current_total = sum(st.session_state.dice)
with bowl_placeholder:
    render_animated_bowl(
        st.session_state.dice,
        current_total,
        opened=st.session_state.is_open_bowl,
        rolling=False,
    )

with col_xiu:
    st.markdown(
        f"""
        <div class="side-box {xiu_active}">
            <div class="side-title-xiu">XỈU</div>
            <div style="color:#f5deb3; font-weight:700;">Tổng 3 – 10</div>
            <div style="color:#ffd27d; font-size:13px; margin-top:6px;">Xác suất lý thuyết: 50.0%</div>
            <div style="color:#90ee90; font-size:15px; font-weight:700; margin-top:8px;">
                Đang chọn: {f"{st.session_state.bet_amount:,}" if st.session_state.choice == "XỈU" else "0"}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Chọn cửa XỈU (3–10)", use_container_width=True, key="btn_choose_xiu"):
        st.session_state.choice = "XỈU"
        st.rerun()

st.markdown("</div>", unsafe_allow_html=True)

# ==========================================
# CHỌN TIỀN (1.000 - 1.000.000.000) & CÁC NÚT MỆNH GIÁ
# ==========================================
st.markdown("#### 💰 Chọn mức tiền (Tối thiểu 1.000 — Tối đa 1.000.000.000)")

chips = [
    ("1K", 1_000),
    ("10K", 10_000),
    ("50K", 50_000),
    ("100K", 100_000),
    ("500K", 500_000),
    ("5M", 5_000_000),
    ("10M", 10_000_000),
    ("50M", 50_000_000),
]

chip_cols = st.columns(len(chips) + 2)
for i, (label, val) in enumerate(chips):
    if chip_cols[i].button(label, use_container_width=True, key=f"chip_{label}"):
        st.session_state.bet_amount = min(MAX_BET, max(MIN_BET, val))
        st.rerun()

if chip_cols[len(chips)].button("MIN (1K)", use_container_width=True):
    st.session_state.bet_amount = MIN_BET
    st.rerun()

if chip_cols[len(chips) + 1].button("MAX (1B)", use_container_width=True):
    st.session_state.bet_amount = min(MAX_BET, max(MIN_BET, st.session_state.balance))
    st.rerun()

custom_amount = st.number_input(
    "Nhập số tiền tùy chỉnh (1.000 – 1.000.000.000):",
    min_value=MIN_BET,
    max_value=MAX_BET,
    value=int(min(MAX_BET, max(MIN_BET, st.session_state.bet_amount))),
    step=1_000,
)
st.session_state.bet_amount = int(custom_amount)

# ==========================================
# NÚT MỞ BÁT / LẮC & MỞ BÁT
# ==========================================
act1, act2, act3 = st.columns([1.4, 1.4, 1.2])

with act1:
    if st.button("🍲 MỞ BÁT NGAY", type="primary", use_container_width=True):
        with bowl_placeholder:
            for _ in range(5):
                fake_dice = [random.randint(1, 6), random.randint(1, 6), random.randint(1, 6)]
                render_animated_bowl(fake_dice, sum(fake_dice), opened=True, rolling=True)
                time.sleep(0.12)
        execute_round(open_immediately=True)
        st.rerun()

with act2:
    if st.button("🔒 LẮC & ĐẬY BÁT", use_container_width=True):
        execute_round(open_immediately=False)
        st.rerun()

with act3:
    if st.button("🔓 LẬT BÁT ĐANG ĐẬY", use_container_width=True):
        st.session_state.is_open_bowl = True
        st.rerun()

# ==========================================
# THỐNG KÊ XÁC SUẤT 50% - 50% & LỊCH SỬ PHIÊN
# ==========================================
st.markdown("---")
st.subheader("📊 Thống Kê Xác Suất Tài (11–18) & Xỉu (3–10)")

hist_df = pd.DataFrame(st.session_state.history)
total_rounds = len(hist_df)

if total_rounds > 0:
    tai_cnt = int((hist_df["Kết quả"] == "TÀI").sum())
    xiu_cnt = int((hist_df["Kết quả"] == "XỈU").sum())
    tai_rate = (tai_cnt / total_rounds) * 100
    xiu_rate = (xiu_cnt / total_rounds) * 100
else:
    tai_cnt = 0
    xiu_cnt = 0
    tai_rate = 50.0
    xiu_rate = 50.0

s1, s2, s3, s4 = st.columns(4)
s1.metric("Số phiên đã mở", total_rounds)
s2.metric("Tài (11–18) thực tế", f"{tai_cnt} ({tai_rate:.1f}%)", delta="Lý thuyết: 50.0%")
s3.metric("Xỉu (3–10) thực tế", f"{xiu_cnt} ({xiu_rate:.1f}%)", delta="Lý thuyết: 50.0%")
s4.metric("Cửa đang chọn", f"{st.session_state.choice} ({st.session_state.bet_amount:,})")

st.progress(min(1.0, max(0.0, tai_rate / 100.0)), text=f"Tỷ trọng thực tế: TÀI {tai_rate:.1f}% — XỈU {xiu_rate:.1f}%")

if total_rounds > 0:
    st.markdown("#### 📜 Lịch sử các phiên gần nhất")
    st.dataframe(hist_df, use_container_width=True, hide_index=True)
