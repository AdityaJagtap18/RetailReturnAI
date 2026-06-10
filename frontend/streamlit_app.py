import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import date

API = "http://localhost:8000"

st.set_page_config(
    page_title="Retail Return AI",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Sidebar navigation ────────────────────────────────────────
st.sidebar.title("🛒 Retail Return AI")
page = st.sidebar.radio("Navigate", [
    "Dashboard",
    "Customer Details",
    "Submit Return",
    "AI Decision",
    "AI Guru Chat",
    "Analytics"
])

TIER_COLORS = {
    "PLATINUM": "#E5E4E2",
    "GOLD":     "#FFD700",
    "SILVER":   "#C0C0C0",
    "BRONZE":   "#CD7F32",
}

STATUS_COLORS = {
    "APPROVED":     "green",
    "DENIED":       "red",
    "PENDING":      "orange",
    "REQUEST_INFO": "blue",
}


def colored_badge(text, color):
    return f'<span style="background:{color};color:white;padding:3px 10px;border-radius:12px;font-weight:bold">{text}</span>'


def api_get(path):
    try:
        r = requests.get(f"{API}{path}", timeout=10)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"API error: {e}")
        return None


def api_post(path, payload):
    try:
        r = requests.post(f"{API}{path}", json=payload, timeout=30)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"API error: {e}")
        return None


# ════════════════════════════════════════════════════════════
# PAGE 1 — DASHBOARD
# ════════════════════════════════════════════════════════════
if page == "Dashboard":
    st.title("📊 Return Authorization Dashboard")

    stats = api_get("/stats")
    returns = api_get("/returns")

    if stats:
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Total Returns",   stats.get("total", 0))
        c2.metric("✅ Approved",      stats.get("approved", 0))
        c3.metric("❌ Denied",        stats.get("denied", 0))
        c4.metric("⏳ Pending",       stats.get("pending", 0))
        c5.metric("⚠️ Avg Risk",      f"{stats.get('avg_risk') or 0:.2%}")

    st.divider()

    if returns:
        df = pd.DataFrame(returns)

        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Returns by Status")
            fig = px.pie(df, names="status", color="status",
                         color_discrete_map=STATUS_COLORS, hole=0.4)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("Returns by Category")
            if "category" in df.columns:
                cat_counts = df["category"].value_counts().reset_index()
                cat_counts.columns = ["category", "count"]
                fig2 = px.bar(cat_counts, x="category", y="count",
                              color="category")
                st.plotly_chart(fig2, use_container_width=True)

        st.subheader("Recent Return Requests")
        display_cols = ["return_id", "customer_name", "product_name",
                        "category", "status", "risk_score", "item_condition"]
        display_cols = [c for c in display_cols if c in df.columns]
        st.dataframe(df[display_cols], use_container_width=True)


# ════════════════════════════════════════════════════════════
# PAGE 2 — CUSTOMER DETAILS
# ════════════════════════════════════════════════════════════
elif page == "Customer Details":
    st.title("👤 Customer Details")

    customer_id = st.number_input("Customer ID", min_value=1, value=1, step=1)
    if st.button("Load Customer"):
        customer = api_get(f"/customer/{customer_id}")
        history  = api_get(f"/customer/{customer_id}/history")

        if customer:
            c1, c2, c3 = st.columns(3)
            with c1:
                st.subheader(customer["name"])
                tier  = customer["loyalty_tier"]
                color = TIER_COLORS.get(tier, "#888")
                st.markdown(colored_badge(tier, color), unsafe_allow_html=True)
                st.write(f"📧 {customer['email']}")
                st.write(f"📞 {customer.get('phone', 'N/A')}")

            with c2:
                st.metric("Total Purchases", f"${customer['total_purchases']:,.2f}")
                st.metric("Return Count",    customer["return_count"])

            with c3:
                risk = customer["risk_score"]
                color = "red" if risk > 0.5 else "orange" if risk > 0.25 else "green"
                fig = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=risk,
                    title={"text": "Risk Score"},
                    gauge={
                        "axis": {"range": [0, 1]},
                        "bar":  {"color": color},
                        "steps": [
                            {"range": [0, 0.25], "color": "lightgreen"},
                            {"range": [0.25, 0.5], "color": "lightyellow"},
                            {"range": [0.5, 1],   "color": "lightcoral"},
                        ]
                    }
                ))
                fig.update_layout(height=200, margin=dict(t=40, b=0))
                st.plotly_chart(fig, use_container_width=True)

        if history:
            st.subheader("Return History")
            df = pd.DataFrame([r for r in history])
            display = ["return_id", "product_id", "status", "item_condition",
                       "risk_score", "return_requested_date"]
            display = [c for c in display if c in df.columns]
            st.dataframe(df[display], use_container_width=True)


# ════════════════════════════════════════════════════════════
# PAGE 3 — SUBMIT RETURN
# ════════════════════════════════════════════════════════════
elif page == "Submit Return":
    st.title("📦 Submit Return Request")

    with st.form("return_form"):
        c1, c2 = st.columns(2)
        with c1:
            customer_id   = st.number_input("Customer ID",  min_value=1, value=1)
            product_id    = st.number_input("Product ID",   min_value=1, value=1)
            reason_id     = st.number_input("Reason ID",    min_value=1, value=1)
        with c2:
            purchase_date = st.date_input("Purchase Date", value=date.today())
            item_condition = st.selectbox("Item Condition",
                                          ["NEW", "GOOD", "FAIR", "POOR"])

        submitted = st.form_submit_button("Submit Return Request", type="primary")

    if submitted:
        payload = {
            "customer_id":   customer_id,
            "product_id":    product_id,
            "reason_id":     reason_id,
            "purchase_date": str(purchase_date),
            "item_condition": item_condition
        }
        result = api_post("/returns", payload)
        if result:
            st.success(f"Return #{result['return_id']} submitted successfully!")
            st.json(result)

    with st.expander("Available Reason IDs"):
        st.markdown("""
| ID | Code | Description |
|----|------|-------------|
| 1 | DEFECTIVE | Product is defective |
| 2 | WRONG_ITEM | Received wrong item |
| 3 | NOT_AS_DESC | Not as described |
| 4 | SIZE_FIT | Wrong size/fit |
| 5 | CHANGED_MIND | Changed mind |
| 6 | DAMAGED_SHIP | Damaged in shipping |
| 7 | BETTER_PRICE | Found better price |
| 8 | GIFT_RETURN | Unwanted gift |
        """)


# ════════════════════════════════════════════════════════════
# PAGE 4 — AI DECISION
# ════════════════════════════════════════════════════════════
elif page == "AI Decision":
    st.title("🤖 AI Return Decision")

    return_id = st.number_input("Return Request ID", min_value=1, value=1, step=1)

    col1, col2 = st.columns([1, 3])
    with col1:
        run_ai = st.button("Generate AI Recommendation", type="primary")
    with col2:
        view_existing = st.button("View Existing Decision")

    if run_ai:
        with st.spinner("Analyzing return request with AI..."):
            result = api_post(f"/recommendation/{return_id}", {})

        if result:
            decision = result.get("decision", "UNKNOWN")
            color    = STATUS_COLORS.get(decision, "gray")

            st.markdown(f"### Decision: {colored_badge(decision, color)}",
                        unsafe_allow_html=True)
            st.divider()

            c1, c2 = st.columns(2)
            with c1:
                risk = result.get("risk_score", 0)
                fig = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=risk,
                    title={"text": "Risk Score"},
                    gauge={
                        "axis": {"range": [0, 1]},
                        "bar":  {"color": "red" if risk > 0.5 else "orange" if risk > 0.25 else "green"},
                        "steps": [
                            {"range": [0, 0.25], "color": "lightgreen"},
                            {"range": [0.25, 0.5], "color": "lightyellow"},
                            {"range": [0.5, 1],   "color": "lightcoral"},
                        ]
                    }
                ))
                fig.update_layout(height=250, margin=dict(t=40, b=0))
                st.plotly_chart(fig, use_container_width=True)

            with c2:
                conf = result.get("confidence_score", 0)
                st.metric("Confidence Score", f"{conf:.0%}")
                st.progress(conf)

            st.subheader("AI Explanation")
            st.info(result.get("explanation", ""))

            actions = result.get("next_actions", [])
            if actions:
                st.subheader("Recommended Next Actions")
                for action in actions:
                    st.markdown(f"- {action}")

    if view_existing:
        data = api_get(f"/returns/{return_id}")
        if data:
            st.json(data)


# ════════════════════════════════════════════════════════════
# PAGE 5 — AI GURU CHAT
# ════════════════════════════════════════════════════════════
elif page == "AI Guru Chat":
    st.title("💬 AI Guru — Return Intelligence Chatbot")
    st.caption("Ask me anything about return requests, policies, risk scores, or decisions.")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Context input in sidebar
    return_ctx = st.sidebar.number_input(
        "Return ID context (optional)", min_value=0, value=0, step=1)

    # Chat input
    if prompt := st.chat_input("Ask AI Guru..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("AI Guru is thinking..."):
                payload = {
                    "question":  prompt,
                    "return_id": return_ctx if return_ctx > 0 else None
                }
                result = api_post("/chat", payload)
                answer = result.get("answer", "Sorry, I could not process that.") if result else "API error"

            st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})

    if st.sidebar.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    st.sidebar.markdown("**Example questions:**")
    st.sidebar.markdown("""
- Why was return #3 denied?
- What is the risk level for customer 4?
- What policy applies to electronics returns?
- Has customer 6 had suspicious return patterns?
""")


# ════════════════════════════════════════════════════════════
# PAGE 6 — ANALYTICS
# ════════════════════════════════════════════════════════════
elif page == "Analytics":
    st.title("📈 Return Analytics")

    returns = api_get("/returns")
    if not returns:
        st.warning("No data available.")
        st.stop()

    df = pd.DataFrame(returns)

    # Convert dates
    if "return_requested_date" in df.columns:
        df["return_requested_date"] = pd.to_datetime(
            df["return_requested_date"], errors="coerce")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Returns Over Time")
        if "return_requested_date" in df.columns:
            trend = (df.dropna(subset=["return_requested_date"])
                       .groupby(df["return_requested_date"].dt.date)
                       .size()
                       .reset_index(name="count"))
            trend.columns = ["date", "count"]
            fig = px.line(trend, x="date", y="count", markers=True)
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("Risk Score Distribution")
        if "risk_score" in df.columns:
            scores = df["risk_score"].dropna()
            fig = px.histogram(scores, nbins=20, labels={"value": "Risk Score"})
            st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)

    with col3:
        st.subheader("Status by Category")
        if "category" in df.columns and "status" in df.columns:
            grp = df.groupby(["category", "status"]).size().reset_index(name="count")
            fig = px.bar(grp, x="category", y="count", color="status",
                         color_discrete_map=STATUS_COLORS, barmode="group")
            st.plotly_chart(fig, use_container_width=True)

    with col4:
        st.subheader("Returns by Condition")
        if "item_condition" in df.columns:
            cond = df["item_condition"].value_counts().reset_index()
            cond.columns = ["condition", "count"]
            fig = px.bar(cond, x="condition", y="count", color="condition")
            st.plotly_chart(fig, use_container_width=True)
