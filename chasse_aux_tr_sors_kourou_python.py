import streamlit as st
import folium
from streamlit_folium import st_folium
import math
import time
from datetime import datetime, timedelta

# Configuration de la page Streamlit
st.set_page_config(
    page_title="Kourou Quest - Chasse aux Trésors",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- THÈME VISUEL (CSS personnalisé : ambiance spatiale & tropicale) ---
st.markdown(
    """
    <style>
    /* Fond général dégradé nuit guyanaise */
    .stApp {
        background: linear-gradient(160deg, #0b1120 0%, #0f2027 50%, #102820 100%);
        color: #e2e8f0;
    }
    /* Barre latérale plus sombre */
    section[data-testid="stSidebar"] {
        background: rgba(8, 14, 26, 0.95);
        border-right: 1px solid rgba(16, 185, 129, 0.25);
    }
    /* Titres en vert émeraude lumineux */
    h1, h2, h3 {
        color: #34d399 !important;
        text-shadow: 0 0 12px rgba(16, 185, 129, 0.35);
    }
    /* Boutons stylés */
    .stButton > button {
        border: 1px solid rgba(16, 185, 129, 0.5);
        border-radius: 12px;
        background: rgba(16, 185, 129, 0.12);
        color: #d1fae5;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        background: rgba(16, 185, 129, 0.3);
        border-color: #34d399;
        transform: translateY(-1px);
        box-shadow: 0 4px 14px rgba(16, 185, 129, 0.35);
    }
    /* Cartes (images & blocs) avec coins arrondis et ombre */
    img {
        border-radius: 14px;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.45);
    }
    /* Métriques mises en valeur */
    div[data-testid="stMetric"] {
        background: rgba(15, 23, 42, 0.6);
        border: 1px solid rgba(16, 185, 129, 0.2);
        border-radius: 14px;
        padding: 14px;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# --- DONNÉES DES 9 POINTS REMARQUABLES ---
STAGES = [
    {
        "id": 1,
        "name": "Les Roches Gravées de la Carapa",
        "desc": "Un site d'art rupestre précolombien amérindien unique. Rapprochez-vous des vestiges polis par le temps pour percer les mystères des premiers habitants de Kourou.",
        "lat": 5.1565, 
        "lng": -52.6841,
        "riddle": "Je suis gravé dans le granite de la Carapa, représentant souvent des figures anthropomorphes. Quel peuple m'a dessiné il y a des siècles ? (Indice: A_a_a_a_e_s)",
        "answers": ["arawak", "arawaks", "amerindien", "amerindiens"],
        "image": "https://loremflickr.com/640/400/rock,carving?lock=1"
    },
    {
        "id": 2,
        "name": "La Tour Dreyfus (Pointe des Roches)",
        "desc": "Ancien télégraphe sémaphore qui communiquait avec les îles du Salut. Elle surveillait également les allées et venues des bateaux de bagnards.",
        "lat": 5.1593, 
        "lng": -52.6278,
        "riddle": "Je servais de moyen de communication optique avec les îles du Salut. Comment s'appelle ce système de bras articulés ? (Indice: S_m_p_o_e)",
        "answers": ["semaphore"],
        "image": "https://loremflickr.com/640/400/lighthouse,tower?lock=2"
    },
    {
        "id": 3,
        "name": "Le Vieux Port de Kourou",
        "desc": "Lieu historique de déchargement et cœur maritime originel de la ville, bordé par le fleuve Kourou. Observez le balancement des pirogues.",
        "lat": 5.1539,
        "lng": -52.6418,
        "riddle": "Quel fleuve sauvage se jette dans l'océan Atlantique juste à côté de ce port historique ?",
        "answers": ["kourou", "le kourou"],
        "image": "https://loremflickr.com/640/400/harbor,boat?lock=3"
    },
    {
        "id": 4,
        "name": "Le Musée de l'Espace (CSG)",
        "desc": "Entrée majestueuse du Centre Spatial Guyanais. C'est ici que l'Europe spatiale décolle vers l'infini.",
        "lat": 5.2017,
        "lng": -52.7303,
        "riddle": "Quel est le nom du célèbre lanceur lourd européen dont la réplique grandeur nature trône à l'extérieur ? (Indice: A_i_a_e 5 ou 6)",
        "answers": ["ariane", "ariane 5", "ariane 6", "ariane5", "ariane6"],
        "image": "https://loremflickr.com/640/400/rocket,space?lock=4"
    },
    {
        "id": 5,
        "name": "Le Lac Bois Diable",
        "desc": "Havre de paix et de loisirs au centre de Kourou, entouré de verdure et idéal pour se détendre entre deux énigmes.",
        "lat": 5.1610,
        "lng": -52.6470,
        "riddle": "De quel arbre guyanais réputé pour sa dureté et sa résistance légendaire ce lac tire-t-il son nom ? (Indice: B_i_ _i_a_l_)",
        "answers": ["bois diable", "bois-diable", "le bois diable"],
        "image": "https://loremflickr.com/640/400/lake,forest?lock=5"
    },
    {
        "id": 6,
        "name": "La Plage de la Cocoteraie",
        "desc": "Bordée de cocotiers face à l'océan Atlantique, un lieu parfait pour capter les brises marines.",
        "lat": 5.1633,
        "lng": -52.6318,
        "riddle": "Quel type d'arbre fruitier tropical donne son nom à cette magnifique plage de sable ? (Indice: C_c_t_e_)",
        "answers": ["cocotier", "cocotiers", "le cocotier"],
        "image": "https://loremflickr.com/640/400/beach,palm?lock=6"
    },
    {
        "id": 7,
        "name": "Le Village Saramaka",
        "desc": "Un quartier culturel et historique fondé par les descendants des noirs marrons, riches de traditions et d'artisanat du bois (l'art Tembe).",
        "lat": 5.1512,
        "lng": -52.6450,
        "riddle": "Comment s'appelle l'art géométrique traditionnel coloré dessiné et sculpté par les Saramaka ? (Indice: T_m_é)",
        "answers": ["tembe", "tembe", "art tembe", "l'art tembe"],
        "image": "https://loremflickr.com/640/400/wood,art?lock=7"
    },
    {
        "id": 8,
        "name": "Le Mont Café",
        "desc": "Point culminant modeste offrant une vue panoramique sur les environs sauvages et la canopée de Kourou.",
        "lat": 5.1650,
        "lng": -52.6800,
        "riddle": "Quelle boisson noire stimulante et parfumée, cultivée jadis sur ses flancs, donne son nom à ce mont ?",
        "answers": ["cafe", "le cafe"],
        "image": "https://loremflickr.com/640/400/coffee,plantation?lock=8"
    },
    {
        "id": 9,
        "name": "Débarcadère des Îles du Salut",
        "desc": "L'étape finale de votre quête ! Le point d'embarquement vers les îles Royale, Saint-Joseph et du Diable.",
        "lat": 5.1582,
        "lng": -52.6295,
        "riddle": "Quelle est la plus petite des trois îles du Salut, célèbre pour avoir détenu le capitaine Alfred Dreyfus ? (Indice: Île du D_a_l_)",
        "answers": ["diable", "ile du diable", "l'ile du diable"],
        "image": "https://loremflickr.com/640/400/island,tropical?lock=9"
    }
]

# --- FONCTIONS DE CALCUL ---
def calculate_distance(lat1, lon1, lat2, lon2):
    """Calcule la distance en mètres entre deux coordonnées GPS (formule de Haversine)."""
    R = 6371000.0 # Rayon de la Terre en mètres
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = math.sin(delta_phi / 2.0) ** 2 + \
        math.cos(phi1) * math.cos(phi2) * \
        math.sin(delta_lambda / 2.0) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

# --- INITIALISATION DE L'ÉTAT DE SESSION ---
if 'initialized' not in st.session_state:
    st.session_state.initialized = True
    st.session_state.username = ""
    st.session_state.current_stage_idx = 0
    st.session_state.score = 0
    st.session_state.user_lat = 5.1600
    st.session_state.user_lng = -52.6400
    st.session_state.proximity_triggered = False
    st.session_state.timer_start = None
    st.session_state.game_completed = False
    st.session_state.history = []

# --- ÉCRAN DE CONNEXION ---
if not st.session_state.username:
    st.title("🧭 Kourou Expédition")
    st.markdown("### Chasse aux Trésors Urbaine Interactive 🚀🌴")

    # Bannière d'accueil
    st.image(
        "https://loremflickr.com/1200/350/rocket,jungle?lock=42",
        use_container_width=True,
        caption="Cap sur Kourou, la cité spatiale au cœur de la forêt guyanaise"
    )

    st.write(
        "Découvrez les **9 points remarquables** de la ville spatiale. "
        "Dès que vous approchez à moins de **20 mètres** d'un point, un compte à rebours de 5 minutes démarre et une énigme s'ouvre !"
    )

    # Petit rappel des règles, façon « briefing »
    with st.expander("📋 Briefing de mission (comment jouer)"):
        st.markdown(
            "- 🗺️ Suivez l'itinéraire sur la carte, point par point.\n"
            "- 📍 Approchez-vous d'un lieu pour **déverrouiller** son énigme.\n"
            "- ⏱️ Répondez **vite** : plus il reste de temps, plus vous gagnez de points !\n"
            "- 🏆 Enchaînez les 9 étapes pour terminer l'expédition.\n\n"
            "_Astuce démo : utilisez le **Panneau de Simulation** à gauche pour vous déplacer sans bouger de chez vous._"
        )

    with st.form("auth_form"):
        username_input = st.text_input("Saisissez votre pseudo d'explorateur :", placeholder="Aventurier973")
        submit_button = st.form_submit_button("Développer la boussole")
        
        if submit_button:
            if len(username_input.strip()) >= 3:
                st.session_state.username = username_input.strip()
                st.session_state.user_lat = STAGES[0]["lat"] + 0.0015 # Position de départ simulée proche du premier point
                st.session_state.user_lng = STAGES[0]["lng"] + 0.0015
                st.rerun()
            else:
                st.error("⚠️ Votre pseudo doit contenir au moins 3 caractères.")
    st.stop()

# --- INTERFACE PRINCIPALE ---
st.sidebar.title(f"👤 Agent : {st.session_state.username}")
st.sidebar.markdown(f"🏆 **Score actuel :** `{st.session_state.score} pts`")

if not st.session_state.game_completed:
    st.sidebar.markdown(f"📍 **Étape :** `{st.session_state.current_stage_idx + 1} / 9`")
    st.sidebar.progress(st.session_state.current_stage_idx / len(STAGES))
else:
    st.sidebar.success("🎉 Aventure terminée !")
    st.sidebar.progress(1.0)

# Récupération de l'étape active
current_stage = STAGES[st.session_state.current_stage_idx]

# --- MODULE DE SIMULATION (BARRE LATÉRALE) ---
st.sidebar.markdown("---")
st.sidebar.markdown("### 🛠️ Panneau de Simulation (Démo)")
st.sidebar.write("Simulez vos déplacements dans Kourou sans bouger de chez vous.")

# Bouton de téléportation directe sur zone (< 20m)
if not st.session_state.game_completed:
    if st.sidebar.button("🛸 Se téléporter sur zone (< 20m)", use_container_width=True):
        st.session_state.user_lat = current_stage["lat"] + 0.00005
        st.session_state.user_lng = current_stage["lng"] + 0.00005
        st.rerun()

    if st.sidebar.button("🚶 S'éloigner du lieu (Hors-zone)", use_container_width=True):
        st.session_state.user_lat = current_stage["lat"] + 0.005
        st.session_state.user_lng = current_stage["lng"] + 0.005
        st.session_state.proximity_triggered = False
        st.session_state.timer_start = None
        st.rerun()

# Réglage manuel de position GPS via curseurs
st.session_state.user_lat = st.sidebar.slider(
    "Latitude Virtuelle", 
    min_value=5.1300, 
    max_value=5.2200, 
    value=float(st.session_state.user_lat), 
    format="%.5f"
)
st.session_state.user_lng = st.sidebar.slider(
    "Longitude Virtuelle", 
    min_value=-52.7500, 
    max_value=-52.6000, 
    value=float(st.session_state.user_lng), 
    format="%.5f"
)

# Option de triche/saut d'étape
if not st.session_state.game_completed:
    if st.sidebar.button("⏩ Passer cette étape", use_container_width=True):
        st.session_state.history.append((current_stage["name"], "Passé", 0))
        if st.session_state.current_stage_idx < len(STAGES) - 1:
            st.session_state.current_stage_idx += 1
            st.session_state.proximity_triggered = False
            st.session_state.timer_start = None
            # Repositionner l'utilisateur virtuel un peu avant la prochaine étape
            next_stage = STAGES[st.session_state.current_stage_idx]
            st.session_state.user_lat = next_stage["lat"] + 0.001
            st.session_state.user_lng = next_stage["lng"] + 0.001
        else:
            st.session_state.game_completed = True
        st.rerun()

# --- LOGIQUE DE GEOFENCING ---
dist_to_target = calculate_distance(
    st.session_state.user_lat, 
    st.session_state.user_lng, 
    current_stage["lat"], 
    current_stage["lng"]
)

if dist_to_target <= 20.0 and not st.session_state.proximity_triggered and not st.session_state.game_completed:
    st.session_state.proximity_triggered = True
    st.session_state.timer_start = datetime.now()
    st.toast("🚨 Entrée en zone d'énigme ! Compte à rebours de 5 minutes activé.")

# Gestion du timer actif
time_expired = False
seconds_left = 300
if st.session_state.proximity_triggered and st.session_state.timer_start:
    elapsed = (datetime.now() - st.session_state.timer_start).total_seconds()
    seconds_left = max(0, int(300 - elapsed))
    if seconds_left <= 0:
        time_expired = True

# --- ÉCRAN FINAL DE VICTOIRE ---
if st.session_state.game_completed:
    st.balloons()
    st.title("🏆 Mission Accomplie, Félicitations !")
    st.markdown(f"Vous avez exploré les 9 points remarquables de Kourou avec brio !")
    st.markdown(f"### **Votre Score Final :** `{st.session_state.score} points`")
    
    # Historique de l'expédition
    st.markdown("### 📜 Rapport de Mission")
    for name, status, pts in st.session_state.history:
        st.write(f"- **{name}** : {status} (`+{pts} pts`)")
        
    if st.button("Recommencer une partie"):
        st.session_state.clear()
        st.rerun()
    st.stop()

# --- AFFICHAGE ÉTAPE DE CHASSE EN COURS ---
st.title("🧭 Chasse aux Trésors - Kourou")
st.markdown("---")

col1, col2 = st.columns([3, 2])

with col1:
    st.subheader("🗺️ Carte Générale de Kourou & Points de Passage")
    
    # Création de la carte Folium centrée sur Kourou
    m = folium.Map(
        location=[5.1630, -52.6500], 
        zoom_start=13,
        tiles="CartoDB dark_matter"
    )
    
    # 1. Tracé de l'itinéraire séquentiel global (tous les points du parcours)
    coordinates = [[s["lat"], s["lng"]] for s in STAGES]
    folium.PolyLine(
        coordinates, 
        color="#10b981", 
        weight=2.5, 
        opacity=0.6,
        dash_array='5, 10'
    ).add_to(m)
    
    # 2. Ajout de marqueurs pour tous les points (débloqués ou futurs)
    for idx, stage in enumerate(STAGES):
        if idx < st.session_state.current_stage_idx:
            # Étapes déjà résolues (Vert)
            folium.Marker(
                [stage["lat"], stage["lng"]],
                popup=f"Étape {idx+1} : {stage['name']} (Résolue)",
                icon=folium.Icon(color="green", icon="ok-sign")
            ).add_to(m)
        elif idx == st.session_state.current_stage_idx:
            # Étape en cours (Orange ou Rouge si géoref activé)
            color_marker = "cadetblue" if not st.session_state.proximity_triggered else "red"
            folium.Marker(
                [stage["lat"], stage["lng"]],
                popup=f"Étape {idx+1} : {stage['name']} (Cible Active)",
                icon=folium.Icon(color=color_marker, icon="info-sign")
            ).add_to(m)
            # Ajout du cercle de Geofencing de 20 mètres
            folium.Circle(
                [stage["lat"], stage["lng"]],
                radius=20,
                color="red" if st.session_state.proximity_triggered else "orange",
                fill=True,
                fill_opacity=0.2
            ).add_to(m)
        else:
            # Étapes futures masquées/grisées
            folium.Marker(
                [stage["lat"], stage["lng"]],
                popup=f"Étape {idx+1} (Verrouillée)",
                icon=folium.Icon(color="gray", icon="lock")
            ).add_to(m)
            
    # 3. Marqueur de l'utilisateur (Bleu)
    folium.Marker(
        [st.session_state.user_lat, st.session_state.user_lng],
        popup="Votre position (Simulée ou GPS)",
        icon=folium.Icon(color="blue", icon="user")
    ).add_to(m)
    
    # Rendu de la carte interactif
    st_folium(m, width="100%", height=400, key="kourou_map")

with col2:
    st.subheader("🎯 Cible Actuelle")
    st.info(f"📍 **{current_stage['name']}**")
    # Photo illustrative du lieu
    if current_stage.get("image"):
        st.image(current_stage["image"], use_container_width=True, caption=current_stage["name"])
    st.write(current_stage["desc"])
    
    # Affichage de la distance dynamique
    if dist_to_target > 20.0:
        st.metric(
            label="Distance restante", 
            value=f"{dist_to_target:.1f} mètres" if dist_to_target < 1000 else f"{dist_to_target/1000:.2f} km",
            delta=f"{dist_to_target - 20:.1f} m hors cible",
            delta_color="inverse"
        )
        
        st.warning("🔒 **Sas d'énigme verrouillé.** Rapprochez-vous à moins de 20 mètres de la cible pour ouvrir l'énigme !")
    else:
        st.metric(
            label="Distance restante", 
            value=f"{dist_to_target:.1f} mètres",
            delta="🎯 SUR ZONE !",
            delta_color="normal"
        )
        
        st.success("🔓 **Sas d'énigme déverrouillé !**")
        
        # --- PANNEAU ÉNIGME ET COMPTE À REBOURS ---
        st.markdown("### ⚠️ ÉNIGME ACTIVE")
        
        # Affichage du compte à rebours
        minutes_left = seconds_left // 60
        secs_left = seconds_left % 60
        timer_text = f"{minutes_left:02d}:{secs_left:02d}"
        
        if seconds_left > 60:
            st.error(f"⏱️ Temps restant : **{timer_text}**")
        else:
            st.error(f"🚨 URGENCE - Temps restant : **{timer_text}** (Dépêchez-vous !)")
            
        st.write(f"_*Énigme :*_ {current_stage['riddle']}")
        
        # Formulaire de réponse
        with st.form("riddle_form"):
            user_answer = st.text_input("Saisissez votre réponse :", placeholder="Votre décryptage...")
            submit_ans = st.form_submit_button("Soumettre la réponse")
            
            if submit_ans:
                normalized_user = user_answer.strip().lower()
                # Vérification
                is_correct = any(ans == normalized_user for ans in current_stage["answers"])
                
                if is_correct:
                    points_won = 100 + int(seconds_left / 3)
                    st.session_state.score += points_won
                    st.session_state.history.append((current_stage["name"], f"Résolue (+{points_won} pts)", points_won))
                    
                    st.success(f"🎉 Bonne réponse ! Vous gagnez {points_won} points.")
                    time.sleep(1.5)
                    
                    # Passage à l'étape suivante
                    if st.session_state.current_stage_idx < len(STAGES) - 1:
                        st.session_state.current_stage_idx += 1
                        st.session_state.proximity_triggered = False
                        st.session_state.timer_start = None
                        # Téléportation simulée un peu à l'écart de la prochaine étape
                        next_s = STAGES[st.session_state.current_stage_idx]
                        st.session_state.user_lat = next_s["lat"] + 0.001
                        st.session_state.user_lng = next_s["lng"] + 0.001
                    else:
                        st.session_state.game_completed = True
                    st.rerun()
                else:
                    st.error("❌ Ce n'est pas la bonne réponse. Analysez bien l'indice !")
                    
        # Gestion automatique du temps écoulé
        if time_expired:
            st.session_state.score += 30
            st.session_state.history.append((current_stage["name"], "Temps Écoulé (+30 pts)", 30))
            st.warning("⏱️ Temps écoulé ! Étape débloquée avec pénalité.")
            time.sleep(2)
            if st.session_state.current_stage_idx < len(STAGES) - 1:
                st.session_state.current_stage_idx += 1
                st.session_state.proximity_triggered = False
                st.session_state.timer_start = None
            else:
                st.session_state.game_completed = True
            st.rerun()