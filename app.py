import streamlit as st
from state import init_state
from google.auth import default
import subprocess

def show_login_page():
    st.title("Login to Sysco BI Conversations")
    st.image("/Users/nhue4196/Development/python-dev/ca-api-quickstarts/images/sysco-logo.svg", width=200)
    
    st.write("Please authenticate with Google Cloud to access the application.")
    
    if st.button("Login with Google Cloud"):
        with st.spinner("Opening browser for Google Cloud authentication..."):
            try:
                # Run gcloud auth login - this will open browser for OAuth
                result = subprocess.run(["gcloud", "auth", "login"], 
                                      capture_output=True, text=True, timeout=300)  # 5 min timeout
                
                if result.returncode == 0:
                    # Check if login was successful by getting the account
                    account_result = subprocess.run(["gcloud", "config", "get-value", "account"], 
                                                  capture_output=True, text=True)
                    
                    if account_result.returncode == 0 and account_result.stdout.strip():
                        user_email = account_result.stdout.strip()
                        st.session_state.logged_in = True
                        st.session_state.user_email = user_email
                        st.success(f"Successfully logged in as {user_email}!")
                        st.rerun()
                    else:
                        st.error("Authentication completed but unable to retrieve account information.")
                else:
                    st.error("Authentication failed. Please try again.")
                    
            except subprocess.TimeoutExpired:
                st.error("Authentication timed out. Please try again.")
            except Exception as e:
                st.error(f"An error occurred during authentication: {str(e)}")
    
    st.info("Note: This will open your default web browser for Google Cloud authentication.")

def main():
    st.set_page_config(
        page_title="Sysco BI Conversational Analytics",
        page_icon="🗣️",
        layout="wide",
        initial_sidebar_state="expanded",
        menu_items={
            'Get help': 'https://cloud.google.com/ai/generative-ai',
            'Report a bug': "https://cloud.google.com/ai/generative-ai",
            'About': "# This app is built using Streamlit and Google Cloud Generative AI"
        }
    )
    
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    
    if not st.session_state.logged_in:
        show_login_page()
    else:
        if "initialized" not in st.session_state:
            with st.spinner("Loading"):
                init_state()
        else:
            st.image("/Users/nhue4196/Development/python-dev/ca-api-quickstarts/images/sysco-logo.svg", width=200)
            pg = st.navigation([
                            st.Page("app_pages/agents.py",
                                    title="Agents", icon="⚙️"),
                            st.Page("app_pages/chat.py",
                                    title="Chat",
                                    icon="🤖")])
            pg.run()

            # Get logged in user from gcloud
            try:
                result = subprocess.run(["gcloud", "config", "get-value", "account"], capture_output=True, text=True, timeout=5)
                user_email = result.stdout.strip() if result.returncode == 0 and result.stdout.strip() else "Unknown"
            except:
                user_email = "Unknown"

            st.sidebar.markdown("---")
            if st.sidebar.button("Logout"):
                with st.spinner("Logging out..."):
                    try:
                        # Revoke gcloud authentication
                        revoke_result = subprocess.run(["gcloud", "auth", "revoke", st.session_state.get('user_email', '')], 
                                                     capture_output=True, text=True)
                        # Also clear all auth
                        subprocess.run(["gcloud", "auth", "revoke", "--all"], capture_output=True)
                    except:
                        pass  # Ignore errors on logout
                    
                st.session_state.logged_in = False
                if 'user_email' in st.session_state:
                    del st.session_state.user_email
                st.rerun()
            st.sidebar.write(f"Logged in as: {user_email}")
main()
