import streamlit as st
import requests
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title="Position de l'ISS en temps réel")

st.title("🛰️ Suivi en direct de la position de l'ISS")
st.subheader("Avec l'API Open Notify et Streamlit-Folium, via Python")
st.write("Cliquez sur le bouton pour actualiser la position de l'ISS.")
# --- 1. Initialisation de la mémoire (Session State) ---
# Si on n'a pas encore de position en mémoire, on met des valeurs par défaut (0,0)
if 'lat' not in st.session_state:
    st.session_state.lat = 0.0
    st.session_state.lon = 0.0
    st.session_state.first_load = True # Pour savoir si c'est le tout premier lancement

# --- 2. Fonction de récupération des données ---
def update_position():
    try:
        response = requests.get("http://api.open-notify.org/iss-now.json")
        data = response.json()
        st.session_state.lat = float(data['iss_position']['latitude'])
        st.session_state.lon = float(data['iss_position']['longitude'])
        st.session_state.first_load = False
        # Pas besoin de return, on a modifié le session_state directement
    except Exception as e:
        st.error(f"Erreur API : {e}")

# --- 3. Logique de mise à jour ---

# Si c'est le tout premier lancement, on charge les données une fois
if st.session_state.first_load:
    update_position()

# Le bouton appelle la fonction update_position quand on clique dessus
if st.button('🔄 Actualiser la position'):
    update_position()
    # Le clic relance le script, mais comme on a mis à jour le session_state,
    # les nouvelles valeurs seront utilisées plus bas.
# --- 4. Préparation de l'icône personnalisée ---
# URL d'une image PNG transparente de l'ISS (Wikipedia)
iss_img_url = "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d0/International_Space_Station.svg/320px-International_Space_Station.svg.png"

# Création de l'objet CustomIcon
# Il est IMPORTANT de définir la taille, sinon l'image sera énorme.
icon_size = (80, 80)   # Largeur, Hauteur en pixels
icon_anchor = (40, 40) # Le point exact qui pointera sur la lat/lon (la moitié de la taille pour centrer)

iss_icon = folium.CustomIcon(
    icon_image=iss_img_url,
    icon_size=icon_size,
    icon_anchor=icon_anchor,
    popup_anchor=(0, -40) # Décale la bulle popup un peu au-dessus de l'image
)
# --- 5. Affichage (On utilise les valeurs stockées en mémoire) ---
st.write(f"Latitude: {st.session_state.lat}, Longitude: {st.session_state.lon}")

# Création de la carte avec les valeurs FIXES du session_state
m = folium.Map(location=[st.session_state.lat, st.session_state.lon], zoom_start=4)

folium.Marker(
    [st.session_state.lat, st.session_state.lon],
    popup="La Station Spatiale Internationale est dans l'espace depuis 1998!",
    tooltip="Cliquez pour en savoir plus",
    icon=iss_icon
).add_to(m)

# --- ASTUCE CRUCIALE ---
# returned_objects=[] empêche la carte de renvoyer des infos à Python
# Cela coupe le "Ping-Pong" inutile si tu n'as pas besoin de récupérer les clics sur la carte
st_folium(m, width=700, height=500, returned_objects=[])