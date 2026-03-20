import json
import plotly
import plotly.graph_objects as go
from flask import Flask, render_template
from flask_caching import Cache
from data import get_all_stocks

app = Flask(__name__)

app.config["CACHE_TYPE"] = "SimpleCache"
app.config["CACHE_DEFAULT_TIMEOUT"] = 300
cache = Cache(app)


def build_figure(stock: dict) -> str:
    df = stock["history"]
    fig = go.Figure()

    fig.add_trace(
        go.Candlestick(
            x=df.index,
            open=df["Open"],
            high=df["High"],
            low=df["Low"],
            close=df["Close"],
            name="OHLC",
            increasing_line_color="#26a69a",
            decreasing_line_color="#ef5350",
        )
    )

    ma_styles = [
        ("MA20", "#f39c12", 1.5),
        ("MA50", "#3498db", 1.5),
        ("MA200", "#9b59b6", 2),
    ]

    for ma, color, width in ma_styles:
        if ma in df.columns:
            fig.add_trace(
                go.Scatter(
                    x=df.index,
                    y=df[ma],
                    mode="lines",
                    name=ma,
                    line=dict(color=color, width=width),
                )
            )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#1e1e2e",
        plot_bgcolor="#1e1e2e",
        margin=dict(l=10, r=10, t=30, b=10),
        height=420,
        xaxis_rangeslider_visible=False,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis=dict(gridcolor="#2e2e3e"),
        yaxis=dict(gridcolor="#2e2e3e"),
        title=dict(text=f"{stock.get('name', 'Ativo')} — 2025 até hoje", font=dict(size=14)),
    )

    return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)


@cache.cached(timeout=300, key_prefix="all_stocks")
def cached_all_stocks():
    return get_all_stocks()


@app.route("/")
def index():
    stocks = []
    charts = []
    errors = []

    try:
        stocks = cached_all_stocks()
        charts = [build_figure(s) for s in stocks]
    except Exception as e:
        msg = str(e)
        if "Too Many Requests" in msg or "Rate limited" in msg or "429" in msg:
            errors.append("Limite temporário da fonte de dados. Tente novamente em alguns minutos.")
        else:
            errors.append(f"Erro ao buscar dados: {msg}")

    return render_template("index.html", stocks=stocks, charts=charts, errors=errors)


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
