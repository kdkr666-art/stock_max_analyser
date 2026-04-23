import streamlit as st


def show_summary_cards(summary: dict):
    """
    Renders the 4 key metric cards: Max Profit, 6M Return, Best Day, Worst Day.
    """
    profit = summary.get("max_profit", 0)
    total_ret = summary.get("total_return_pct", 0)
    best = summary.get("best_day", 0)
    worst = summary.get("worst_day", 0)
    buy_price = summary.get("buy_price", 0)
    sell_price = summary.get("sell_price", 0)
    buy_date = summary.get("buy_date", "")
    sell_date = summary.get("sell_date", "")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric(
            label="💰 Max Profit (₹)",
            value=f"₹{profit:,.2f}",
            delta=f"Buy ₹{buy_price} → Sell ₹{sell_price}",
        )
    with c2:
        st.metric(
            label="📈 6-Month Return",
            value=f"{total_ret:+.2f}%",
            delta="vs 6 months ago",
        )
    with c3:
        st.metric(
            label="🟢 Best Single Day",
            value=f"₹{best:+.2f}",
        )
    with c4:
        st.metric(
            label="🔴 Worst Single Day",
            value=f"₹{worst:+.2f}",
        )

    # Buy / Sell date row
    if buy_date and sell_date:
        st.caption(
            f"📅 **Best Buy Date:** {str(buy_date)[:10]}  |  "
            f"📅 **Best Sell Date:** {str(sell_date)[:10]}"
        )