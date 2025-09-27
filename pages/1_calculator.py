# civil_retirement_planner.py
import streamlit as st
import numpy as np
import plotly.graph_objects as go

st.set_page_config(page_title="วางแผนเงินเกษียณ ข้าราชการพลเรือน", layout="wide")
st.title("📈 ตัววางแผนบำเหน็จ-บำนาญ สำหรับข้าราชการพลเรือน")

# -----------------------
# ฟังก์ชันพื้นฐาน (ข้าราชการ)
# -----------------------
def calc_civil_pension(avg_salary: float, years_service: int):
    """
    บำนาญ = เงินเดือนเฉลี่ย 60 เดือนสุดท้าย * (years_service / 50)
    เพดาน = 70% ของเงินเดือนเฉลี่ย
    คืนค่า (monthly_pension, capped_flag)
    """
    if years_service <= 0:
        return 0.0, False
    raw = avg_salary * (years_service / 50.0)
    cap = avg_salary * 0.70
    capped = False
    if raw > cap:
        raw = cap
        capped = True
    return raw, capped

def future_value_series(annual_contrib, r, n):
    if r == 0:
        return annual_contrib * n
    return annual_contrib * (((1 + r) ** n - 1) / r)

def required_annual_contrib_for_fv(target_fv, r, n):
    if n <= 0:
        return float('inf')
    if r == 0:
        return target_fv / n
    factor = ((1 + r) ** n - 1) / r
    return target_fv / factor

# -----------------------
# Sidebar: Inputs
# -----------------------
st.sidebar.header("ข้อมูลพื้นฐาน")
age_now = st.sidebar.number_input("อายุปัจจุบัน (ปี)", min_value=20, max_value=70, value=30)
start_age = st.sidebar.number_input("อายุเริ่มรับราชการ (ปี)", min_value=18, max_value=70, value=25)
desired_retire_age = st.sidebar.number_input("อายุที่ต้องการเกษียณ (ปี)", min_value=50, max_value=75, value=60)
life_expectancy = st.sidebar.number_input("คาดว่าจะมีอายุถึง (ปี)", min_value=65, max_value=100, value=85)

st.sidebar.markdown("---")
st.sidebar.header("ข้อมูลเงินได้และการออม (สมมติ)")
current_salary = st.sidebar.number_input("เงินเดือนปัจจุบัน (บาท/เดือน)", min_value=0, value=30000, step=1000)
annual_salary_increase = st.sidebar.slider("อัตราขึ้นเงินเดือนต่อปี (%)", 0.0, 10.0, 3.0) / 100.0
current_savings = st.sidebar.number_input("เงินออมปัจจุบัน (บาท)", min_value=0, value=100000, step=10000)
expected_return = st.sidebar.slider("ผลตอบแทนการลงทุนต่อปี (%)", 0.0, 12.0, 4.0) / 100.0

st.sidebar.markdown("---")
st.sidebar.header("เป้าหมายการเกษียณ")
desired_monthly_pension = st.sidebar.number_input("ต้องการบำนาญเท่าไหร่ (บาท/เดือน)", min_value=0, value=30000, step=1000)

# -----------------------
# Main compute
# -----------------------
st.header("ผลคำนวณเบื้องต้น")

years_to_retire = max(0, desired_retire_age - age_now)
years_service_at_retire = max(0, desired_retire_age - start_age)
years_after_retire = max(0, life_expectancy - desired_retire_age)

# เงินเดือนคาดปลายทาง
projected_final_salary = current_salary * ((1 + annual_salary_increase) ** years_to_retire)
projected_avg_salary = projected_final_salary

# บำนาญคาดจากระบบ
expected_pension, capped = calc_civil_pension(projected_avg_salary, years_service_at_retire)

# เงินเดือนที่ต้องมีเพื่อบำนาญตามเป้า
required_avg_salary = 0.0
feasible_by_salary = False
if years_service_at_retire > 0:
    required_avg_salary = desired_monthly_pension * (50.0 / years_service_at_retire)
    if required_avg_salary * 0.70 >= desired_monthly_pension:
        feasible_by_salary = projected_avg_salary >= required_avg_salary

# แสดงผล Metric
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("อายุปัจจุบัน", f"{age_now} ปี")
    st.metric("อายุที่ต้องการเกษียณ", f"{desired_retire_age} ปี")
with col2:
    st.metric("ปีที่ทำงาน (เมื่อเกษียณ)", f"{years_service_at_retire} ปี")
    st.metric("ปีที่เหลือจนเกษียณ", f"{years_to_retire} ปี")
with col3:
    st.metric("เงินเดือนคาดที่เกษียณ (โดยประมาณ)", f"{projected_final_salary:,.0f} บาท/เดือน")
    st.metric("บำนาญที่ระบบคาดให้ (โดยประมาณ)", f"{expected_pension:,.0f} บาท/เดือน")

st.markdown("---")

# -----------------------
# Detailed analysis
# -----------------------
st.subheader("การวิเคราะห์เป้าหมายเทียบกับผลคาดการณ์")

st.markdown(f"- เป้าหมายบำนาญ: **{desired_monthly_pension:,.0f} บาท/เดือน**")
st.markdown(f"- บำนาญที่ระบบคาดว่าจะให้: **{expected_pension:,.0f} บาท/เดือน** {'(จำกัดเพดาน 70%)' if capped else ''}")

if expected_pension >= desired_monthly_pension:
    st.success("✅ เป้าหมายเป็นไปได้ด้วยสมมติฐานปัจจุบัน (ไม่ต้องออมเสริม)")
else:
    st.warning("⚠️ เป้าหมายยังไม่เพียงพอ")
    monthly_gap = desired_monthly_pension - expected_pension
    st.write(f"- ช่องว่างบำนาญ/เดือนที่ต้องเติม = **{monthly_gap:,.0f} บาท/เดือน**")

    # เงินก้อนที่ต้องมี
    r = expected_return
    n = years_after_retire
    if r == 0:
        lump_needed_annuity = monthly_gap * 12 * n
    else:
        annual_payment = monthly_gap * 12
        lump_needed_annuity = annual_payment * (1 - (1 + r) ** (-n)) / r

    st.write(f"- เงินก้อนที่ต้องมี ณ วันเกษียณ: **{lump_needed_annuity:,.0f} บาท**")

    # การออมที่ต้องทำ
    required_ann_contrib = required_annual_contrib_for_fv(lump_needed_annuity, r, years_to_retire)
    required_monthly_contrib = required_ann_contrib / 12.0
    st.write(f"- ต้องออมเพิ่ม **{required_monthly_contrib:,.0f} บาท/เดือน**")

st.markdown("---")

# -----------------------
# Plots with Plotly
# -----------------------
st.subheader("กราฟช่วยตัดสินใจ")

# 1) บำนาญตามอายุเกษียณ
ages = np.arange(age_now + 1, age_now + 31)
pensions_by_retire_age = []
for a in ages:
    yrs_service = max(0, a - start_age)
    yrs_to_ret = max(0, a - age_now)
    proj_salary = current_salary * ((1 + annual_salary_increase) ** yrs_to_ret)
    p, _ = calc_civil_pension(proj_salary, yrs_service)
    pensions_by_retire_age.append(p)

fig1 = go.Figure()
fig1.add_trace(go.Scatter(x=ages, y=pensions_by_retire_age, mode="lines+markers", name="บำนาญที่คาดได้"))
fig1.add_hline(y=desired_monthly_pension, line=dict(color="red", dash="dash"),
               annotation_text="เป้าบำนาญที่ต้องการ", annotation_position="top left")
fig1.update_layout(title="บำนาญตามอายุเกษียณ",
                   xaxis_title="อายุที่เกษียณ (ปี)",
                   yaxis_title="บำนาญที่คาดได้ (บาท/เดือน)",
                   template="plotly_white")
st.plotly_chart(fig1, use_container_width=True)

# 2) บำนาญตามเงินเดือนปลายทาง
salaries = np.linspace(current_salary * 0.8, current_salary * 2.0, 20)
pensions_by_salary = [calc_civil_pension(s, years_service_at_retire)[0] for s in salaries]

fig2 = go.Figure()
fig2.add_trace(go.Scatter(x=salaries, y=pensions_by_salary, mode="lines+markers", name="บำนาญที่คาดได้"))
fig2.add_hline(y=desired_monthly_pension, line=dict(color="red", dash="dash"),
               annotation_text="เป้าบำนาญที่ต้องการ", annotation_position="top left")
fig2.update_layout(title="บำนาญตามเงินเดือนปลายทาง",
                   xaxis_title="เงินเดือนปลายทาง (บาท/เดือน)",
                   yaxis_title="บำนาญที่คาดได้ (บาท/เดือน)",
                   template="plotly_white")
st.plotly_chart(fig2, use_container_width=True)

# 3) การสะสมเงินออม
st.subheader("การจำลองการออมเพื่อชดเชยช่องว่าง")
if expected_pension < desired_monthly_pension:
    balances = []
    bal = current_savings
    ann = required_ann_contrib if np.isfinite(required_ann_contrib) else 0.0
    for year in range(0, years_to_retire + 1):
        balances.append(bal)
        if year < years_to_retire:
            bal = (bal + ann) * (1 + expected_return)

    years_axis = np.arange(age_now, age_now + len(balances))
    fig3 = go.Figure()
    fig3.add_trace(go.Scatter(x=years_axis, y=balances, mode="lines+markers", name="ยอดออมสะสม"))
    fig3.add_hline(y=lump_needed_annuity, line=dict(color="red", dash="dash"),
                   annotation_text="เป้าก้อนที่ต้องมี ณ เกษียณ", annotation_position="top left")
    fig3.update_layout(title="การจำลองยอดออมจนถึงวันเกษียณ",
                       xaxis_title="อายุ",
                       yaxis_title="ยอดออม (บาท)",
                       template="plotly_white")
    st.plotly_chart(fig3, use_container_width=True)
else:
    st.info("ไม่พบช่องว่าง — ระบบคาดว่าจะให้บำนาญเพียงพอตามเป้าหมาย")

st.markdown("---")
st.caption("หมายเหตุ: แบบจำลองเป็นการประมาณเชิงการเงินเพื่อช่วยวางแผน ไม่ใช่คำปรึกษาทางการเงินโดยตรง")
