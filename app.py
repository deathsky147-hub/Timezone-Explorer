import streamlit as st
import folium
from streamlit_folium import st_folium
from timezonefinder import TimezoneFinder
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw
from streamlit_image_coordinates import streamlit_image_coordinates
from streamlit_autorefresh import st_autorefresh

st_autorefresh(interval=1000, key="ura")

st.set_page_config(
    page_title="TimezoneExplorer",
    page_icon="🌍",
    layout="wide"
)

st.title("Timezone Explorer 🌍")
st.write("Izberi dve lokaciji na zemljevidu in primerjaj njuna časovna pasova.")

tf = TimezoneFinder()

if "lokacija1" not in st.session_state:
    st.session_state.lokacija1 = None

if "lokacija2" not in st.session_state:
    st.session_state.lokacija2 = None

if "naslednja" not in st.session_state:
    st.session_state.naslednja = 1

if "zadnji_klik" not in st.session_state:
    st.session_state.zadnji_klik = None

col1, col2, col3 = st.columns([3,1,1])

with col1:
    img = Image.open("Blank_World_Map.png")

    img = img.resize((1000, int(img.height*1000/img.width)))

    risanje = ImageDraw.Draw(img)

    W, H = img.size

    if st.session_state.lokacija1 is not None:
        lat, lon = st.session_state.lokacija1

        x = (lon+180)/360*W
        y = (90-lat)/180*H

        risanje.ellipse(
            (x-7,y-7,x+7,y+7),
            fill="red",
            outline="white",
            width=2
        )

    if st.session_state.lokacija2 is not None:
        lat, lon = st.session_state.lokacija2

        x = (lon+180)/360*W
        y = (90-lat)/180*H

        risanje.ellipse(
            (x-7,y-7,x+7,y+7),
            fill="blue",
            outline="white",
            width=2
        )

    value = streamlit_image_coordinates(
        img,
        width=1000,
        key="world_map"
    )

    if value is not None:
        klik = (value["x"], value["y"])

        if klik != st.session_state.zadnji_klik:
            st.session_state.zadnji_klik = klik

            x, y = klik

            lon = (x / W) * 360 - 180
            lat = 90 - (y / H) * 180

            if st.session_state.naslednja == 1:
                st.session_state.lokacija1 = (lat, lon)
                st.session_state.naslednja = 2
            else:
                st.session_state.lokacija2 = (lat, lon)
                st.session_state.naslednja = 1
            st.rerun()

    if st.session_state.lokacija1 is not None and st.session_state.lokacija2 is not None:
        lat1, lon1 = st.session_state.lokacija1
        lat2, lon2 = st.session_state.lokacija2

        tz1 = tf.timezone_at(lat=lat1, lng=lon1)
        tz2 = tf.timezone_at(lat=lat2, lng=lon2)

        if tz1 and tz2:
            cas1 = datetime.now(ZoneInfo(tz1))
            cas2 = datetime.now(ZoneInfo(tz2))

            razlika = cas2.utcoffset() - cas1.utcoffset()
            razlika_ur = int(razlika.total_seconds()/3600)

            if razlika_ur > 0:
                st.subheader(f"Lokacija 2 je {razlika_ur}h naprej.")
            elif razlika_ur < 0:
                st.subheader(f"Lokacija 2 je {abs(razlika_ur)}h nazaj.")
            else:
                st.subheader("Lokaciji imata enak čas")

with col2:
    st.subheader("Lokacija 1 🟥")
    if st.session_state.lokacija1 is not None:
        lat, lon = st.session_state.lokacija1
        timezone = tf.timezone_at(lat=lat, lng=lon)

        st.write(f"Geografska širina: {abs(lat):.2f}° {'S' if lat >= 0 else 'J'}")
        st.write(f"Geografska dolžina: {abs(lon):.2f}° {'V' if lon >= 0 else 'Z'}")

        if timezone:
            st.success(f"Časovni pas: {timezone}")

            lokalni_cas = datetime.now(ZoneInfo(timezone))
            st.subheader(f"🕒 Trenutni čas: {lokalni_cas.strftime('%H:%M:%S')}")
        else:
            st.warning("Časovni pas ni bil določen!")
    else:
        st.info("Izberi prvo lokacijo")
            
with col3:
    st.subheader("Lokacija 2 🟦")

    if st.session_state.lokacija2 is not None:
        lat, lon = st.session_state.lokacija2
        timezone = tf.timezone_at(lat=lat, lng=lon)

        st.write(f"Geografska širina: {abs(lat):.2f}° {'S' if lat >= 0 else 'J'}")
        st.write(f"Geografska dolžina: {abs(lon):.2f}° {'V' if lon >= 0 else 'Z'}")

        if timezone:
            st.success(f"Časovni pas: {timezone}")

            lokalni_cas = datetime.now(ZoneInfo(timezone))
            st.subheader(f"🕒 Trenutni čas: {lokalni_cas.strftime('%H:%M:%S')}")
        else:
            st.warning("Časovni pas ni bil določen!")
    else:
        st.info("Izberi drugo lokacijo.")