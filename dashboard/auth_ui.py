
import streamlit as st

from src.auth.service import (
    authenticate_user,
    register_user,
)


# --------------------------------------------------
# LOGIN PAGE
# --------------------------------------------------

def render_login_page():

    st.title("South African Weather Analytics")

    st.subheader("Login")

    st.write(
        "Sign in to access the weather analytics dashboard."
    )

    with st.form("login_form"):

        email = st.text_input(
            "Email Address",
            placeholder="example@email.com",
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password",
        )

        login_submitted = st.form_submit_button(
            "Login",
            use_container_width=True,
        )

    if login_submitted:

        if not email or not password:

            st.error(
                "Please enter your email address and password."
            )

            return

        try:

            user = authenticate_user(
                email=email,
                password=password,
            )

            if user:

                st.session_state["authenticated"] = True
                st.session_state["user"] = user
                st.session_state["auth_page"] = "login"

                st.success("Login successful.")

                st.rerun()

            else:

                st.error(
                    "Invalid email address or password."
                )

        except Exception:

            st.error(
                "Unable to authenticate your account. "
                "Please try again."
            )

    st.divider()

    st.write("Don't have an account?")

    if st.button(
        "Create an Account",
        use_container_width=True,
    ):

        st.session_state["auth_page"] = "signup"

        st.rerun()


# --------------------------------------------------
# SIGNUP PAGE
# --------------------------------------------------

def render_signup_page():

    st.title("South African Weather Analytics")

    st.subheader("Create an Account")

    st.write(
        "Register an account to access the weather analytics dashboard."
    )

    with st.form("signup_form"):

        email = st.text_input(
            "Email Address",
            placeholder="example@email.com",
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Minimum 12 characters",
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            placeholder="Re-enter your password",
        )

        signup_submitted = st.form_submit_button(
            "Create Account",
            use_container_width=True,
        )

    if signup_submitted:

        try:

            register_user(
                email=email,
                password=password,
                confirm_password=confirm_password,
            )

            st.success(
                "Account created successfully. "
                "You can now log in."
            )

            st.session_state["auth_page"] = "login"

            st.rerun()

        except ValueError as error:

            st.error(str(error))

        except Exception:

            st.error(
                "Unable to create your account. "
                "Please try again."
            )


# --------------------------------------------------
# LOGOUT
# --------------------------------------------------

def render_logout_button():

    if st.sidebar.button(
        "Logout",
        use_container_width=True,
    ):

        st.session_state["authenticated"] = False
        st.session_state["user"] = None
        st.session_state["auth_page"] = "login"

        st.rerun()
