import streamlit as st
import pandas as pd
from datetime import datetime

# ====== Khởi tạo session state ======
if "leave_requests" not in st.session_state:
    st.session_state["leave_requests"] = []  # lưu đơn nghỉ phép

# ====== Hàm kiểm tra trùng lịch ======
def check_conflict(position, start_date, end_date):
    for req in st.session_state["leave_requests"]:
        if req["position"] == position:
            if not (end_date < req["start_date"] or start_date > req["end_date"]):
                return True
    return False

# ====== Giao diện chính ======
st.set_page_config(page_title="Ứng dụng Xin nghỉ phép", layout="centered")

st.title("📌 Ứng dụng xin nghỉ phép")
menu = st.sidebar.radio("Chọn chức năng", ["Gửi đơn nghỉ phép", "Quản lý phê duyệt", "Xem danh sách", "Xem lịch sử"])

# ====== Gửi đơn nghỉ phép ======
if menu == "Gửi đơn nghỉ phép":
    with st.form("leave_form"):
        name = st.text_input("Họ và tên")
        position = st.text_input("Vị trí công việc")
        start_date = st.date_input("Ngày bắt đầu nghỉ")
        end_date = st.date_input("Ngày kết thúc nghỉ")
        backup_person = st.text_input("Người hỗ trợ công việc")
        submit = st.form_submit_button("Gửi đơn")
    
    if submit:
        if check_conflict(position, start_date, end_date):
            st.error("❌ Đã có người cùng vị trí nghỉ trong khoảng thời gian này. Vui lòng chọn ngày khác.")
        else:
            st.session_state["leave_requests"].append({
                "name": name,
                "position": position,
                "start_date": start_date,
                "end_date": end_date,
                "backup": backup_person,
                "status": "Chờ duyệt",
                "approved_by": None,
                "submitted_at": datetime.now()
            })
            st.success("✅ Đơn nghỉ phép đã được gửi!")

# ====== Quản lý phê duyệt ======
elif menu == "Quản lý phê duyệt":
    st.subheader("Danh sách đơn xin nghỉ chờ duyệt")

    # Lấy mật khẩu từ secrets (hoặc mặc định admin123 để test)
    admin_password = st.secrets["ADMIN_PASSWORD"] if "ADMIN_PASSWORD" in st.secrets else "admin123"
    password = st.text_input("Nhập mật khẩu quản lý", type="password")
    
    if password == admin_password:
        for i, req in enumerate(st.session_state["leave_requests"]):
            if req["status"] == "Chờ duyệt":
                st.write(f"👤 {req['name']} | {req['position']} | {req['start_date']} → {req['end_date']} | Hỗ trợ: {req['backup']}")
                col1, col2 = st.columns(2)
                if col1.button("✔ Duyệt", key=f"approve_{i}"):
                    req["status"] = "Đã duyệt"
                    req["approved_by"] = "Quản lý"
                    st.success(f"Đã duyệt đơn của {req['name']}")
                if col2.button("✖ Từ chối", key=f"reject_{i}"):
                    req["status"] = "Không duyệt"
                    req["approved_by"] = "Quản lý"
                    st.error(f"Từ chối đơn của {req['name']}")
    else:
        if password:
            st.error("Sai mật khẩu quản lý!")

# ====== Xem danh sách tổng hợp ======
elif menu == "Xem danh sách":
    st.subheader("Danh sách tổng hợp các đơn nghỉ phép")
    if st.session_state["leave_requests"]:
        df = pd.DataFrame(st.session_state["leave_requests"])
        st.dataframe(df)
        st.download_button(
            "📥 Tải xuống danh sách (Excel)",
            df.to_csv(index=False).encode("utf-8"),
            "danh_sach_nghi_phep.csv",
            "text/csv"
        )
    else:
        st.info("Chưa có dữ liệu.")

# ====== Xem lịch sử ======
elif menu == "Xem lịch sử":
    st.subheader("Tra cứu lịch sử nghỉ phép")
    start = st.date_input("Từ ngày", datetime(2025,1,1))
    end = st.date_input("Đến ngày", datetime.now().date())
    if st.button("Xem lịch sử"):
        history = [
            req for req in st.session_state["leave_requests"]
            if start <= req["start_date"] <= end
        ]
        if history:
            df = pd.DataFrame(history)
            st.dataframe(df)
        else:
            st.info("Không có đơn nghỉ phép trong khoảng thời gian này.")
