import pandas as pd
import numpy as np

from dash import Dash, dcc, html, Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px

DATASET_PATH = "data/dataset_analytique_final.csv"
CAMPAIGN_PATH = "data/campaign_performance.csv"

dataset = pd.read_csv(DATASET_PATH)
campaign = pd.read_csv(CAMPAIGN_PATH)

dataset["date"] = pd.to_datetime(dataset["date"], errors="coerce")

MIN_DATE = pd.Timestamp("2025-10-01")
MAX_DATE = pd.Timestamp("2025-10-31")


def safe_div(a, b):
    return a / b if b else np.nan


def fmt_pct(x):
    return "NA" if pd.isna(x) else f"{x*100:.2f}%"


def fmt_int(x):
    return "NA" if pd.isna(x) else f"{int(x)}"


def fmt_float(x):
    return "NA" if pd.isna(x) else f"{x:.2f}"


def kpi_card(label, value, highlight=False):
    cls = "kpi-card"
    if highlight:
        cls += " kpi-highlight"
    return html.Div(
        [
            html.Div(label, className="kpi-label"),
            html.Div(value, className="kpi-value"),
        ],
        className=cls
    )


def client_rate_by_segment(df, segment_col):
    tmp = df.groupby(segment_col).agg(
        leads=("lead_id", "count"),
        clients=("status", lambda s: int((s == "Client").sum()))
    ).reset_index()
    tmp["client_rate"] = tmp["clients"] / tmp["leads"]
    return tmp.sort_values("client_rate", ascending=False)


def top_channel(df):
    if df.empty:
        return "NA"
    return df["channel"].value_counts().idxmax()


def build_empty_fig(title):
    fig = px.bar(title=title)
    fig.update_layout(margin=dict(l=10, r=10, t=50, b=10))
    return fig


app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "NovaRetail Dashboard"
server = app.server

app.layout = dbc.Container(
    [
        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        [
                            html.H2("NovaRetail Dashboard", className="section-title"),
                            html.Div("Périmètre : Octobre 2025", className="small-note"),
                            html.Div("Auteur : Sofiane ABDELHAK", className="small-note"),
                        ],
                        className="panel"
                    ),
                    width=8
                ),
                dbc.Col(
                    html.Div(
                        [
                            html.Div("Sélection du jour", className="small-note"),
                            dcc.DatePickerSingle(
                                id="day-picker",
                                min_date_allowed=MIN_DATE.date(),
                                max_date_allowed=MAX_DATE.date(),
                                date=MIN_DATE.date(),
                                display_format="YYYY-MM-DD",
                            ),
                        ],
                        className="panel"
                    ),
                    width=4
                ),
            ],
            className="mt-3 g-3"
        ),

        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        [
                            html.Div(id="insight-bar", className="insight-bar"),
                        ],
                        className="panel"
                    ),
                    width=12
                )
            ],
            className="mt-3 g-3"
        ),

        dbc.Row(
            [
                dbc.Col(
                    html.Div(
                        [
                            dbc.Tabs(
                                [
                                    dbc.Tab(
                                        label="Vue Mois",
                                        tab_id="tab-month",
                                        children=[
                                            html.Div(
                                                [
                                                    dbc.Row(
                                                        [
                                                            dbc.Col(html.Div(id="kpi-month-1"), width=4),
                                                            dbc.Col(html.Div(id="kpi-month-2"), width=4),
                                                            dbc.Col(html.Div(id="kpi-month-3"), width=4),
                                                        ],
                                                        className="g-2"
                                                    ),
                                                    dbc.Row(
                                                        [
                                                            dbc.Col(html.Div(id="kpi-month-4"), width=4),
                                                            dbc.Col(html.Div(id="kpi-month-5"), width=4),
                                                            dbc.Col(html.Div(id="kpi-month-6"), width=4),
                                                        ],
                                                        className="g-2 mt-1"
                                                    ),

                                                    html.Hr(),

                                                    html.H5("Performance marketing", className="section-subtitle"),
                                                    dbc.Row(
                                                        [
                                                            dbc.Col(dcc.Graph(id="fig-ctr"), width=4),
                                                            dbc.Col(dcc.Graph(id="fig-conv"), width=4),
                                                            dbc.Col(dcc.Graph(id="fig-cpl"), width=4),
                                                        ],
                                                        className="g-2"
                                                    ),

                                                    html.Hr(),

                                                    dbc.Row(
                                                        [
                                                            dbc.Col(
                                                                html.Div(
                                                                    [
                                                                        html.H5("Segmentation", className="section-subtitle"),
                                                                        dcc.Dropdown(
                                                                            id="seg-switch",
                                                                            options=[
                                                                                {"label": "Région", "value": "region"},
                                                                                {"label": "Secteur", "value": "sector"},
                                                                                {"label": "Taille d'entreprise", "value": "company_size"},
                                                                            ],
                                                                            value="region",
                                                                            clearable=False
                                                                        ),
                                                                    ],
                                                                    className="panel-inner"
                                                                ),
                                                                width=4
                                                            ),
                                                            dbc.Col(
                                                                dcc.Graph(id="fig-seg"),
                                                                width=8
                                                            ),
                                                        ],
                                                        className="g-2"
                                                    ),
                                                ],
                                                className="tab-content-wrap"
                                            )
                                        ]
                                    ),

                                    dbc.Tab(
                                        label="Vue Jour",
                                        tab_id="tab-day",
                                        children=[
                                            html.Div(
                                                [
                                                    html.Div(id="day-title", className="small-note"),

                                                    dbc.Row(
                                                        [
                                                            dbc.Col(html.Div(id="kpi-day-1"), width=4),
                                                            dbc.Col(html.Div(id="kpi-day-2"), width=4),
                                                            dbc.Col(html.Div(id="kpi-day-3"), width=4),
                                                        ],
                                                        className="g-2 mt-2"
                                                    ),
                                                    dbc.Row(
                                                        [
                                                            dbc.Col(html.Div(id="kpi-day-4"), width=4),
                                                            dbc.Col(html.Div(id="kpi-day-5"), width=4),
                                                            dbc.Col(html.Div(id="kpi-day-6"), width=4),
                                                        ],
                                                        className="g-2 mt-1"
                                                    ),

                                                    html.Hr(),

                                                    dbc.Row(
                                                        [
                                                            dbc.Col(dcc.Graph(id="fig-day-funnel"), width=6),
                                                            dbc.Col(dcc.Graph(id="fig-day-channel"), width=6),
                                                        ],
                                                        className="g-2"
                                                    ),
                                                    dbc.Row(
                                                        [
                                                            dbc.Col(dcc.Graph(id="fig-day-sector"), width=12),
                                                        ],
                                                        className="g-2"
                                                    ),

                                                    html.Hr(),

                                                    html.Div(
                                                        [
                                                            html.H5("Actions suggérées", className="section-subtitle"),
                                                            html.Ul(id="day-actions", className="action-list"),
                                                        ],
                                                        className="panel-inner"
                                                    )
                                                ],
                                                className="tab-content-wrap"
                                            )
                                        ]
                                    )
                                ],
                                id="tabs",
                                active_tab="tab-month"
                            )
                        ],
                        className="panel"
                    ),
                    width=12
                )
            ],
            className="mt-3 g-3"
        ),

        html.Div(
            "Note : Les KPI marketing sont disponibles au niveau mensuel. La vue Jour est basée sur les leads datés.",
            className="small-note mt-3"
        ),
    ],
    fluid=True
)


@app.callback(
    Output("insight-bar", "children"),
    Input("day-picker", "date"),
)
def update_insight_bar(selected_day):
    total_leads = dataset["lead_id"].nunique()
    total_clients = int((dataset["status"] == "Client").sum())
    month_client_rate = safe_div(total_clients, total_leads)

    best_cpl_row = campaign.loc[campaign["CPL"].idxmin()]
    worst_cpl_row = campaign.loc[campaign["CPL"].idxmax()]

    d = pd.to_datetime(selected_day)
    day_df = dataset[dataset["date"] == d]

    day_leads = day_df["lead_id"].nunique()
    day_clients = int((day_df["status"] == "Client").sum())
    day_rate = safe_div(day_clients, day_leads)

    left = f"Mois : meilleur coût {best_cpl_row['channel']} (CPL {best_cpl_row['CPL']:.2f}), plus coûteux {worst_cpl_row['channel']} (CPL {worst_cpl_row['CPL']:.2f})."
    right = f"Jour {d.strftime('%Y-%m-%d')} : leads {day_leads}, taux client {fmt_pct(day_rate)} vs {fmt_pct(month_client_rate)} sur le mois."

    return html.Div(
        [
            html.Div(left, className="insight-item"),
            html.Div(right, className="insight-item"),
        ],
        className="insight-wrap"
    )


@app.callback(
    Output("kpi-month-1", "children"),
    Output("kpi-month-2", "children"),
    Output("kpi-month-3", "children"),
    Output("kpi-month-4", "children"),
    Output("kpi-month-5", "children"),
    Output("kpi-month-6", "children"),
    Output("fig-ctr", "figure"),
    Output("fig-conv", "figure"),
    Output("fig-cpl", "figure"),
    Output("fig-seg", "figure"),
    Input("seg-switch", "value"),
)
def update_month_view(seg_value):
    total_leads = dataset["lead_id"].nunique()
    total_clients = int((dataset["status"] == "Client").sum())
    client_rate = safe_div(total_clients, total_leads)

    total_impr = campaign["impressions"].sum()
    total_clicks = campaign["clicks"].sum()
    total_conv = campaign["conversions"].sum()
    total_cost = campaign["cost"].sum()

    ctr = safe_div(total_clicks, total_impr)
    conv_rate = safe_div(total_conv, total_clicks)
    cost_per_conv = safe_div(total_cost, total_conv)

    k1 = kpi_card("Clients", fmt_int(total_clients), highlight=True)
    k2 = kpi_card("Taux client", fmt_pct(client_rate), highlight=True)
    k3 = kpi_card("Coût par conversion", fmt_float(cost_per_conv), highlight=True)

    k4 = kpi_card("Leads", fmt_int(total_leads))
    k5 = kpi_card("CTR", fmt_pct(ctr))
    k6 = kpi_card("Taux de conversion", fmt_pct(conv_rate))

    fig_ctr = px.bar(
        campaign.sort_values("CTR", ascending=False),
        x="channel", y="CTR",
        title="CTR par canal"
    )
    fig_ctr.update_layout(yaxis_tickformat=".0%", margin=dict(l=10, r=10, t=50, b=10))

    fig_conv = px.bar(
        campaign.sort_values("conversion_rate", ascending=False),
        x="channel", y="conversion_rate",
        title="Taux de conversion par canal"
    )
    fig_conv.update_layout(yaxis_tickformat=".0%", margin=dict(l=10, r=10, t=50, b=10))

    fig_cpl = px.bar(
        campaign.sort_values("CPL", ascending=True),
        x="channel", y="CPL",
        title="Coût par conversion par canal"
    )
    fig_cpl.update_layout(margin=dict(l=10, r=10, t=50, b=10))

    if seg_value == "region":
        seg = client_rate_by_segment(dataset, "region").head(8)
        fig_seg = px.bar(
            seg.sort_values("client_rate", ascending=True),
            x="client_rate", y="region", orientation="h",
            title="Taux client par région"
        )
        fig_seg.update_layout(xaxis_tickformat=".0%", margin=dict(l=10, r=10, t=50, b=10))
    elif seg_value == "sector":
        seg = client_rate_by_segment(dataset, "sector").head(6)
        fig_seg = px.bar(
            seg.sort_values("client_rate", ascending=True),
            x="client_rate", y="sector", orientation="h",
            title="Taux client par secteur"
        )
        fig_seg.update_layout(xaxis_tickformat=".0%", margin=dict(l=10, r=10, t=50, b=10))
    else:
        seg = client_rate_by_segment(dataset, "company_size")
        order_size = ["1-10", "10-50", "50-100", "100-500"]
        if set(order_size).issubset(set(seg["company_size"].astype(str).unique())):
            seg["company_size"] = pd.Categorical(seg["company_size"], categories=order_size, ordered=True)
            seg = seg.sort_values("company_size")
        fig_seg = px.bar(
            seg,
            x="company_size", y="client_rate",
            title="Taux client par taille d'entreprise"
        )
        fig_seg.update_layout(yaxis_tickformat=".0%", margin=dict(l=10, r=10, t=50, b=10))

    return k1, k2, k3, k4, k5, k6, fig_ctr, fig_conv, fig_cpl, fig_seg


@app.callback(
    Output("day-title", "children"),
    Output("kpi-day-1", "children"),
    Output("kpi-day-2", "children"),
    Output("kpi-day-3", "children"),
    Output("kpi-day-4", "children"),
    Output("kpi-day-5", "children"),
    Output("kpi-day-6", "children"),
    Output("fig-day-funnel", "figure"),
    Output("fig-day-channel", "figure"),
    Output("fig-day-sector", "figure"),
    Output("day-actions", "children"),
    Input("day-picker", "date"),
)
def update_day_view(selected_day):
    d = pd.to_datetime(selected_day)
    day_df = dataset[dataset["date"] == d].copy()

    title = f"Jour sélectionné : {d.strftime('%Y-%m-%d')}"

    if day_df.empty:
        k1 = kpi_card("Leads", "0", highlight=True)
        k2 = kpi_card("Clients", "0", highlight=True)
        k3 = kpi_card("Observations", "0", highlight=True)

        k4 = kpi_card("Taux client", "NA")
        k5 = kpi_card("MQL", "0")
        k6 = kpi_card("SQL", "0")

        actions = [
            html.Li("Aucune donnée pour ce jour, choisir une autre date.")
        ]

        empty1 = build_empty_fig("Aucune donnée pour ce jour")
        return title, k1, k2, k3, k4, k5, k6, empty1, empty1, empty1, actions

    leads = day_df["lead_id"].nunique()
    clients = int((day_df["status"] == "Client").sum())
    obs = int(day_df.shape[0])
    rate = safe_div(clients, leads)

    mql = int((day_df["status"] == "MQL").sum())
    sql = int((day_df["status"] == "SQL").sum())

    dominant = top_channel(day_df)

    k1 = kpi_card("Leads", f"{leads}", highlight=True)
    k2 = kpi_card("Clients", f"{clients}", highlight=True)
    k3 = kpi_card("Observations", f"{obs}", highlight=True)

    k4 = kpi_card("Taux client", fmt_pct(rate))
    k5 = kpi_card("MQL", f"{mql}")
    k6 = kpi_card("SQL", f"{sql}")

    funnel = day_df["status"].value_counts().reindex(["MQL", "SQL", "Client"]).fillna(0).reset_index()
    funnel.columns = ["status", "count"]
    fig_funnel = px.bar(funnel, x="status", y="count", title="Funnel du jour")
    fig_funnel.update_layout(margin=dict(l=10, r=10, t=50, b=10))

    ch = day_df["channel"].value_counts().reset_index()
    ch.columns = ["channel", "leads"]
    fig_ch = px.bar(ch, x="channel", y="leads", title="Leads par canal")
    fig_ch.update_layout(margin=dict(l=10, r=10, t=50, b=10))

    seg = client_rate_by_segment(day_df, "sector").head(5)
    fig_seg = px.bar(
        seg.sort_values("client_rate", ascending=True),
        x="client_rate", y="sector", orientation="h",
        title="Taux client par secteur"
    )
    fig_seg.update_layout(xaxis_tickformat=".0%", margin=dict(l=10, r=10, t=50, b=10))

    month_leads = dataset["lead_id"].nunique()
    month_clients = int((dataset["status"] == "Client").sum())
    month_rate = safe_div(month_clients, month_leads)

    top_sector_name = seg.iloc[0]["sector"] if not seg.empty else "NA"

    actions = [
        html.Li(f"Canal dominant : {dominant}. Prioriser le traitement des leads de ce canal."),
        html.Li(f"Taux client du jour : {fmt_pct(rate)} vs {fmt_pct(month_rate)} sur le mois. Interpréter avec n={leads} leads."),
        html.Li(f"Segment à prioriser : {top_sector_name} selon le taux client observé.")
    ]

    return title, k1, k2, k3, k4, k5, k6, fig_funnel, fig_ch, fig_seg, actions


if __name__ == "__main__":
    app.run_server(debug=True)
