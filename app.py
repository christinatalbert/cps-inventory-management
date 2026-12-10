from zoneinfo import ZoneInfo

import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
from datetime import datetime, date, time
from contextlib import closing
from html import escape
from database import get_connection, initialize_database

st.set_page_config(
    page_title="CAU | Resource Management",
    page_icon="🎓",
    layout="wide"
)

initialize_database()


# DATABASE FUNCTIONS

def query(sql, params=()):
    with closing(get_connection()) as conn:
        return pd.read_sql_query(sql, conn, params=params)


def execute(sql, params=()):
    with closing(get_connection()) as conn:
        with conn:
            conn.execute(sql, params)


def scalar(sql, params=()):
    return query(sql, params).iloc[0, 0]


def identify(conn, card):
    user = conn.execute(
        "SELECT * FROM users WHERE card_id = ?",
        (card.strip().upper(),)
    ).fetchone()

    if not user:
        raise ValueError("Invalid or unknown card ID.")

    return user


def transaction(action, card, asset):
    with closing(get_connection()) as conn:
        with conn:
            conn.execute("BEGIN IMMEDIATE")
            user = identify(conn, card)

            equipment = conn.execute(
                "SELECT * FROM equipment WHERE asset_tag = ?",
                (asset,)
            ).fetchone()

            if not equipment:
                raise ValueError("Equipment not found.")

            eid = equipment["equipment_id"]
            uid = user["user_id"]

            if action == "Checkout":

                if equipment["status"] != "Available":
                    raise ValueError("Equipment is unavailable.")

                conn.execute("""
                    INSERT INTO checkouts
                    (user_id, equipment_id)
                    VALUES (?, ?)
                """, (uid, eid))

                conn.execute("""
                    UPDATE equipment SET status = 'Checked Out'
                    WHERE equipment_id = ?
                """, (eid,))

            else:

                active = conn.execute("""
                    SELECT checkout_id FROM checkouts
                    WHERE equipment_id = ?
                    AND user_id = ?
                    AND return_date IS NULL
                """, (eid, uid)).fetchone()

                if not active:
                    raise ValueError(
                        "No matching active checkout."
                    )

                conn.execute("""
                    UPDATE checkouts
                    SET return_date = CURRENT_TIMESTAMP
                    WHERE checkout_id = ?
                """, (active["checkout_id"],))

                conn.execute("""
                    UPDATE equipment SET status = 'Available'
                    WHERE equipment_id = ?
                """, (eid,))


# USER WORKSPACE

users = query("SELECT * FROM users ORDER BY user_id")

user_options = {
    int(r.user_id): f"{r.name} | {r.card_id}"
    for r in users.itertuples()
}

st.sidebar.markdown("### 🎓 CAU Resource Center")
st.sidebar.caption("CPS DEPARTMENT")

uid = st.sidebar.selectbox(
    "Personal workspace",
    list(user_options),
    format_func=lambda x: user_options[x]
)

user = users[users.user_id == uid].iloc[0]

execute("""
    INSERT OR IGNORE INTO preferences (user_id)
    VALUES (?)
""", (uid,))

prefs = query(
    "SELECT * FROM preferences WHERE user_id = ?",
    (uid,)
).iloc[0]

accent = prefs.accent_color

palette = {
    "Champagne": "#B29A72",
    "Slate Blue": "#52789D",
    "Sage Green": "#648574",
    "Lavender": "#8C7AA9",
    "Charcoal": "#343A40",
    "Crimson": "#A6192E"
}

if accent not in palette.values():
    accent = "#B29A72"


# VISUAL DESIGN

st.markdown(f"""
<style>

.stApp {{
    background: #F4F5F7;
}}

.block-container {{
    padding-top: 2rem;
    max-width: 1500px;
}}

.brand-header {{
    background: linear-gradient(
        120deg, #A6192E, #731326
    );
    color: white;
    padding: 30px;
    border-radius: 18px;
    margin-bottom: 24px;
}}

.brand-header h1 {{
    color: white;
    font-size: 32px;
    margin: 0;
}}

.brand-header p {{
    color: #F8DDE2;
    letter-spacing: 2px;
    font-size: 12px;
}}

.kpi {{
    background: white;
    border: 1px solid #E7E8EB;
    border-top: 5px solid {accent};
    padding: 22px;
    border-radius: 15px;
    box-shadow: 0 4px 14px #00000008;
    min-height: 150px;
}}

.kpi-label {{
    color: #69717D;
    font-size: 14px;
}}

.kpi-value {{
    color: #20242C;
    font-size: 42px;
    font-weight: 750;
    line-height: 1.4;
}}

.kpi-note {{
    color: #858B94;
    font-size: 12px;
}}

[data-testid="stSidebar"] {{
    background: #20242C;
}}

[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p {{
    color: #FFFFFF;
}}

.stButton > button {{
    border-radius: 9px;
    border-color: {accent};
}}

.stButton > button:hover {{
    background: {accent};
    color: white;
}}

[data-testid="stVerticalBlockBorderWrapper"] {{
    background: white;
    border-radius: 15px;
}}

</style>
""", unsafe_allow_html=True)


def metric(label, value, note):
    st.markdown(f"""
        <div class="kpi">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-note">{note}</div>
        </div>
    """, unsafe_allow_html=True)


# NAVIGATION

pages = [
    "Overview",
    "Resource Catalog",
    "Equipment Transactions",
    "Office Supplies",
    "Card Identification",
    "My Resources",
    "My Calendar",
    "Notifications",
    "Department Announcements",
    "Help & Support",
    "Analytics & Reports",
    "Settings & Preferences"
]

if "page" not in st.session_state:
    st.session_state.page = "Overview"

page = st.sidebar.radio(
    "NAVIGATION",
    pages,
    key="page"
)

st.sidebar.divider()
st.sidebar.write(user["name"])
st.sidebar.caption(user["role"])
st.sidebar.caption("Version 1.0 | Demonstration")


def navigate(destination):
    st.session_state.page = destination


st.markdown("""
<div class="brand-header">
    <p>CLARK ATLANTA UNIVERSITY · CPS DEPARTMENT</p>
    <h1>Resource and Inventory Management</h1>
    <p>DISCOVER · SCHEDULE · MANAGE · CONNECT</p>
</div>
""", unsafe_allow_html=True)


# NOTIFICATION DATA

def availability_alerts():
    return query("""
        SELECT e.name, e.asset_tag
        FROM watchlist w
        JOIN equipment e
        ON w.equipment_id = e.equipment_id
        WHERE w.user_id = ?
        AND e.status = 'Available'
    """, (uid,))


def upcoming_events():
    return query("""
        SELECT * FROM calendar_events
        WHERE user_id = ?
        AND (
            event_date >= ?
            OR recurrence != 'None'
        )
        ORDER BY event_date, event_time
    """, (uid, datetime.now(ZoneInfo("America/New_York")).date().isoformat()))


alerts = availability_alerts()
events = upcoming_events()

low_stock = query("""
    SELECT name, quantity FROM supplies
    WHERE quantity <= 10
""")


# OVERVIEW

if page == "Overview":

    st.caption(datetime.now(ZoneInfo("America/New_York")).strftime("%A, %B %d, %Y"))
    st.title(f"Welcome, {user['name'].split()[0]}.")
    st.write(
        "Discover campus resources and manage your "
        "personal workspace."
    )

    total = scalar("SELECT COUNT(*) FROM equipment")

    available = scalar("""
        SELECT COUNT(*) FROM equipment
        WHERE status = 'Available'
    """)

    active = scalar("""
        SELECT COUNT(*) FROM checkouts
        WHERE return_date IS NULL
    """)

    stock = scalar("SELECT SUM(quantity) FROM supplies")

    cols = st.columns(4)

    with cols[0]:
        metric("Total Equipment", total, "Department assets")

    with cols[1]:
        metric("Available Now", available, "Ready for checkout")

    with cols[2]:
        metric("Active Checkouts", active, "Currently in use")

    with cols[3]:
        metric("Supply Inventory", f"{stock:,}", "Units in stock")


    st.subheader("My Resource Activity")
    st.caption("Your personal workspace at a glance")

    personal_checkouts = scalar("""
        SELECT COUNT(*) FROM checkouts
        WHERE user_id = ?
        AND return_date IS NULL
    """, (uid,))

    personal_favorites = scalar("""
        SELECT COUNT(*) FROM favorites
        WHERE user_id = ?
    """, (uid,))

    personal_events = scalar("""
        SELECT COUNT(*) FROM calendar_events
        WHERE user_id = ?
    """, (uid,))

    p1, p2, p3 = st.columns(3)

    with p1:
        metric("Active Checkouts", personal_checkouts,
               "Resources currently borrowed")

    with p2:
        metric("Saved Resources", personal_favorites,
               "Your personal favorites")

    with p3:
        metric("Saved Events", personal_events,
               "Your calendar activities")

    st.subheader("Quick actions")

    cols = st.columns(4)

    actions = [
        ("🔍 Find resources", "Resource Catalog"),
        ("🪪 Scan card", "Card Identification"),
        ("📅 Schedule", "My Calendar"),
        ("💬 Get support", "Help & Support")
    ]

    for col, (label, destination) in zip(cols, actions):
        col.button(
            label,
            on_click=navigate,
            args=(destination,),
            use_container_width=True
        )

    if prefs.show_notifications:

        st.subheader(f"Your notifications ({len(alerts) + len(events) + len(low_stock)})")

        if not alerts.empty:
            for r in alerts.itertuples():
                st.success(
                    f"{r.name} ({r.asset_tag}) is now available."
                )

        if not events.empty:
            st.info(
                f"You have {len(events)} upcoming or recurring "
                "calendar events."
            )

        if not low_stock.empty:
            st.warning(
                f"{len(low_stock)} supply types need restocking."
            )

        if alerts.empty and events.empty and low_stock.empty:
            st.info("You're all caught up!")

    if prefs.show_charts:

        left, right = st.columns(2)

        with left:
            with st.container(border=True):
                st.subheader("Resource availability")

                status = query("""
                    SELECT status, COUNT(*) AS total
                    FROM equipment GROUP BY status
                """)

                fig = px.pie(
                    status,
                    names="status",
                    values="total",
                    hole=0.72,
                    color_discrete_sequence=[
                        accent, "#DCE0E5"
                    ]
                )

                fig.update_layout(
                    height=300,
                    margin=dict(t=10, b=10, l=10, r=10)
                )

                fig.add_annotation(
                    text=f"{available / max(total, 1):.0%}",
                    showarrow=False,
                    font_size=26
                )

                st.plotly_chart(
                    fig, use_container_width=True
                )

        with right:
            with st.container(border=True):
                st.subheader("Equipment by category")

                categories = query("""
                    SELECT category, COUNT(*) AS total
                    FROM equipment GROUP BY category
                """)

                fig = px.bar(
                    categories,
                    x="total",
                    y="category",
                    orientation="h",
                    color_discrete_sequence=[accent]
                )

                fig.update_layout(
                    height=300,
                    xaxis_title=None,
                    yaxis_title=None,
                    margin=dict(t=10, b=10, l=10, r=10)
                )

                st.plotly_chart(
                    fig, use_container_width=True
                )

    if prefs.show_calendar:
        st.subheader("Upcoming schedule")

        if events.empty:
            st.caption("No scheduled events yet.")
        else:
            st.dataframe(
                events[
                    ["title", "event_date",
                     "event_time", "recurrence"]
                ].head(5),
                hide_index=True,
                use_container_width=True
            )

    if prefs.show_activity:
        st.subheader("Weekly resource activity")

        activity = query("""
            SELECT DATE(checkout_date) AS day,
                   COUNT(*) AS checkouts
            FROM checkouts
            WHERE checkout_date >= DATE('now', '-7 days')
            GROUP BY DATE(checkout_date)
            ORDER BY day
        """)

        fig = px.bar(
            activity,
            x="day",
            y="checkouts",
            color_discrete_sequence=[accent]
        )

        fig.update_layout(
            height=280,
            xaxis_title=None,
            yaxis_title="Checkouts"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Department announcements")

    announcements = query("""
        SELECT * FROM announcements
        ORDER BY announcement_id DESC LIMIT 2
    """)

    for r in announcements.itertuples():
        with st.container(border=True):
            st.caption(r.category.upper())
            st.markdown(f"**{r.title}**")
            st.write(r.message)


# RESOURCE CATALOG

elif page == "Resource Catalog":

    st.title("Resource Catalog")
    st.caption("Find the resources you need.")

    left, middle, right = st.columns(3)

    search = left.text_input("Search resources")

    categories = ["All"] + query("""
        SELECT DISTINCT category FROM equipment
        ORDER BY category
    """)["category"].tolist()

    category = middle.selectbox("Category", categories)

    status = right.selectbox(
        "Availability",
        ["All", "Available", "Checked Out"]
    )

    sql = """
        SELECT * FROM equipment
        WHERE (name LIKE ? OR asset_tag LIKE ?)
    """

    params = [f"%{search}%", f"%{search}%"]

    if category != "All":
        sql += " AND category = ?"
        params.append(category)

    if status != "All":
        sql += " AND status = ?"
        params.append(status)

    sql += " ORDER BY name, asset_tag"

    resources = query(sql, params)

    st.write(f"{len(resources)} matching resources")

    view = st.radio(
        "Display",
        ["Grid", "Table"],
        horizontal=True
    )

    icons = {
        "Laptops": "💻",
        "Computers": "🖥️",
        "Monitors": "🖥️",
        "Chargers": "🔌",
        "Accessories": "⌨️",
        "Presentation": "📽️"
    }

    if view == "Table":
        st.dataframe(
            resources,
            hide_index=True,
            use_container_width=True
        )

    elif not resources.empty:

        page_number = st.number_input(
            "Page",
            min_value=1,
            max_value=max(1, (len(resources) + 8) // 9),
            step=1
        )

        subset = resources.iloc[
            (page_number - 1) * 9:page_number * 9
        ]

        cols = st.columns(3)

        for i, r in enumerate(subset.itertuples()):

            with cols[i % 3]:
                with st.container(border=True):

                    st.markdown(
                        f"## {icons.get(r.category, '📦')}"
                    )

                    st.caption(r.category.upper())
                    st.markdown(f"**{r.name}**")
                    st.caption(r.asset_tag)
                    st.write(r.location)

                    if r.status == "Available":
                        st.success("Available")
                    else:
                        st.warning("Checked Out")

                    if st.button(
                        "View details",
                        key=f"view_{r.equipment_id}"
                    ):
                        execute("""
                            INSERT INTO recent_views
                            (user_id, equipment_id)
                            VALUES (?, ?)
                            ON CONFLICT(user_id, equipment_id)
                            DO UPDATE SET
                            viewed_at = CURRENT_TIMESTAMP
                        """, (uid, r.equipment_id))

                        st.session_state.selected_asset = (
                            r.equipment_id
                        )

    if "selected_asset" in st.session_state:

        detail = query("""
            SELECT * FROM equipment
            WHERE equipment_id = ?
        """, (st.session_state.selected_asset,))

        if not detail.empty:

            r = detail.iloc[0]
            eid = int(r.equipment_id)

            st.divider()
            st.subheader(r["name"])
            st.write(f"Asset: {r.asset_tag}")
            st.write(f"Location: {r.location}")
            st.write(f"Status: {r.status}")

            c1, c2 = st.columns(2)

            if c1.button("♡ Save to favorites"):
                execute("""
                    INSERT OR IGNORE INTO favorites
                    (user_id, equipment_id)
                    VALUES (?, ?)
                """, (uid, eid))
                st.success("Resource saved.")

            if c2.button("🔔 Watch availability"):
                execute("""
                    INSERT OR IGNORE INTO watchlist
                    (user_id, equipment_id)
                    VALUES (?, ?)
                """, (uid, eid))
                st.success("Added to your watchlist.")

            st.subheader("Alternative recommendations")

            alternatives = query("""
                SELECT name, asset_tag, location
                FROM equipment
                WHERE category = ?
                AND status = 'Available'
                AND equipment_id != ?
                LIMIT 5
            """, (r.category, eid))

            st.dataframe(
                alternatives,
                hide_index=True,
                use_container_width=True
            )


# EQUIPMENT TRANSACTIONS

elif page == "Equipment Transactions":

    st.title("Equipment Transactions")

    assets = query("""
        SELECT asset_tag, name FROM equipment
        ORDER BY asset_tag
    """)

    options = dict(zip(assets.asset_tag, assets.name))

    with st.form("transaction_form"):

        action = st.radio(
            "Transaction type",
            ["Checkout", "Return"],
            horizontal=True
        )

        card = st.text_input(
            "Card ID",
            placeholder="CARD001"
        )

        asset = st.selectbox(
            "Equipment",
            list(options),
            format_func=lambda x: f"{x} | {options[x]}"
        )

        submitted = st.form_submit_button(
            "Confirm transaction"
        )

    if submitted:
        try:
            transaction(action, card, asset)
            st.success(f"{action} completed successfully.")
        except (ValueError, sqlite3.Error) as e:
            st.error(str(e))

    st.subheader("Active checkouts")

    st.dataframe(
        query("""
            SELECT u.name AS borrower,
                   e.name AS equipment,
                   e.asset_tag,
                   c.checkout_date
            FROM checkouts c
            JOIN users u ON c.user_id = u.user_id
            JOIN equipment e
            ON c.equipment_id = e.equipment_id
            WHERE c.return_date IS NULL
            ORDER BY c.checkout_date DESC
        """),
        hide_index=True,
        use_container_width=True
    )


# OFFICE SUPPLIES

elif page == "Office Supplies":

    st.title("Office Supplies")

    supplies = query(
        "SELECT * FROM supplies ORDER BY name"
    )

    options = {
        int(r.supply_id): r.name
        for r in supplies.itertuples()
    }

    with st.form("distribution"):

        card = st.text_input("Recipient card ID")

        sid = st.selectbox(
            "Supply",
            list(options),
            format_func=lambda x: options[x]
        )

        quantity = st.number_input(
            "Quantity", min_value=1, step=1
        )

        submitted = st.form_submit_button(
            "Distribute supplies"
        )

    if submitted:
        try:
            with closing(get_connection()) as conn:
                with conn:
                    conn.execute("BEGIN IMMEDIATE")
                    recipient = identify(conn, card)

                    result = conn.execute("""
                        UPDATE supplies
                        SET quantity = quantity - ?
                        WHERE supply_id = ?
                        AND quantity >= ?
                    """, (quantity, sid, quantity))

                    if result.rowcount != 1:
                        raise ValueError(
                            "Insufficient supply inventory."
                        )

                    conn.execute("""
                        INSERT INTO distributions
                        (user_id, supply_id, quantity)
                        VALUES (?, ?, ?)
                    """, (
                        recipient["user_id"],
                        sid,
                        quantity
                    ))

            st.success("Supplies distributed successfully.")

        except (ValueError, sqlite3.Error) as e:
            st.error(str(e))

    st.subheader("Current stock")

    st.dataframe(
        query("""
            SELECT name, quantity,
            CASE WHEN quantity <= 10
                 THEN 'Low Stock'
                 ELSE 'In Stock'
            END AS status
            FROM supplies ORDER BY name
        """),
        hide_index=True,
        use_container_width=True
    )

    st.subheader("Distribution history")

    st.dataframe(
        query("""
            SELECT u.name AS recipient,
                   s.name AS supply,
                   d.quantity,
                   d.distribution_date
            FROM distributions d
            JOIN users u ON d.user_id = u.user_id
            JOIN supplies s ON d.supply_id = s.supply_id
            ORDER BY d.distribution_date DESC
        """),
        hide_index=True,
        use_container_width=True
    )


# CARD IDENTIFICATION

elif page == "Card Identification":

    st.title("Digital Card Identification")
    st.info("Simulated RFID/NFC identification")

    card = st.text_input(
        "Enter or scan fictional card ID",
        placeholder="CARD001"
    )

    if st.button("Identify user"):

        result = query("""
            SELECT * FROM users WHERE card_id = ?
        """, (card.strip().upper(),))

        if result.empty:
            st.error("Invalid or unknown card ID.")
        else:
            person = result.iloc[0]
            st.success("User identified successfully.")

            c1, c2, c3 = st.columns(3)
            c1.metric("Name", person["name"])
            c2.metric("Role", person["role"])
            c3.metric("Card", person["card_id"])

            st.dataframe(
                query("""
                    SELECT e.name, e.asset_tag,
                           c.checkout_date
                    FROM checkouts c
                    JOIN equipment e
                    ON c.equipment_id = e.equipment_id
                    WHERE c.user_id = ?
                    AND c.return_date IS NULL
                """, (int(person.user_id),)),
                hide_index=True
            )

    with st.expander("Demonstration cards"):
        st.dataframe(
            users[["name", "role", "card_id"]].head(10),
            hide_index=True
        )

    st.caption(
        "A physical reader could provide the card identifier. "
        "Card identification alone is not secure authentication."
    )


# PERSONAL RESOURCES

elif page == "My Resources":

    st.title("My Resources")

    favorites, recent, history, watch = st.tabs([
        "Favorites",
        "Recently Viewed",
        "Usage History",
        "Watchlist"
    ])

    with favorites:

        saved = query("""
            SELECT e.equipment_id, e.name,
                   e.asset_tag, e.status
            FROM favorites f
            JOIN equipment e
            ON f.equipment_id = e.equipment_id
            WHERE f.user_id = ?
        """, (uid,))

        if saved.empty:
            st.info("No favorites yet.")

        for r in saved.itertuples():
            with st.container(border=True):
                st.write(f"**{r.name}** | {r.asset_tag}")
                st.caption(r.status)

                if st.button(
                    "Remove",
                    key=f"remove_{r.equipment_id}"
                ):
                    execute("""
                        DELETE FROM favorites
                        WHERE user_id = ?
                        AND equipment_id = ?
                    """, (uid, r.equipment_id))
                    st.rerun()

    with recent:
        st.dataframe(
            query("""
                SELECT e.name, e.asset_tag, r.viewed_at
                FROM recent_views r
                JOIN equipment e
                ON r.equipment_id = e.equipment_id
                WHERE r.user_id = ?
                ORDER BY r.viewed_at DESC
            """, (uid,)),
            hide_index=True
        )

    with history:
        st.dataframe(
            query("""
                SELECT e.name, e.asset_tag,
                       c.checkout_date, c.return_date
                FROM checkouts c
                JOIN equipment e
                ON c.equipment_id = e.equipment_id
                WHERE c.user_id = ?
                ORDER BY c.checkout_date DESC
            """, (uid,)),
            hide_index=True
        )

    with watch:
        watched = query("""
            SELECT e.equipment_id, e.name,
                   e.asset_tag, e.status
            FROM watchlist w
            JOIN equipment e
            ON w.equipment_id = e.equipment_id
            WHERE w.user_id = ?
        """, (uid,))

        for r in watched.itertuples():
            st.write(f"**{r.name}** | {r.status}")

            if st.button(
                "Stop watching",
                key=f"watch_{r.equipment_id}"
            ):
                execute("""
                    DELETE FROM watchlist
                    WHERE user_id = ?
                    AND equipment_id = ?
                """, (uid, r.equipment_id))
                st.rerun()


# CALENDAR

elif page == "My Calendar":

    st.title("My Calendar")
    st.caption("Plan your resource usage and personal schedule.")

    with st.form("calendar_event"):

        title = st.text_input("Event title")

        c1, c2 = st.columns(2)

        event_date = c1.date_input("Date")
        event_time = c2.time_input(
            "Time", value=time(12, 0)
        )

        event_type = st.selectbox(
            "Event type",
            [
                "Computer Session",
                "Equipment Return",
                "Department Appointment",
                "Personal"
            ]
        )

        recurrence = st.selectbox(
            "Repeat", ["None", "Daily", "Weekly"]
        )

        notes = st.text_area("Notes")

        submitted = st.form_submit_button("Add to calendar")

    if submitted:
        if not title.strip():
            st.error("Enter an event title.")
        else:
            execute("""
                INSERT INTO calendar_events
                (user_id, title, event_date, event_time,
                 event_type, recurrence, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                uid,
                title.strip(),
                event_date.isoformat(),
                event_time.strftime("%H:%M"),
                event_type,
                recurrence,
                notes
            ))

            st.success("Event added to your calendar.")

    selected_date = st.date_input(
        "View schedule for",
        value=datetime.now(ZoneInfo("America/New_York")).date()
    )

    scheduled = query("""
        SELECT * FROM calendar_events
        WHERE user_id = ?
        ORDER BY event_time
    """, (uid,))

    st.subheader(selected_date.strftime("%B %d, %Y"))

    count = 0

    for r in scheduled.itertuples():

        start = date.fromisoformat(r.event_date)
        difference = (selected_date - start).days

        matches = (
            difference == 0
            or (
                difference >= 0
                and r.recurrence == "Daily"
            )
            or (
                difference >= 0
                and difference % 7 == 0
                and r.recurrence == "Weekly"
            )
        )

        if matches:
            count += 1

            with st.container(border=True):
                st.caption(r.event_time)
                st.markdown(f"**{r.title}**")
                st.write(r.event_type)
                st.caption(f"Repeat: {r.recurrence}")

    if count == 0:
        st.info("No events scheduled for this date.")

    st.subheader("Manage saved events")

    for r in scheduled.itertuples():
        c1, c2 = st.columns([4, 1])
        c1.write(f"{r.title} | {r.event_date}")

        if c2.button(
            "Delete",
            key=f"event_{r.event_id}"
        ):
            execute("""
                DELETE FROM calendar_events
                WHERE event_id = ? AND user_id = ?
            """, (r.event_id, uid))
            st.rerun()

    st.caption(
        "Personal scheduling does not guarantee "
        "equipment availability or reserve an asset."
    )


# NOTIFICATIONS

elif page == "Notifications":

    st.title("Notification Center")

    st.subheader("Resource availability")

    if alerts.empty:
        st.info("No availability alerts.")

    for r in alerts.itertuples():
        st.success(
            f"{r.name} ({r.asset_tag}) is available."
        )

    st.subheader("Schedule reminders")

    for r in events.itertuples():
        with st.container(border=True):
            st.markdown(f"**{r.title}**")
            st.write(f"{r.event_date} | {r.event_time}")
            st.caption(f"Repeat: {r.recurrence}")

    st.subheader("Inventory alerts")

    for r in low_stock.itertuples():
        st.warning(
            f"{r.name}: only {r.quantity} units remaining."
        )

    st.caption(
        "Notifications are evaluated when the application "
        "loads or refreshes. Background push notifications "
        "are not enabled."
    )


# ANNOUNCEMENTS

elif page == "Department Announcements":

    st.title("Department Announcements")
    st.caption("Demonstration announcements — fictional content")

    announcements = query("""
        SELECT * FROM announcements
        ORDER BY published_at DESC
    """)

    for r in announcements.itertuples():
        with st.container(border=True):
            st.caption(r.category.upper())
            st.subheader(r.title)
            st.write(r.message)
            st.caption(r.published_at)


# SUPPORT CENTER

elif page == "Help & Support":

    st.title("How can we help you?")

    c1, c2 = st.columns(2)

    with c1:
        with st.container(border=True):
            st.subheader("✉️ Department contact")
            st.write(
                "Visit the university website for official "
                "department contact information."
            )
            st.link_button(
                "Clark Atlanta University",
                "https://www.cau.edu/"
            )

    with c2:
        with st.container(border=True):
            st.subheader("🎥 Virtual assistance")
            st.write(
                "Zoom meeting access can be connected "
                "to a verified department meeting link."
            )
            st.link_button(
                "Open Zoom",
                "https://zoom.us/"
            )

    st.subheader("Frequently asked questions")

    faqs = {
        "How do I check out equipment?":
            "Open Equipment Transactions, enter a valid "
            "card ID and select an available asset.",

        "How do I receive availability alerts?":
            "View a resource in the catalog and select "
            "Watch availability.",

        "Can I personalize my dashboard?":
            "Yes. Open Settings & Preferences.",

        "Does scheduling reserve equipment?":
            "No. The current calendar supports personal "
            "planning and reminders."
    }

    for question, answer in faqs.items():
        with st.expander(question):
            st.write(answer)

    st.subheader("Submit a support request")

    with st.form("support"):
        subject = st.text_input("Subject")
        message = st.text_area("Describe your request")

        submitted = st.form_submit_button("Submit request")

    if submitted:
        if not subject.strip() or not message.strip():
            st.error("Complete both fields.")
        else:
            execute("""
                INSERT INTO support_requests
                (user_id, subject, message)
                VALUES (?, ?, ?)
            """, (uid, subject.strip(), message.strip()))

            st.success("Support request recorded locally.")

    st.subheader("My support requests")

    st.dataframe(
        query("""
            SELECT subject, status, created_at
            FROM support_requests
            WHERE user_id = ?
            ORDER BY created_at DESC
        """, (uid,)),
        hide_index=True
    )


# ANALYTICS

elif page == "Analytics & Reports":

    st.title("Analytics & Reports")

    report = query("""
        SELECT e.category,
               COUNT(c.checkout_id) AS checkouts
        FROM equipment e
        LEFT JOIN checkouts c
        ON e.equipment_id = c.equipment_id
        GROUP BY e.category
        ORDER BY checkouts DESC
    """)

    st.subheader("Resource demand")

    fig = px.bar(
        report,
        x="category",
        y="checkouts",
        color_discrete_sequence=[accent]
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(report, hide_index=True)

    st.download_button(
        "Download equipment report",
        report.to_csv(index=False),
        "equipment_report.csv",
        "text/csv"
    )

    st.subheader("Peak checkout hours")

    hourly = query("""
        SELECT STRFTIME('%H', checkout_date) AS hour,
               COUNT(*) AS transactions
        FROM checkouts
        GROUP BY hour ORDER BY hour
    """)

    fig = px.line(
        hourly,
        x="hour",
        y="transactions",
        markers=True,
        color_discrete_sequence=[accent]
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Supply distribution report")

    supply_report = query("""
        SELECT s.name, s.quantity AS remaining,
               COALESCE(SUM(d.quantity), 0) AS distributed
        FROM supplies s
        LEFT JOIN distributions d
        ON s.supply_id = d.supply_id
        GROUP BY s.supply_id, s.name, s.quantity
    """)

    st.dataframe(supply_report, hide_index=True)

    st.download_button(
        "Download supply report",
        supply_report.to_csv(index=False),
        "supply_report.csv",
        "text/csv"
    )


# SETTINGS

elif page == "Settings & Preferences":

    st.title("Make it yours.")
    st.caption("Personalize your resource workspace.")

    st.subheader("University branding")

    st.info(
        "The Clark Atlanta University crimson header "
        "remains consistent across all themes."
    )

    names = list(palette)

    current = next(
        (n for n in names if palette[n] == accent),
        "Champagne"
    )

    with st.form("preferences"):

        selected = st.selectbox(
            "Personal accent color",
            names,
            index=names.index(current)
        )

        notifications = st.checkbox(
            "Show dashboard notifications",
            value=bool(prefs.show_notifications)
        )

        activity = st.checkbox(
            "Show recent activity",
            value=bool(prefs.show_activity)
        )

        calendar = st.checkbox(
            "Show upcoming schedule",
            value=bool(prefs.show_calendar)
        )

        charts = st.checkbox(
            "Show dashboard charts",
            value=bool(prefs.show_charts)
        )

        submitted = st.form_submit_button(
            "Save preferences"
        )

    if submitted:
        execute("""
            UPDATE preferences
            SET accent_color = ?,
                show_notifications = ?,
                show_activity = ?,
                show_calendar = ?,
                show_charts = ?
            WHERE user_id = ?
        """, (
            palette[selected],
            int(notifications),
            int(activity),
            int(calendar),
            int(charts),
            uid
        ))

        st.rerun()

    st.subheader("Available color themes")

    cols = st.columns(3)

    for i, (name, color) in enumerate(palette.items()):
        with cols[i % 3]:
            st.markdown(f"""
                <div style="
                    background:{color};
                    height:55px;
                    border-radius:10px;
                    margin-top:10px;">
                </div>
            """, unsafe_allow_html=True)
            st.caption(name)


# APPLICATION FOOTER

st.divider()

st.caption(
    "Clark Atlanta University | CPS Department | "
    "Developed by Christina Talbert | Senior Design 2026"
)

st.caption(
    "Version 1.0 · Academic prototype · Fictional data"
)

