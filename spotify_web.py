# importing necessary libraries
import streamlit as st                  # Streamlit for building web apps
import pandas as pd                     # Pandas for data manipulation
import matplotlib.pyplot as plt         # Matplotlib for plotting
import seaborn as sns                   # Seaborn for nicer statistical plots

# Streamlit Page Configuration (title and layout)
st.set_page_config(
    page_title="Spotify Liked Songs Dashboard",  # Title of the web page
    layout="wide"                                # Wide layout instead of centered
)

# App Title (causes a large header to be displayed)
st.title("🎵 My Spotify Liked Songs Dashboard")

# Here we create a file uploader widget in Streamlit
file = st.file_uploader("Upload your Spotify CSV file", type="csv")
# only CSV files are allowed.

if file:
    # here we define a function to load the CSV file into a DataFrame
    @st.cache_data
    def load_csv(file):
        return pd.read_csv(file)

    df = load_csv(file)
    # it also Caches the CSV loading for faster performance if user reloads the same file

    # here we start displaying various analyses and visualizations
    st.subheader("Dataset Preview") # we add a subheader for the dataset preview
    st.dataframe(df.head(10))  # here we display the first 10 rows of the dataset (can be scrolled and changed)

    # here we check if required columns exist in the dataframe
    required_cols = ['Track Name', 'Popularity', 'Artist Name(s)',
                     'Valence', 'Danceability', 'Energy', 'Added At']
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        st.warning(f"Missing columns: {missing_cols}")
    
    # we can now create various visualizations based on the data
    # here we create a section for Top Tracks by Popularity
    if 'Popularity' in df.columns and 'Track Name' in df.columns:
        st.subheader("Top Tracks by Popularity")
        top_tracks = df[['Track Name', 'Popularity']].sort_values(by='Popularity', ascending=False).head(10)
        st.table(top_tracks)  # Display top 10 tracks in a table

    # then we create a section for Top Artists by Number of Tracks Liked
    if 'Artist Name(s)' in df.columns:
        st.subheader("Top Artists by Number of Tracks Liked")
        top_artists = df['Artist Name(s)'].value_counts().head(10)
        st.bar_chart(top_artists)  # Simple bar chart of most liked artists

    # we create a section for Mood Distribution using Valence
    if 'Valence' in df.columns:
        st.subheader("Mood Distribution (Valence)")
        plt.figure(figsize=(10,4))
        sns.histplot(df['Valence'].dropna(), bins=20, color='purple')
        plt.xlabel("Valence (Happiness)")
        plt.ylabel("Count")
        plt.tight_layout()  # Ensures plot fits nicely
        st.pyplot(plt)      # Display Matplotlib figure in Streamlit

    # we create a scatter plot for Energy vs Danceability
    if 'Danceability' in df.columns and 'Energy' in df.columns:
        st.subheader("Energy vs Danceability")
        plt.figure(figsize=(10,6))
        sns.scatterplot(
            data=df, x='Danceability', y='Energy',
            hue='Valence' if 'Valence' in df.columns else None,
            palette='viridis', alpha=0.7
        )
        plt.xlabel("Danceability")
        plt.ylabel("Energy")
        plt.tight_layout()
        st.pyplot(plt)

    # here we add a filter for artists to see their tracks specifically
    if 'Artist Name(s)' in df.columns:
        st.subheader("Filter by Artist")
        artists = df['Artist Name(s)'].unique()
        selected_artists = st.multiselect("Select Artists", artists)
        if selected_artists:
            df_filtered = df[df['Artist Name(s)'].isin(selected_artists)]
            st.write(f"Showing {len(df_filtered)} tracks for selected artists.")
            st.dataframe(df_filtered[['Track Name', 'Artist Name(s)', 'Popularity']].head(20))

    # here we can track additions over time if 'Added At' column exists
    if 'Added At' in df.columns:
        st.subheader("Tracks Added Over Time")
        df['Added At'] = pd.to_datetime(df['Added At'], errors='coerce')  # Convert to datetime
        df['Month'] = df['Added At'].dt.to_period('M')  # Aggregate by month
        monthly_adds = df.groupby('Month').size()
        st.line_chart(monthly_adds)  # Display as a line chart
