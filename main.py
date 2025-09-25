def main():
    import streamlit as st
    import pandas as pd
    import plotly.express as px

    st.set_page_config(page_title="HR Employee Attrition Dashboard", layout="wide")
    st.title("HR Employee Attrition Dashboard")

    # Load data
    df = pd.read_csv("Opendata_HR-Employee-Attrition.csv")

    # --- Metrics ---
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Employees", len(df))
    with col2:
        st.metric("Attrition Rate (%)", f"{(df['Attrition'].str.lower() == 'yes').mean() * 100:.2f}")
    with col3:
        st.metric("Average Monthly Income", f"{df['MonthlyIncome'].mode()[0] if 'MonthlyIncome' in df.columns else '-'}")

    st.markdown("---")

    # --- Charts ---
    st.subheader("Attrition by Department")
    if 'Department' in df.columns and 'Attrition' in df.columns:
        chart_data = df.groupby(['Department', 'Attrition']).size().reset_index(name='Count')
        fig = px.bar(chart_data, x='Department', y='Count', color='Attrition', barmode='group')
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Distribution of Monthly Income")
    if 'MonthlyIncome' in df.columns:
        fig2 = px.histogram(df, x='MonthlyIncome', nbins=30, title='Monthly Income Distribution')
        st.plotly_chart(fig2, use_container_width=True)

    # --- Table ---
    st.subheader("Employee Data Table")
    st.dataframe(df.head(50))


if __name__ == "__main__":
    main()
