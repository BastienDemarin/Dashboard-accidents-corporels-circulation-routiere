import streamlit as st


def custom_metric(label: str, value: str, icon: str, color: str = "#FF4B4B"):
    """Crée une métrique stylisée personnalisée."""
    st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, {color}15 0%, {color}05 100%);
            border-left: 4px solid {color};
            border-radius: 10px;
            padding: 20px;
            margin: 10px 0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        ">
            <div style="display: flex; align-items: center; gap: 10px;">
                <span style="font-size: 2em;">{icon}</span>
                <div style="flex: 1;">
                    <p style="margin: 0; color: #666; font-size: 0.85em; font-weight: 500;">
                        {label}
                    </p>
                    <p style="margin: 5px 0 0 0; color: #1f1f1f; font-size: 1.8em; font-weight: 700;">
                        {value}
                    </p>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)