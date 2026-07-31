import streamlit as st
import plotly.graph_objects as go
import threading
import time
from classe_sol_finale_Anas_Djobbi import MQTTListener

# ─────────────────────────────────────────────
#  CONFIGURATION
# ─────────────────────────────────────────────
MQTT_BROKER  = "loraserver.tetaneutral.net"
MQTT_PORT    = 1883
MQTT_TOPIC   = "BCS-I/RX"
MODEL_PATH   = r"C:\Users\anasd\OneDrive\Bureau\stagePFE\Solution_Hybride\modele_ML.json"

NODE_I_POS         = 0.0   # Nœud I fixe
NODE_R_POS_INITIAL = 1.0   # Position initiale de R
TRAJECTORY_MAX     = 50    # Nombre max de points gardés


# ─────────────────────────────────────────────
#  INITIALISATION SESSION
# ─────────────────────────────────────────────
def init_session():
    defaults = {
        "listener":       None,
        "r_position":     NODE_R_POS_INITIAL,
        "trajectory":     [NODE_R_POS_INITIAL],
        "historique":     [],          # liste de dicts {heure, rtt, pbr, hybride, position}
        "calcul_en_cours": False,
        "statut":         "",          # message de statut affiché sous le bouton
        "is_connected":   False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


# ─────────────────────────────────────────────
#  DÉMARRAGE DU LISTENER (une seule fois)
# ─────────────────────────────────────────────
def get_listener() -> MQTTListener:
    if st.session_state.listener is None:
        try:
            listener = MQTTListener(
                broker=MQTT_BROKER,
                port=MQTT_PORT,
                topic=MQTT_TOPIC,
                chemin=MODEL_PATH,
            )
            listener.start()
            st.session_state.listener    = listener
            st.session_state.is_connected = True
        except Exception as e:
            st.session_state.is_connected = False
            st.error(f"Impossible de démarrer le listener MQTT : {e}")
    return st.session_state.listener


# ─────────────────────────────────────────────
#  LANCEMENT DU CALCUL DANS UN THREAD
#  (car calcul_distance() bloque 6 secondes)
# ─────────────────────────────────────────────
def lancer_calcul():
    """Appelé au clic sur le bouton — lance calcul_distance() en arrière-plan."""
    if st.session_state.calcul_en_cours:
        return

    listener = st.session_state.listener
    if listener is None:
        st.session_state.statut = "⚠️ Listener non initialisé."
        return

    st.session_state.calcul_en_cours = True
    st.session_state.statut = "⏳ Calcul en cours… (attente de convergence)"

    def _run():
        try:
            distance = listener.calcul_distance()   # bloque ~6 s
            if distance is not None:
                st.session_state.r_position = distance

                # Trajectoire
                st.session_state.trajectory.append(distance)
                if len(st.session_state.trajectory) > TRAJECTORY_MAX:
                    st.session_state.trajectory = st.session_state.trajectory[-TRAJECTORY_MAX:]

                # Historique
                st.session_state.historique.append({
                    "Heure":     time.strftime("%H:%M:%S"),
                    "RTT (m)":   round(listener.last_rtt,   3) if listener.last_rtt   is not None else "—",
                    "PBR (m)":   round(listener.last_pbr,   3) if listener.last_pbr   is not None else "—",
                    "Hybride (m)": round(listener.last_hybride, 3) if listener.last_hybride is not None else "—",
                    "Position R (m)": round(distance, 3),
                })

                st.session_state.statut = f" Nouvelle position de R : {distance:.3f} m"
            else:
                st.session_state.statut = " Distance non disponible — réessayez."
        except Exception as e:
            st.session_state.statut = f" Erreur : {e}"
        finally:
            st.session_state.calcul_en_cours = False

    t = threading.Thread(target=_run, daemon=True)
    t.start()


# ─────────────────────────────────────────────
#  CONSTRUCTION DU GRAPHIQUE PLOTLY
# ─────────────────────────────────────────────
def build_figure(trajectory: list, current_pos: float) -> go.Figure:
    x_max = max(max(trajectory) + 1.5, 5.0)

    fig = go.Figure()

    # ── Axe 1D ──────────────────────────────
    fig.add_shape(type="line",
                  x0=-0.3, y0=0, x1=x_max, y1=0,
                  line=dict(color="#94a3b8", width=2))
    fig.add_annotation(x=x_max, y=0,
                       text="→ x (m)", showarrow=False,
                       font=dict(size=13, color="#64748b"))

    # ── Marques kilométriques ───────────────
    for x in range(0, int(x_max) + 1):
        fig.add_shape(type="line",
                      x0=x, y0=-0.07, x1=x, y1=0.07,
                      line=dict(color="#cbd5e1", width=1))
        fig.add_annotation(x=x, y=-0.15,
                           text=str(x), showarrow=False,
                           font=dict(size=10, color="#94a3b8"))

    # ── Trajectoire (trail) ─────────────────
    if len(trajectory) > 1:
        fig.add_trace(go.Scatter(
            x=trajectory, y=[0] * len(trajectory),
            mode="lines+markers",
            line=dict(color="#f87171", width=2, dash="dot"),
            marker=dict(size=5, color="#f87171"),
            name="Trajectoire",
            hovertemplate="x = %{x:.3f} m<extra></extra>",
        ))

    # ── Nœud I (fixe — carré bleu) ─────────
    fig.add_trace(go.Scatter(
        x=[NODE_I_POS], y=[0],
        mode="markers+text",
        marker=dict(size=22, color="#3b82f6", symbol="square",
                    line=dict(color="white", width=2)),
        text=["I"], textposition="top center",
        textfont=dict(size=14, color="#3b82f6"),
        name="Nœud I (fixe)",
        hoverinfo="text",
        hovertext=f"Nœud I — x = {NODE_I_POS:.2f} m",
    ))

    # ── Nœud R (mobile — cercle rouge) ─────
    fig.add_trace(go.Scatter(
        x=[current_pos], y=[0],
        mode="markers+text",
        marker=dict(size=26, color="#ef4444", symbol="circle",
                    line=dict(color="white", width=2)),
        text=["R"], textposition="top center",
        textfont=dict(size=14, color="#ef4444"),
        name="Nœud R (position actuelle)",
        hoverinfo="text",
        hovertext=f"Nœud R — x = {current_pos:.3f} m",
    ))

    # ── Flèche distance I→R ─────────────────
    if current_pos > 0.05:
        fig.add_annotation(
            x=current_pos / 2, y=0.22,
            text=f"d = {current_pos:.3f} m",
            showarrow=False,
            font=dict(size=12, color="#6366f1"),
            bgcolor="rgba(99,102,241,0.08)",
            bordercolor="#6366f1",
            borderwidth=1,
            borderpad=4,
        )
        fig.add_shape(type="line",
                      x0=0, y0=0.15, x1=current_pos, y1=0.15,
                      line=dict(color="#6366f1", width=1.5, dash="dot"))

    fig.update_layout(
        height=280,
        margin=dict(l=20, r=20, t=30, b=20),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            range=[-0.5, x_max],
            showgrid=False, zeroline=False,
            showticklabels=False,
        ),
        yaxis=dict(
            range=[-0.4, 0.5],
            showgrid=False, zeroline=False,
            showticklabels=False,
        ),
        showlegend=True,
        legend=dict(orientation="h", y=1.15, x=0.5,
                    xanchor="center", font=dict(size=11)),
        hovermode="x unified",
    )
    return fig


# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
def main():
    init_session()

    st.set_page_config(
        page_title="Localisation 1D — BCS + IA",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # ── CSS personnalisé ─────────────────────
    st.markdown("""
    <style>
      [data-testid="stAppViewContainer"] { background: #f8fafc; }
      .titre-principal {
        font-size: 1.6rem; font-weight: 700; color: #1e293b;
        border-left: 5px solid #6366f1; padding-left: 14px;
        margin-bottom: 4px;
      }
      .sous-titre { color: #64748b; font-size: 0.95rem; margin-bottom: 1rem; }
      .card {
        background: white; border-radius: 12px;
        padding: 18px 20px; margin-bottom: 14px;
        box-shadow: 0 1px 6px rgba(0,0,0,0.07);
      }
      .card-label { font-size: 0.75rem; color: #94a3b8;
                    text-transform: uppercase; letter-spacing: .05em; }
      .card-value { font-size: 1.5rem; font-weight: 700; color: #1e293b; }
      .badge-ok  { background:#dcfce7; color:#16a34a;
                   padding:3px 10px; border-radius:99px; font-size:.8rem; }
      .badge-wait{ background:#fef9c3; color:#92400e;
                   padding:3px 10px; border-radius:99px; font-size:.8rem; }
      .badge-err { background:#fee2e2; color:#b91c1c;
                   padding:3px 10px; border-radius:99px; font-size:.8rem; }
    </style>
    """, unsafe_allow_html=True)

    # ── En-tête ──────────────────────────────
    st.markdown('<div class="titre-principal">📡 Localisation 1D — BCS + Intelligence Artificielle</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="sous-titre">PFE · Anas Djobbi · IRIT  · Localisation indoor par solution hybride BCS + XGBoost</div>',
                unsafe_allow_html=True)
    st.markdown("---")

    # ── Démarrage du listener ────────────────
    listener = get_listener()

    # ═════════════════ SIDEBAR ═══════════════
    with st.sidebar:
        st.header("⚙️ Configuration")

        # État de connexion
        if st.session_state.is_connected and listener is not None and listener.is_running:
            st.markdown('<span class="badge-ok">● Connecté au broker MQTT</span>',
                        unsafe_allow_html=True)
        else:
            st.markdown('<span class="badge-err">● Déconnecté</span>',
                        unsafe_allow_html=True)
            if st.button("🔄 Reconnecter"):
                st.session_state.listener = None
                st.rerun()

        st.markdown("---")
        st.markdown(f"**Broker** : `{MQTT_BROKER}`")
        st.markdown(f"**Topic**  : `{MQTT_TOPIC}`")
        st.markdown(f"**Port**   : `{MQTT_PORT}`")

        st.markdown("---")
        st.markdown(f"**Nœud I** — position fixe : `x = {NODE_I_POS:.2f} m`")
        st.markdown(f"**Nœud R** — position initiale : `x = {NODE_R_POS_INITIAL:.2f} m`")

        st.markdown("---")
        nb = len(st.session_state.trajectory)
        st.caption(f"Points trajectoire : {nb} / {TRAJECTORY_MAX}")
        st.progress(min(nb / TRAJECTORY_MAX, 1.0))

        # Détection déplacement
        if listener is not None:
            en_mouvement = listener.verif_depalcement()
            if en_mouvement:
                st.markdown('<span class="badge-ok">🚶 Nœud R en déplacement</span>',
                            unsafe_allow_html=True)
            else:
                st.markdown('<span class="badge-wait">🔴 Nœud R stationnaire</span>',
                            unsafe_allow_html=True)

        st.markdown("---")
        if st.button("🗑️ Réinitialiser la trajectoire"):
            st.session_state.trajectory = [NODE_R_POS_INITIAL]
            st.session_state.r_position = NODE_R_POS_INITIAL
            st.session_state.historique = []
            st.session_state.statut     = ""
            st.rerun()

    # ═════════════════ CORPS PRINCIPAL ═══════
    col_graph, col_panel = st.columns([3, 1])

    with col_graph:
        st.subheader("🗺️ Repère 1D")

        # Graphique
        fig = build_figure(st.session_state.trajectory,
                           st.session_state.r_position)
        st.plotly_chart(fig, use_container_width=True)

        # ── Bouton CALCULER ──────────────────
        st.markdown('<div style="height:6px"></div>', unsafe_allow_html=True)

        btn_label = "⏳ Calcul en cours…" if st.session_state.calcul_en_cours \
                    else "📍 Calculer la position de R"

        btn_clicked = st.button(
            btn_label,
            disabled=st.session_state.calcul_en_cours,
            type="primary",
            use_container_width=True,
        )

        if btn_clicked and not st.session_state.calcul_en_cours:
            lancer_calcul()
            # Re-run immédiatement pour afficher "en cours"
            time.sleep(0.1)
            st.rerun()

        # Message de statut sous le bouton
        if st.session_state.statut:
            if st.session_state.statut.startswith(""):
                st.success(st.session_state.statut)
            elif st.session_state.statut.startswith(""):
                st.info(st.session_state.statut)
            else:
                st.warning(st.session_state.statut)

        # Rafraîchissement pendant le calcul
        if st.session_state.calcul_en_cours:
            time.sleep(1)
            st.rerun()

    # ── Panel métriques ──────────────────────
    with col_panel:
        st.subheader("📋 Dernière mesure")

        pos = st.session_state.r_position
        rtt = listener.last_rtt      if listener else None
        pbr = listener.last_pbr      if listener else None
        hyb = listener.last_hybride  if listener else None

        st.markdown(f"""
        <div class="card">
          <div class="card-label">Position de R</div>
          <div class="card-value">{pos:.3f} m</div>
        </div>
        <div class="card">
          <div class="card-label">RTT (filtré)</div>
          <div class="card-value">{"—" if rtt is None else f"{rtt:.3f} m"}</div>
        </div>
        <div class="card">
          <div class="card-label">PBR (filtré)</div>
          <div class="card-value">{"—" if pbr is None else f"{pbr:.3f} m"}</div>
        </div>
        <div class="card">
          <div class="card-label">Hybride IA</div>
          <div class="card-value">{"—" if hyb is None else f"{hyb:.3f} m"}</div>
        </div>
        """, unsafe_allow_html=True)

    # ── Tableau historique ───────────────────
    if st.session_state.historique:
        st.markdown("---")
        st.subheader("📊 Historique des mesures")
        import pandas as pd
        df = pd.DataFrame(st.session_state.historique[::-1])   # plus récent en haut
        st.dataframe(df, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.caption("🔬 PFE - Anas Djobbi | IRIT / LIPAH | BCS + IA pour Localisation Indoor")


if __name__ == "__main__":
    main()