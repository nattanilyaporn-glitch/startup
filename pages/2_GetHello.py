from dotenv import load_dotenv
import os
import streamlit as st
import requests

load_dotenv()  # take environment variables from .env.
api_key = os.environ.get("n8n_KEY")

st.title("Hello GET") 
st.header("GET/POST Example")

getbtn = st.button("GET")

if getbtn:
    resp = requests.get("http://localhost:5678/webhook/587b90bc-a643-4ed3-a9f9-70d96f4e87bc")
    st.write(resp.status_code)
    st.write(resp.text)
   
my_headers = {
    "Authorization" : api_key,
    "Content-Type" : "application/json"
}

#create a form
with st.form("post_form"):
    form_name = st.text_input("Name", value="Tan")
    form_submit = st.form_submit_button("Submit")
    if form_submit:
        resp = requests.post("http://localhost:5678/webhook/HelloPost",
                              headers=my_headers, 
                              json={"name":form_name})
        st.write(resp.status_code)
        st.write(resp.text)