
import random
from datetime import datetime, timedelta
from contextlib import closing
from database import get_connection, initialize_database

random.seed(42)

initialize_database()

with closing(get_connection()) as conn:
    with conn:

        # Expand equipment table safely

        columns = [
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(equipment)"
            )
        ]

        if "category" not in columns:
            conn.execute("""
                ALTER TABLE equipment
                ADD COLUMN category TEXT DEFAULT 'General'
            """)

        if "location" not in columns:
            conn.execute("""
                ALTER TABLE equipment
                ADD COLUMN location TEXT DEFAULT 'CPS Department'
            """)

        # Prevent duplicate demonstration data

        existing = conn.execute("""
            SELECT COUNT(*) FROM equipment
            WHERE asset_tag LIKE 'DEMO-%'
        """).fetchone()[0]

        if existing:
            print("Expanded demonstration data already exists.")
        else:

            # Fictional users

            first_names = [
                "Jordan", "Taylor", "Morgan", "Alex",
                "Cameron", "Avery", "Sydney", "Riley",
                "Jamie", "Casey", "Drew", "Blair",
                "Parker", "Reese", "Skyler"
            ]

            last_names = [
                "Smith", "Brown", "Davis", "Wilson",
                "Johnson", "Williams", "Thomas",
                "Jackson", "Harris", "Robinson"
            ]

            for i in range(5, 151):
                name = (
                    random.choice(first_names)
                    + " "
                    + random.choice(last_names)
                )

                role = random.choices(
                    ["Student", "Faculty", "Staff"],
                    weights=[75, 15, 10]
                )[0]

                conn.execute("""
                    INSERT OR IGNORE INTO users
                    (name, role, card_id)
                    VALUES (?, ?, ?)
                """, (name, role, f"CARD{i:03d}"))

            # Categorize original equipment

            original_categories = [
                ("Laptops", "EQ001"),
                ("Laptops", "EQ002"),
                ("Monitors", "EQ003"),
                ("Accessories", "EQ004"),
                ("Chargers", "EQ005"),
                ("Presentation", "EQ006")
            ]

            conn.executemany("""
                UPDATE equipment
                SET category = ?
                WHERE asset_tag = ?
            """, original_categories)

            # Expanded equipment inventory

            categories = [
                ("Laptops", "Dell Latitude Laptop", 38),
                ("Computers", "HP Desktop Workstation", 30),
                ("Monitors", "Dell Display Monitor", 23),
                ("Chargers", "Universal Laptop Charger", 17),
                ("Accessories", "Wireless Keyboard", 9),
                ("Presentation", "Classroom Projector", 5)
            ]

            asset_number = 1

            for category, name, count in categories:
                for i in range(count):

                    location = random.choice([
                        "Computer Lab A",
                        "Computer Lab B",
                        "Resource Center",
                        "Department Office"
                    ])

                    conn.execute("""
                        INSERT INTO equipment
                        (name, asset_tag, category, location)
                        VALUES (?, ?, ?, ?)
                    """, (
                        name,
                        f"DEMO-{asset_number:03d}",
                        category,
                        location
                    ))

                    asset_number += 1

            # Expanded office supplies

            supplies = [
                ("Pens", 350),
                ("Printer Paper", 500),
                ("Notebooks", 200),
                ("Folders", 180),
                ("Staplers", 10),
                ("Pencils", 300),
                ("Highlighters", 150),
                ("Sticky Notes", 160),
                ("Envelopes", 150),
                ("Paper Clips", 200),
                ("Binder Clips", 100),
                ("Whiteboard Markers", 60),
                ("USB Drives", 35),
                ("Index Cards", 50),
                ("Binders", 5)
            ]

            for name, quantity in supplies:
                conn.execute("""
                    INSERT INTO supplies (name, quantity)
                    VALUES (?, ?)
                    ON CONFLICT(name)
                    DO UPDATE SET quantity = excluded.quantity
                """, (name, quantity))

            # Generate historical transactions

            users = conn.execute("""
                SELECT user_id FROM users
            """).fetchall()

            assets = conn.execute("""
                SELECT equipment_id FROM equipment
                WHERE asset_tag LIKE 'DEMO-%'
            """).fetchall()

            now = datetime.now()

            for i in range(266):

                checkout = now - timedelta(
                    days=random.randint(2, 90),
                    hours=random.randint(0, 23)
                )

                returned = checkout + timedelta(
                    hours=random.randint(1, 24)
                )

                conn.execute("""
                    INSERT INTO checkouts
                    (
                        user_id,
                        equipment_id,
                        checkout_date,
                        return_date
                    )
                    VALUES (?, ?, ?, ?)
                """, (
                    random.choice(users)["user_id"],
                    random.choice(assets)["equipment_id"],
                    checkout.strftime("%Y-%m-%d %H:%M:%S"),
                    returned.strftime("%Y-%m-%d %H:%M:%S")
                ))

            # Generate 34 active checkouts

            active_assets = random.sample(list(assets), 34)

            for asset in active_assets:

                checkout = now - timedelta(
                    hours=random.randint(1, 48)
                )

                conn.execute("""
                    INSERT INTO checkouts
                    (user_id, equipment_id, checkout_date)
                    VALUES (?, ?, ?)
                """, (
                    random.choice(users)["user_id"],
                    asset["equipment_id"],
                    checkout.strftime("%Y-%m-%d %H:%M:%S")
                ))

                conn.execute("""
                    UPDATE equipment
                    SET status = 'Checked Out'
                    WHERE equipment_id = ?
                """, (asset["equipment_id"],))

            print("Expanded inventory generated.")

        # Fictional department announcements

        announcements = [
            (
                "Welcome to the Resource Center",
                "Explore available equipment, manage your "
                "resources, and personalize your workspace.",
                "General"
            ),
            (
                "Final Examination Resources",
                "Computer workstations and study resources "
                "are available for demonstration scheduling.",
                "Academic"
            ),
            (
                "Equipment Return Reminder",
                "Please return borrowed equipment promptly "
                "so other users can access resources.",
                "Reminder"
            ),
            (
                "Resource Center Feedback",
                "Use the support center to suggest new "
                "equipment or report resource concerns.",
                "Department"
            )
        ]

        conn.executemany("""
            INSERT OR IGNORE INTO announcements
            (title, message, category)
            VALUES (?, ?, ?)
        """, announcements)

        print("Database upgrade complete.")

        for table in [
            "users", "equipment", "supplies", "checkouts"
        ]:
            total = conn.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            print(f"{table}: {total} records")
