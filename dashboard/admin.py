
import pandas as pd
import streamlit as st

from src.auth.admin_service import (
    list_users,
    create_managed_user,
    change_user_role,
    change_user_status,
    change_user_city_access,
)

from src.auth.repository import (
    get_all_cities,
    get_user_city_ids,
)

from src.auth.permissions import (
    Role,
    Permission,
    has_permission,
    is_super_admin,
)


def get_assignable_roles(user):
    """Return roles the current administrator is allowed to assign."""

    roles = [
        Role.VIEWER.value,
        Role.ANALYST.value,
    ]

    if is_super_admin(user):
        roles.extend([
            Role.ADMIN.value,
            Role.SUPER_ADMIN.value,
        ])

    return roles


def get_city_access_roles(user):
    """Return roles whose city assignments the actor can manage."""

    if is_super_admin(user):
        return [
            Role.ADMIN.value,
            Role.ANALYST.value,
            Role.VIEWER.value,
        ]

    return [
        Role.ANALYST.value,
        Role.VIEWER.value,
    ]


def render_admin_dashboard(user):
    """Render the administrator dashboard."""

    if not has_permission(user, Permission.VIEW_USERS):
        st.error("You do not have permission to access this page.")
        return

    st.title("User Administration")
    st.caption("Manage registered users and account permissions.")

    # --------------------------------------------------
    # LOAD USERS
    # --------------------------------------------------

    try:
        users = list_users(user)
    except Exception:
        st.error("Unable to retrieve user accounts.")
        return

    users_df = pd.DataFrame(users)

    # --------------------------------------------------
    # USER METRICS
    # --------------------------------------------------

    total_users = len(users_df)

    active_users = (
        int(users_df["is_active"].sum())
        if not users_df.empty else 0
    )

    inactive_users = total_users - active_users

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Users", total_users)
    col2.metric("Active Users", active_users)
    col3.metric("Inactive Users", inactive_users)

    st.divider()

    # --------------------------------------------------
    # CREATE USER
    # --------------------------------------------------

    st.subheader("Create User Account")

    if has_permission(user, Permission.CREATE_USERS):

        allowed_roles = get_assignable_roles(user)

        with st.form("create_user_form"):

            email = st.text_input(
                "Email address",
                placeholder="user@example.com",
            )

            password = st.text_input(
                "Password",
                type="password",
            )

            confirm_password = st.text_input(
                "Confirm password",
                type="password",
            )

            role = st.selectbox(
                "Account role",
                options=allowed_roles,
                index=0,
            )

            submitted = st.form_submit_button(
                "Create User",
                use_container_width=True,
            )

        if submitted:
            try:
                created_user = create_managed_user(
                    actor=user,
                    email=email,
                    password=password,
                    confirm_password=confirm_password,
                    role=role,
                )

                if created_user:
                    st.success(
                        f"Account created successfully for "
                        f"{email.strip().lower()}."
                    )
                    st.rerun()

                st.error("Unable to create user account.")

            except (ValueError, PermissionError) as error:
                st.error(str(error))

            except Exception:
                st.error(
                    "An unexpected error occurred while creating the account."
                )

    else:
        st.info("You do not have permission to create user accounts.")

    st.divider()

    # --------------------------------------------------
    # REGISTERED USERS
    # --------------------------------------------------

    st.subheader("Registered Users")

    if users_df.empty:
        st.info("No registered users found.")
        return

    search = st.text_input(
        "Search by email",
        placeholder="Enter an email address",
    )

    filtered_users = users_df.copy()

    if search:
        filtered_users = filtered_users[
            filtered_users["email"].str.contains(
                search,
                case=False,
                na=False,
            )
        ]

    display_columns = [
        "user_id",
        "email",
        "role",
        "is_active",
        "created_at",
    ]

    st.dataframe(
        filtered_users[display_columns],
        use_container_width=True,
        hide_index=True,
    )

    st.divider()

    # --------------------------------------------------
    # MANAGE USER ACCOUNT
    # --------------------------------------------------

    st.subheader("Manage User Account")

    if not has_permission(user, Permission.EDIT_USERS):
        st.info("You have read-only access to user management.")
        return

    available_users = [
        item for item in users
        if item["user_id"] != user["user_id"]
    ]

    if not available_users:
        st.info("There are no other accounts to manage.")
        return

    selected_user = st.selectbox(
        "Select a user",
        available_users,
        format_func=lambda item: (
            f'{item["email"]} ({item["role"]})'
        ),
    )

    target_user_id = selected_user["user_id"]
    target_role = selected_user["role"]

    # --------------------------------------------------
    # CHANGE ROLE
    # --------------------------------------------------

    st.markdown("**Change Account Role**")

    allowed_roles = get_assignable_roles(user)

    if target_role not in allowed_roles:
        st.warning(
            "You do not have permission to modify this user's role."
        )
    else:
        current_role_index = allowed_roles.index(target_role)

        new_role = st.selectbox(
            "Account role",
            allowed_roles,
            index=current_role_index,
            key="managed_user_role",
        )

        if st.button("Update Role"):
            try:
                change_user_role(
                    actor=user,
                    target_user_id=target_user_id,
                    new_role=new_role,
                )

                st.success("User role updated.")
                st.rerun()

            except (ValueError, PermissionError) as error:
                st.error(str(error))

            except Exception:
                st.error("Unable to update user role.")

    st.divider()

    # --------------------------------------------------
    # CITY ACCESS MANAGEMENT
    # --------------------------------------------------

    st.markdown("**City Access Management**")

    city_access_roles = get_city_access_roles(user)

    if target_role not in city_access_roles:
        st.info(
            "You cannot manage city assignments for this user's role."
        )

    else:
        try:
            cities = get_all_cities()

            assigned_city_ids = get_user_city_ids(
                target_user_id
            )

            city_lookup = {
                city["city_id"]: (
                    f'{city["city_name"]} ({city["country"]})'
                )
                for city in cities
            }

            available_city_ids = [
                city["city_id"]
                for city in cities
            ]

            st.caption(
                "Select the cities this user is permitted to access. "
                "Submitting an empty selection revokes all city access."
            )

            unknown_assignments = (
                set(assigned_city_ids) - set(available_city_ids)
            )

            if unknown_assignments:
                st.warning(
                    "Some assigned city IDs no longer exist in the "
                    "available city list."
                )

            valid_assigned_ids = [
                city_id
                for city_id in assigned_city_ids
                if city_id in city_lookup
            ]

            with st.form("city_access_form"):

                selected_city_ids = st.multiselect(
                    "Assigned cities",
                    options=available_city_ids,
                    default=valid_assigned_ids,
                    format_func=lambda city_id: (
                        city_lookup[city_id]
                    ),
                )

                submitted_access = st.form_submit_button(
                    "Save City Access",
                    use_container_width=True,
                )

            if submitted_access:
                try:
                    change_user_city_access(
                        actor=user,
                        target_user_id=target_user_id,
                        city_ids=selected_city_ids,
                    )

                    st.success(
                        "City access assignments updated successfully."
                    )
                    st.rerun()

                except (ValueError, PermissionError) as error:
                    st.error(str(error))

                except Exception:
                    st.error(
                        "Unable to update city access assignments."
                    )

            if valid_assigned_ids:
                st.write("Currently assigned cities:")

                for city_id in valid_assigned_ids:
                    st.write(f"- {city_lookup[city_id]}")

            else:
                st.warning(
                    "This user currently has no assigned cities."
                )

        except Exception:
            st.error(
                "Unable to load city access information."
            )

    st.divider()

    # --------------------------------------------------
    # ACCOUNT STATUS
    # --------------------------------------------------

    st.markdown("**Account Status**")

    current_status = selected_user["is_active"]

    st.write(
        f"Current status: {'Active' if current_status else 'Inactive'}"
    )

    if selected_user["role"] == Role.SUPER_ADMIN.value:
        st.info(
            "Super admin accounts cannot be modified through this operation."
        )

    elif st.button(
        "Deactivate Account" if current_status
        else "Activate Account"
    ):
        try:
            change_user_status(
                actor=user,
                target_user_id=target_user_id,
                is_active=not current_status,
            )

            st.success("Account status updated.")
            st.rerun()

        except (ValueError, PermissionError) as error:
            st.error(str(error))

        except Exception:
            st.error("Unable to update account status.")
