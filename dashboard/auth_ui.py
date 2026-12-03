import streamlit as st

from src.auth.service import authenticate_user

from src.auth.invitation_service import (
    verify_user_invitation_otp,
    activate_user_account,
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


# --------------------------------------------------
# INVITATION ACTIVATION PAGE
# --------------------------------------------------

def render_activation_page(token):

    st.title("South African Weather Analytics")

    st.subheader("Activate Your Account")

    st.write(
        "Complete the invitation verification process "
        "to activate your account."
    )

    if not token:
        st.error(
            "Invalid activation link. "
            "Please use the link provided in your invitation email."
        )
        return

    # Reset activation state when a different token is opened.
    if st.session_state.get("activation_token") != token:

        st.session_state["activation_token"] = token
        st.session_state["activation_otp_verified"] = False
        st.session_state["activation_complete"] = False

    # --------------------------------------------------
    # COMPLETED ACTIVATION
    # --------------------------------------------------

    if st.session_state.get("activation_complete"):

        st.success(
            "Your account has been activated successfully."
        )

        st.write(
            "You can now sign in using your email address "
            "and the password you created."
        )

        if st.button(
            "Go to Login",
            use_container_width=True,
        ):

            st.session_state["auth_page"] = "login"
            st.session_state.pop("activation_token", None)
            st.session_state.pop("activation_otp_verified", None)
            st.session_state.pop("activation_complete", None)

            st.rerun()

        return

    # --------------------------------------------------
    # STEP 1: VERIFY OTP
    # --------------------------------------------------

    if not st.session_state.get("activation_otp_verified"):

        st.subheader("Step 1: Verify Your Invitation")

        st.write(
            "Enter the six-digit verification code "
            "sent to your email address."
        )

        with st.form("activation_otp_form"):

            otp = st.text_input(
                "Verification Code",
                max_chars=6,
                placeholder="Enter your six-digit OTP",
            )

            otp_submitted = st.form_submit_button(
                "Verify Code",
                use_container_width=True,
            )

        if otp_submitted:

            try:

                verify_user_invitation_otp(
                    token=token,
                    otp=otp,
                )

                st.session_state[
                    "activation_otp_verified"
                ] = True

                st.success("Email verification successful.")

                st.rerun()

            except ValueError as error:

                st.error(str(error))

            except Exception:

                st.error(
                    "Unable to verify your invitation. "
                    "Please try again."
                )

    # --------------------------------------------------
    # STEP 2: CREATE PASSWORD
    # --------------------------------------------------

    else:

        st.subheader("Step 2: Create Your Password")

        st.write(
            "Your invitation has been verified. "
            "Create a password to activate your account."
        )

        with st.form("activation_password_form"):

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

            activation_submitted = st.form_submit_button(
                "Activate Account",
                use_container_width=True,
            )

        if activation_submitted:

            try:

                activate_user_account(
                    token=token,
                    password=password,
                    confirm_password=confirm_password,
                )

                st.session_state[
                    "activation_complete"
                ] = True

                st.rerun()

            except ValueError as error:

                st.error(str(error))

            except Exception:

                st.error(
                    "Unable to activate your account. "
                    "Please try again."
                )

    st.divider()

    if st.button(
        "Back to Login",
        use_container_width=True,
    ):

        st.session_state["auth_page"] = "login"
        st.rerun()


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