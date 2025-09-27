import streamlit as st
import requests

st.title("Hello GET") 
st.header("GET/POST Example")

getbtn = st.button("Say Hello")

if getbtn:
    resp = requests.get("http://localhost:5678/webhook/587b90bc-a643-4ed3-a9f9-70d96f4e87bc")
    st.write(resp.status_code)
    st.write(resp.text)
   
my_headers = {
    "Authorization" : "Bearer Tan1616",
    "Content-Type" : "application/json"
}

postbtn = st.button("Say Hello with POST")
if postbtn:
    resp = requests.post("http://localhost:5678/webhook/HelloPost",
                          headers=my_headers, 
                          json={"name":"Tan"})
    st.write(resp.status_code)
    st.write(resp.text)