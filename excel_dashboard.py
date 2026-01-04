import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

st.set_page_config(page_title="Sağlayıcı Analiz Dashboard", layout="wide")

st.title("📊 Sağlayıcı Performans Dashboard")

# Excel dosyası yükleme
uploaded_file = st.file_uploader("Excel dosyanızı yükleyin", type=['xlsx', 'xls'])

if uploaded_file is not None:
    try:
        # Excel dosyasını oku
        df = pd.read_excel(uploaded_file)
        
        # Tarih kolonunu datetime formatına çevir
        df['Date'] = pd.to_datetime(df['Date'], format='%d-%m-%Y')
        
        # RTP hesaplama
        df['RTP'] = (df['Win'] / df['Stake'] * 100).round(2)
        
        # Sidebar - Filtreler
        st.sidebar.header("🔍 Filtreler")
        
        # Sağlayıcı seçimi
        saglacilar = ['Tümü'] + sorted(df['Sağlayıcı'].unique().tolist())
        secilen_saglayici = st.sidebar.selectbox("Sağlayıcı Seçin", saglacilar)
        
        # Tarih aralığı seçimi
        min_tarih = df['Date'].min().date()
        max_tarih = df['Date'].max().date()
        
        st.sidebar.subheader("Tarih Aralığı")
        baslangic_tarihi = st.sidebar.date_input("Başlangıç Tarihi", min_tarih, min_value=min_tarih, max_value=max_tarih)
        bitis_tarihi = st.sidebar.date_input("Bitiş Tarihi", max_tarih, min_value=min_tarih, max_value=max_tarih)
        
        # Kâr/Zarar filtresi
        kar_zarar = st.sidebar.radio("Kâr/Zarar Filtresi", ['Tümü', 'Kâr', 'Zarar'])
        
        # Filtreleme işlemleri
        filtered_df = df.copy()
        
        # Sağlayıcı filtresi
        if secilen_saglayici != 'Tümü':
            filtered_df = filtered_df[filtered_df['Sağlayıcı'] == secilen_saglayici]
        
        # Tarih filtresi
        filtered_df = filtered_df[
            (filtered_df['Date'].dt.date >= baslangic_tarihi) & 
            (filtered_df['Date'].dt.date <= bitis_tarihi)
        ]
        
        # Kâr/Zarar filtresi
        if kar_zarar == 'Kâr':
            filtered_df = filtered_df[filtered_df['Revenue'] > 0]
        elif kar_zarar == 'Zarar':
            filtered_df = filtered_df[filtered_df['Revenue'] < 0]
        
        # Ana metrikler
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Toplam Win", f"₺{filtered_df['Win'].sum():,.2f}")
        with col2:
            st.metric("Toplam Stake", f"₺{filtered_df['Stake'].sum():,.2f}")
        with col3:
            st.metric("Toplam Revenue", f"₺{filtered_df['Revenue'].sum():,.2f}")
        with col4:
            ortalama_rtp = filtered_df['RTP'].mean()
            st.metric("Ortalama RTP", f"{ortalama_rtp:.2f}%")
        
        st.markdown("---")
        
        # Grafikler
        if len(filtered_df) > 0:
            # Tarihe göre gruplama
            grafik_df = filtered_df.groupby('Date').agg({
                'Win': 'sum',
                'Stake': 'sum',
                'Revenue': 'sum',
                'Gamers': 'sum'
            }).reset_index()
            
            # Win Grafiği
            st.subheader("📈 Win Grafiği")
            fig_win = px.line(grafik_df, x='Date', y='Win', 
                             title='Günlük Win Değerleri',
                             labels={'Win': 'Win (₺)', 'Date': 'Tarih'})
            fig_win.update_traces(line_color='#00CC96')
            fig_win.update_layout(hovermode='x unified')
            st.plotly_chart(fig_win, use_container_width=True)
            
            # Stake Grafiği
            st.subheader("📊 Stake Grafiği")
            fig_stake = px.line(grafik_df, x='Date', y='Stake',
                               title='Günlük Stake Değerleri',
                               labels={'Stake': 'Stake (₺)', 'Date': 'Tarih'})
            fig_stake.update_traces(line_color='#636EFA')
            fig_stake.update_layout(hovermode='x unified')
            st.plotly_chart(fig_stake, use_container_width=True)
            
            # Revenue Grafiği
            st.subheader("💰 Revenue Grafiği")
            fig_revenue = px.line(grafik_df, x='Date', y='Revenue',
                                 title='Günlük Revenue Değerleri',
                                 labels={'Revenue': 'Revenue (₺)', 'Date': 'Tarih'})
            fig_revenue.update_traces(line_color='#EF553B')
            fig_revenue.update_layout(hovermode='x unified')
            st.plotly_chart(fig_revenue, use_container_width=True)
            
            st.markdown("---")
            
            # Detaylı veri tablosu
            st.subheader("📋 Detaylı Veri Tablosu")
            
            # Görüntüleme için tarihi formatlama
            display_df = filtered_df.copy()
            display_df['Date'] = display_df['Date'].dt.strftime('%d-%m-%Y')
            
            # Kolonları yeniden sırala
            display_df = display_df[['Sağlayıcı', 'Win', 'Stake', 'Revenue', 'Gamers', 'RTP', 'Date']]
            
            # Sayısal kolonları formatlama
            st.dataframe(
                display_df.style.format({
                    'Win': '₺{:,.2f}',
                    'Stake': '₺{:,.2f}',
                    'Revenue': '₺{:,.2f}',
                    'Gamers': '{:,.0f}',
                    'RTP': '{:.2f}%'
                }),
                use_container_width=True,
                height=400
            )
            
            # Özet istatistikler
            st.subheader("📊 Özet İstatistikler")
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Kayıt Sayısı:**", len(filtered_df))
                st.write("**Toplam Oyuncu:**", f"{filtered_df['Gamers'].sum():,.0f}")
                st.write("**En Yüksek Win:**", f"₺{filtered_df['Win'].max():,.2f}")
                st.write("**En Düşük Win:**", f"₺{filtered_df['Win'].min():,.2f}")
            
            with col2:
                st.write("**En Yüksek RTP:**", f"{filtered_df['RTP'].max():.2f}%")
                st.write("**En Düşük RTP:**", f"{filtered_df['RTP'].min():.2f}%")
                kar_sayisi = len(filtered_df[filtered_df['Revenue'] > 0])
                zarar_sayisi = len(filtered_df[filtered_df['Revenue'] < 0])
                st.write("**Kârlı Gün:**", kar_sayisi)
                st.write("**Zararlı Gün:**", zarar_sayisi)
                
        else:
            st.warning("Seçilen filtrelere uygun veri bulunamadı.")
            
    except Exception as e:
        st.error(f"Dosya okunurken bir hata oluştu: {str(e)}")
        st.info("Lütfen Excel dosyanızın şu kolonlara sahip olduğundan emin olun: Sağlayıcı, Win, Stake, Revenue, Gamers, Date")

else:
    st.info("👆 Lütfen analiz etmek için bir Excel dosyası yükleyin.")
    
    # Örnek veri formatı göster
    st.subheader("📝 Beklenen Excel Formatı:")
    ornek_data = {
        'Sağlayıcı': ['Sağlayıcı A', 'Sağlayıcı B'],
        'Win': [10000, 15000],
        'Stake': [12000, 16000],
        'Revenue': [-2000, -1000],
        'Gamers': [150, 200],
        'Date': ['01-01-2024', '02-01-2024']
    }
    st.table(pd.DataFrame(ornek_data))