import streamlit as st
import pandas as pd
from supabase import create_client


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="centered"
)


# ============================================================
# SESSION STATE
# ============================================================

if "user" not in st.session_state:
    st.session_state.user = None

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "refresh_token" not in st.session_state:
    st.session_state.refresh_token = None


# ============================================================
# SUPABASE CONNECTION
# ============================================================

supabase = create_client(
    st.secrets["SUPABASE_URL"],
    st.secrets["SUPABASE_PUBLISHABLE_KEY"]
)


# ============================================================
# RESTORE SUPABASE SESSION
# ============================================================

if (
    st.session_state.access_token
    and st.session_state.refresh_token
):

    try:

        supabase.auth.set_session(
            st.session_state.access_token,
            st.session_state.refresh_token
        )

    except Exception:

        st.session_state.user = None
        st.session_state.access_token = None
        st.session_state.refresh_token = None


# ============================================================
# LOGIN PAGE
# ============================================================

def login_page():

    st.title("💰 Smart Expense Tracker")

    st.write(
        "Track your spending in one place."
    )

    login_tab, signup_tab = st.tabs(
        ["Login", "Create Account"]
    )


    # ========================================================
    # LOGIN
    # ========================================================

    with login_tab:

        email = st.text_input(
            "Email",
            key="login_email"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button(
            "Login",
            type="primary",
            use_container_width=True
        ):

            if not email or not password:

                st.warning(
                    "Enter your email and password."
                )

            else:

                try:

                    result = (
                        supabase
                        .auth
                        .sign_in_with_password(
                            {
                                "email": email,
                                "password": password
                            }
                        )
                    )

                    # Save user
                    st.session_state.user = result.user

                    # Save Supabase tokens
                    st.session_state.access_token = (
                        result.session.access_token
                    )

                    st.session_state.refresh_token = (
                        result.session.refresh_token
                    )

                    st.success(
                        "Login successful!"
                    )

                    st.rerun()

                except Exception as e:

                    st.error(
                        f"Login failed: {e}"
                    )


    # ========================================================
    # CREATE ACCOUNT
    # ========================================================

    with signup_tab:

        email = st.text_input(
            "Email",
            key="signup_email"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="signup_password"
        )

        if st.button(
            "Create Account",
            type="primary",
            use_container_width=True
        ):

            if not email or not password:

                st.warning(
                    "Enter your email and password."
                )

            elif len(password) < 6:

                st.warning(
                    "Password must be at least 6 characters."
                )

            else:

                try:

                    result = (
                        supabase
                        .auth
                        .sign_up(
                            {
                                "email": email,
                                "password": password
                            }
                        )
                    )

                    if result.user:

                        st.success(
                            "Account created successfully!"
                        )

                        st.info(
                            "If email confirmation is enabled, "
                            "check your email before logging in."
                        )

                except Exception as e:

                    st.error(
                        f"Could not create account: {e}"
                    )


# ============================================================
# GET EXPENSES
# ============================================================

def get_expenses(user_id):

    response = (
        supabase
        .table("expenses")
        .select(
            "id, amount, category, description, expense_date"
        )
        .eq(
            "user_id",
            user_id
        )
        .order(
            "expense_date",
            desc=True
        )
        .execute()
    )

    return response.data


# ============================================================
# DELETE EXPENSE
# ============================================================

def delete_expense(
    expense_id,
    user_id
):

    response = (
        supabase
        .table("expenses")
        .delete()
        .eq(
            "id",
            expense_id
        )
        .eq(
            "user_id",
            user_id
        )
        .execute()
    )

    return response


# ============================================================
# DASHBOARD
# ============================================================

def dashboard():

    user = st.session_state.user


    # ========================================================
    # HEADER
    # ========================================================

    st.title(
        "💰 Smart Expense Tracker"
    )

    st.write(
        "Welcome to your personal expense dashboard."
    )


    # ========================================================
    # LOGOUT
    # ========================================================

    if st.button("Logout"):

        try:

            supabase.auth.sign_out()

        except Exception:

            pass

        st.session_state.user = None
        st.session_state.access_token = None
        st.session_state.refresh_token = None

        st.rerun()


    st.divider()


    # ========================================================
    # ADD EXPENSE
    # ========================================================

    st.subheader(
        "➕ Add Expense"
    )

    amount = st.number_input(
        "Amount (₹)",
        min_value=1.0,
        step=10.0,
        format="%.2f"
    )

    category = st.selectbox(
        "Category",
        [
            "Food",
            "Transport",
            "Shopping",
            "Bills",
            "Entertainment",
            "Education",
            "Health",
            "Other"
        ]
    )

    description = st.text_input(
        "Description"
    )

    expense_date = st.date_input(
        "Date"
    )

    if st.button(
        "Add Expense",
        type="primary"
    ):

        try:

            (
                supabase
                .table("expenses")
                .insert(
                    {
                        "user_id": user.id,
                        "amount": amount,
                        "category": category,
                        "description": description,
                        "expense_date": str(
                            expense_date
                        )
                    }
                )
                .execute()
            )

            st.success(
                "Expense added successfully!"
            )

            st.rerun()

        except Exception as e:

            st.error(
                f"Could not add expense: {e}"
            )


    # ========================================================
    # LOAD EXPENSES
    # ========================================================

    try:

        expenses = get_expenses(
            user.id
        )

    except Exception as e:

        st.error(
            f"Could not load expenses: {e}"
        )

        return


    # ========================================================
    # EXPENSE HISTORY
    # ========================================================

    st.divider()

    st.subheader(
        "📋 Expense History"
    )

    if expenses:

        df = pd.DataFrame(
            expenses
        )

        df["amount"] = pd.to_numeric(
            df["amount"]
        )

        df["expense_date"] = pd.to_datetime(
            df["expense_date"]
        )


        # ----------------------------------------------------
        # DISPLAY TABLE
        # ----------------------------------------------------

        display_df = df.copy()

        display_df["amount"] = (
            display_df["amount"]
            .map(
                lambda x:
                f"₹{x:,.2f}"
            )
        )

        display_df["expense_date"] = (
            display_df["expense_date"]
            .dt.strftime(
                "%Y-%m-%d"
            )
        )

        display_df = display_df[
            [
                "id",
                "amount",
                "category",
                "description",
                "expense_date"
            ]
        ]

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )


        # ====================================================
        # TOTAL SPENDING
        # ====================================================

        total_spending = (
            df["amount"].sum()
        )

        st.subheader(
            "💰 Total Spending"
        )

        st.metric(
            "Total",
            f"₹{total_spending:,.2f}"
        )


        # ====================================================
        # SPENDING BY CATEGORY
        # ====================================================

        st.divider()

        st.subheader(
            "📊 Spending by Category"
        )

        category_data = (
            df
            .groupby("category")["amount"]
            .sum()
            .sort_values(
                ascending=False
            )
        )

        st.bar_chart(
            category_data,
            use_container_width=True
        )


        # ====================================================
        # CATEGORY BREAKDOWN
        # ====================================================

        st.subheader(
            "📈 Category Breakdown"
        )

        category_table = (
            df
            .groupby("category")["amount"]
            .sum()
            .reset_index()
        )

        category_table = (
            category_table
            .sort_values(
                "amount",
                ascending=False
            )
        )

        category_table["amount"] = (
            category_table["amount"]
            .map(
                lambda x:
                f"₹{x:,.2f}"
            )
        )

        st.dataframe(
            category_table,
            use_container_width=True,
            hide_index=True
        )


        # ====================================================
        # MONTHLY SPENDING
        # ====================================================

        st.divider()

        st.subheader(
            "📅 Monthly Spending"
        )

        df["month"] = (
            df["expense_date"]
            .dt.to_period("M")
            .astype(str)
        )

        monthly_data = (
            df
            .groupby("month")["amount"]
            .sum()
            .sort_index()
        )

        st.bar_chart(
            monthly_data,
            use_container_width=True
        )


        # ----------------------------------------------------
        # MONTHLY TABLE
        # ----------------------------------------------------

        monthly_table = (
            df
            .groupby("month")["amount"]
            .sum()
            .reset_index()
        )

        monthly_table["amount"] = (
            monthly_table["amount"]
            .map(
                lambda x:
                f"₹{x:,.2f}"
            )
        )

        st.dataframe(
            monthly_table,
            use_container_width=True,
            hide_index=True
        )


        # ====================================================
        # RECENT EXPENSES
        # ====================================================

        st.divider()

        st.subheader(
            "🕒 Recent Expenses"
        )

        recent = (
            df
            .sort_values(
                "expense_date",
                ascending=False
            )
            .head(5)
        )

        for _, expense in recent.iterrows():

            if expense["description"]:

                description_text = (
                    expense["description"]
                )

            else:

                description_text = (
                    "No description"
                )

            st.write(
                f"**₹{expense['amount']:,.2f}** — "
                f"{expense['category']} — "
                f"{description_text} — "
                f"{expense['expense_date'].strftime('%Y-%m-%d')}"
            )


        # ====================================================
        # DELETE EXPENSE
        # ====================================================

        st.divider()

        st.subheader(
            "🗑️ Delete Expense"
        )

        options = {}

        for expense in expenses:

            if expense["description"]:

                description_text = (
                    expense["description"]
                )

            else:

                description_text = (
                    "No description"
                )

            label = (
                f"₹{float(expense['amount']):,.2f} | "
                f"{expense['category']} | "
                f"{description_text} | "
                f"{expense['expense_date']}"
            )

            options[label] = (
                expense["id"]
            )


        selected = st.selectbox(
            "Select an expense",
            list(
                options.keys()
            )
        )


        if st.button(
            "Delete Selected Expense"
        ):

            expense_id = (
                options[selected]
            )

            try:

                delete_expense(
                    expense_id,
                    user.id
                )

                st.success(
                    "Expense deleted successfully!"
                )

                st.rerun()

            except Exception as e:

                st.error(
                    f"Could not delete expense: {e}"
                )


    else:

        st.info(
            "No expenses yet. "
            "Add your first expense above!"
        )


# ============================================================
# MAIN APPLICATION
# ============================================================

if st.session_state.user is None:

    login_page()

else:

    dashboard()