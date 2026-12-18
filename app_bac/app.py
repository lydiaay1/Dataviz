import pandas as pd
import plotly.express as px
import streamlit as st
from pathlib import Path

st.set_page_config(page_title="Bac : taux brut ou valeur ajoutée ?", layout="wide")

# ---------- Style de la page ----------
# Palette violet / mauve / taupe
VIOLET, MAUVE, TAUPE, ROSE, GRIS = "#5b3f6b", "#b08fab", "#a68a74", "#c0796f", "#8a8a8a"
st.markdown("""
<style>
[data-testid="stSidebar"] {background-color: #5e4b68;}
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {color: white !important;}
.bandeau {background: linear-gradient(90deg, #5e4b68, #b08fab); padding: 28px 32px;
          border-radius: 14px; color: white; margin-bottom: 20px;}
.bandeau h1 {color: white; margin: 0; font-size: 2.1rem;}
.bandeau p {margin: 8px 0 0 0; font-size: 1.05rem; opacity: 0.9;}
[data-testid="stMetric"] {background: white; border-radius: 12px; padding: 14px 18px;
                          border-left: 6px solid #b08fab; box-shadow: 0 1px 4px rgba(0,0,0,0.06);}
.stTabs [data-baseweb="tab"] {font-size: 1.05rem; font-weight: 600;}
.encadre {background: white; border-radius: 12px; padding: 14px 18px; margin: 8px 0 18px 0;
          box-shadow: 0 1px 4px rgba(0,0,0,0.06);}
</style>
""", unsafe_allow_html=True)


def mise_en_forme(graph, hauteur=450):
    graph.update_layout(height=hauteur, paper_bgcolor="white", plot_bgcolor="white",
                        legend_title_text="", margin=dict(t=30, r=30))
    graph.update_xaxes(showgrid=False, linecolor="black")
    graph.update_yaxes(gridcolor="#eeeeee", zeroline=False)
    return graph


def encadre(texte):
    st.markdown(f'<div class="encadre">{texte}</div>', unsafe_allow_html=True)


# ---------- Données ----------
@st.cache_data
def charger_donnees():
    fichier = Path(__file__).parent / "ival.csv"
    tableau_csv = pd.read_csv(fichier, sep=";", encoding="utf-8-sig")
    tableau_csv["Lycée"] = tableau_csv["Etablissement"] + " (" + tableau_csv["Commune"] + ")"
    return tableau_csv

donnees = charger_donnees()

# Les 3 indicateurs : nom affiché -> (colonne du taux brut, colonne de la valeur ajoutée)
INDICATEURS = {
    "Taux de réussite au bac": ("Taux de réussite - Toutes séries",
                                "Valeur ajoutée du taux de réussite - Toutes séries"),
    "Taux de mentions": ("Taux de mentions - Toutes séries",
                         "Valeur ajoutée du taux de mentions - Toutes séries"),
    "Taux d'accès de la seconde au bac": ("Taux d'accès 2nde-bac",
                                          "Valeur ajoutée du taux d'acces 2nde-bac"),
}

# ---------- Filtres ----------
st.sidebar.title("Filtres")
annee = st.sidebar.selectbox("Année", sorted(donnees["Année"].unique(), reverse=True))
liste_departements = sorted(donnees["Département"].dropna().unique())
departement = st.sidebar.selectbox("Département", liste_departements,
                                   index=liste_departements.index("PARIS"))
indicateur = st.sidebar.radio("Indicateur", list(INDICATEURS))
col_taux, col_va = INDICATEURS[indicateur]
st.sidebar.markdown("---")
st.sidebar.caption("Source : Ministère de l'Éducation nationale, DEPP, "
                   "Indicateurs de valeur ajoutée des lycées (IVAL).")

lycees = donnees[(donnees["Année"] == annee) & (donnees["Département"] == departement)]
lycees = lycees.dropna(subset=[col_taux, col_va]).copy()
# Taux attendu = taux constaté - valeur ajoutée
lycees["Attendu"] = lycees[col_taux] - lycees[col_va]

# ---------- En-tête ----------
st.markdown(f"""
<div class="bandeau">
  <h1>Un lycée à 95 % de réussite est-il meilleur qu'un lycée à 85 % ?</h1>
  <p>{indicateur} · {departement.title()} · session {annee}</p>
</div>
""", unsafe_allow_html=True)

encadre("Le <b>taux brut</b> est le résultat constaté. La <b>valeur ajoutée</b> compare ce résultat "
        "au taux <b>attendu</b>, calculé selon le profil des élèves accueillis (âge, niveau scolaire "
        "en seconde, origine sociale). Une valeur ajoutée positive veut dire que le lycée fait "
        "mieux que prévu avec ses élèves.")

carte1, carte2, carte3 = st.columns(3)
carte1.metric("Lycées analysés", len(lycees))
carte2.metric(f"{indicateur} moyen", f"{lycees[col_taux].mean():.1f} %")
part_va_negative = (lycees[col_va] < 0).mean() * 100
carte3.metric("Lycées avec une valeur ajoutée négative", f"{part_va_negative:.0f} %")
st.write("")

onglet_lycees, onglet_comparer, onglet_departements, onglet_limites = st.tabs(
    ["Les lycées du département", "Comparer des lycées", "Comparer les départements", "Limites"])

# ---------- Onglet 1 : taux brut contre valeur ajoutée ----------
with onglet_lycees:
    st.subheader("Un bon taux brut ne veut pas dire une bonne valeur ajoutée")
    graph_nuage = px.scatter(
        lycees, x=col_taux, y=col_va, color="Secteur",
        color_discrete_map={"public": VIOLET, "privé sous contrat": TAUPE},
        hover_name="Etablissement", hover_data={"Attendu": True, "Secteur": False},
        labels={col_taux: f"{indicateur} constaté (%)", col_va: "Valeur ajoutée (points)"},
    )
    graph_nuage.add_hline(y=0, line_dash="dash", line_color=GRIS,
                          annotation_text="résultat égal à l'attendu", annotation_position="top left")
    graph_nuage.update_traces(marker=dict(size=11, opacity=0.75))
    st.plotly_chart(mise_en_forme(graph_nuage, 480), width="stretch")

    mediane = lycees[col_taux].median()
    bon_taux_mais_va_negative = lycees[(lycees[col_taux] >= mediane) & (lycees[col_va] < 0)]
    taux_faible_mais_va_positive = lycees[(lycees[col_taux] < mediane) & (lycees[col_va] > 0)]
    texte = (f"Chaque point est un lycée. Au-dessus de la ligne, le lycée fait mieux que ce qu'on "
             f"attendait de ses élèves. Le taux médian est de {mediane:.0f} %. "
             f"Nombre de lycées au-dessus de ce taux mais avec une valeur ajoutée négative : "
             f"<b>{len(bon_taux_mais_va_negative)}</b>. "
             f"Nombre de lycées en dessous mais avec une valeur ajoutée positive : "
             f"<b>{len(taux_faible_mais_va_positive)}</b>.")

    # Comparaison public / privé
    moyennes_secteur = lycees.groupby("Secteur")[[col_taux, col_va]].mean().round(1)
    if len(moyennes_secteur) == 2:
        taux_prive = moyennes_secteur.loc["privé sous contrat", col_taux]
        taux_public = moyennes_secteur.loc["public", col_taux]
        va_prive = moyennes_secteur.loc["privé sous contrat", col_va]
        va_public = moyennes_secteur.loc["public", col_va]
        texte += (f"<br><br>Les lycées privés ont un taux moyen de {taux_prive} % contre {taux_public} % "
                  f"pour le public, mais leur valeur ajoutée moyenne n'est que de {va_prive:+} points "
                  f"contre {va_public:+} : l'écart vient surtout du profil des élèves.")
    encadre(texte)

# ---------- Onglet 2 : comparer des lycées ----------
with onglet_comparer:
    # Par défaut : un lycée au-dessus de la médiane avec la plus faible valeur ajoutée
    # et un lycée sous la médiane avec la meilleure valeur ajoutée
    mediane = lycees[col_taux].median()
    exemple_bon_taux = lycees[lycees[col_taux] >= mediane].sort_values(col_va).head(1)
    exemple_bonne_va = lycees[lycees[col_taux] < mediane].sort_values(col_va, ascending=False).head(1)
    lycees_par_defaut = list(pd.concat([exemple_bon_taux, exemple_bonne_va])["Lycée"])
    choix_lycees = st.multiselect("Choisissez jusqu'à 5 lycées", sorted(lycees["Lycée"].unique()),
                                  default=lycees_par_defaut, max_selections=5)

    if choix_lycees:
        lycees_choisis = lycees[lycees["Lycée"].isin(choix_lycees)].sort_values(col_va)

        st.subheader(f"Valeur ajoutée en {annee}")
        graph_barres = px.bar(
            lycees_choisis, x=col_va, y="Etablissement", orientation="h", text=col_va,
            color=lycees_choisis[col_va] >= 0, color_discrete_map={True: VIOLET, False: ROSE},
            labels={col_va: "Valeur ajoutée (points)", "Etablissement": ""},
        )
        graph_barres.add_vline(x=0, line_color="black")
        graph_barres.update_traces(texttemplate="%{text:+.0f}", textposition="outside")
        graph_barres.update_layout(showlegend=False)
        hauteur = 130 + 60 * len(lycees_choisis)
        st.plotly_chart(mise_en_forme(graph_barres, hauteur), width="stretch")

        tableau_comparaison = lycees_choisis[["Etablissement", "Secteur", col_taux, "Attendu", col_va]]
        tableau_comparaison = tableau_comparaison.rename(columns={
            col_taux: "Constaté (%)", "Attendu": "Attendu (%)", col_va: "Valeur ajoutée (points)"})
        tableau_comparaison = tableau_comparaison.sort_values("Constaté (%)", ascending=False)
        st.dataframe(tableau_comparaison, hide_index=True, width="stretch")

        st.subheader("Évolution de la valeur ajoutée d'une année à l'autre")
        # On suit chaque lycée par son code UAI (le nom peut changer selon les années)
        noms_lycees = dict(zip(lycees_choisis["UAI"], lycees_choisis["Etablissement"]))
        historique = donnees[donnees["UAI"].isin(noms_lycees)].dropna(subset=[col_va])
        historique = historique.sort_values("Année")
        historique["Lycée choisi"] = historique["UAI"].map(noms_lycees)
        graph_evolution = px.line(
            historique, x="Année", y=col_va, color="Lycée choisi", markers=True,
            color_discrete_sequence=[VIOLET, TAUPE, MAUVE, ROSE, "#6f7d8c"],
            labels={col_va: "Valeur ajoutée (points)", "Année": ""},
        )
        graph_evolution.add_hline(y=0, line_dash="dash", line_color=GRIS)
        st.plotly_chart(mise_en_forme(graph_evolution, 420), width="stretch")
        encadre("Le classement par taux constaté et le classement par valeur ajoutée ne sont pas les mêmes. "
                "La courbe montre aussi qu'une seule année ne suffit pas : un lycée régulièrement "
                "au-dessus de 0 est plus convaincant qu'un lycée qui l'est une seule fois.")

# ---------- Onglet 3 : comparer les départements de la région ----------
with onglet_departements:
    region = donnees.loc[donnees["Département"] == departement, "Region"].iloc[0]
    st.subheader(f"Les départements de la région {region.title()} en {annee}")
    lycees_region = donnees[(donnees["Année"] == annee) & (donnees["Region"] == region)]
    lycees_region = lycees_region.dropna(subset=[col_taux, col_va])
    moyennes_dep = lycees_region.groupby("Département")[[col_taux, col_va]].mean().round(1)
    moyennes_dep = moyennes_dep.reset_index()
    moyennes_dep["Choisi"] = moyennes_dep["Département"] == departement
    graph_departements = px.scatter(
        moyennes_dep, x=col_taux, y=col_va, color="Choisi",
        text=moyennes_dep["Département"].str.title(),
        color_discrete_map={True: ROSE, False: VIOLET},
        labels={col_taux: f"{indicateur} moyen (%)", col_va: "Valeur ajoutée moyenne (points)"},
    )
    graph_departements.add_hline(y=0, line_dash="dash", line_color=GRIS)
    graph_departements.update_traces(marker=dict(size=14), textposition="top center")
    graph_departements.update_layout(showlegend=False)
    st.plotly_chart(mise_en_forme(graph_departements, 480), width="stretch")
    encadre("Chaque point est la moyenne des lycées d'un département (en rose, le département choisi). "
            "Un département avec un taux brut plus faible peut avoir une meilleure valeur ajoutée : "
            "ses lycées accueillent des élèves plus en difficulté et les font mieux réussir que prévu.")

# ---------- Onglet 4 : limites ----------
with onglet_limites:
    encadre(
        "• La valeur ajoutée n'est pas calculée pour les lycées de moins de 40 candidats : ils ne sont pas affichés.<br>"
        "• Les taux sont arrondis à l'unité : un écart de 1 ou 2 points n'est pas significatif.<br>"
        "• Une seule année peut varier beaucoup : il vaut mieux regarder l'évolution sur plusieurs sessions.<br>"
        "• La moyenne d'un département ne tient pas compte de la taille des lycées.<br>"
        "• Ces indicateurs ne mesurent pas tout ce que fait un lycée (options, ambiance, orientation)."
    )
