from pathlib import Path
import json
import joblib
import pandas as pd
import streamlit as st
import altair as alt

st.set_page_config(page_title="Student Success | Jaya Jaya Institut", page_icon="🎓", layout="wide")
BASE = Path(__file__).resolve().parent
st.markdown("""
<style>
.stApp {background:#F3F8FC;}
.block-container {max-width:1180px;padding-top:2.2rem;padding-bottom:2.5rem}
[data-testid="stHeader"] {background:transparent}
.hero {background:linear-gradient(120deg,#174C73,#327EAD);color:white;padding:26px 30px;border-radius:18px;margin-bottom:16px;}
.hero h1 {color:white;margin:0;font-size:2.05rem;letter-spacing:-.025em}
.hero p {color:#DCEFFE;margin:7px 0 0;font-size:1rem;line-height:1.45}
.kicker {text-transform:uppercase;letter-spacing:.1em;color:#D0EBFB;font-size:.75rem;font-weight:650;margin-bottom:6px}
[data-testid="stMetric"] {background:white;border:1px solid #D8E6F1;border-radius:12px;padding:14px}
[data-testid="stMetricLabel"] {color:#315F80}
[data-testid="stForm"] {background:white;border:1px solid #D8E6F1;border-radius:16px;padding:20px}
.stButton>button,.stFormSubmitButton>button {border-radius:10px;font-weight:650}
</style>
<div class="hero"><div class="kicker">Jaya Jaya Institut</div><h1>Student Success Analytics</h1><p>Simulasi pola status studi pada akhir semester pertama</p></div>
""", unsafe_allow_html=True)

def asset(folder, filename):
    nested = BASE / folder / filename
    return nested if nested.exists() else BASE / filename

def show_dashboard():
    data = pd.read_csv(asset("data", "dashboard_aggregates.csv"))
    overall = data.loc[data.factor.eq("Overall")].iloc[0]
    st.subheader("Business Dashboard | Retensi mahasiswa")
    st.caption("Dataset historis, n = 4.424. Status pada waktu pencatatan; bukan tingkat tahunan.")
    a,b,c,d,e=st.columns(5)
    a.metric("Mahasiswa",f"{overall.total:,}")
    b.metric("Dropout",f"{overall.dropout:,}")
    c.metric("Proporsi dropout",f"{overall.dropout_rate:.2%}")
    d.metric("Graduate",f"{overall.graduate:,}")
    e.metric("Enrolled",f"{overall.enrolled:,}")
    choices={"Program_studi":"Program studi","Kelompok_kelulusan_sem1":"Kelulusan unit semester 1","Biaya_kuliah":"Status biaya kuliah","Beasiswa":"Beasiswa","Jadwal":"Jadwal studi","Status_debitur":"Status debitur"}
    factor=st.selectbox("Analisis faktor",list(choices),format_func=lambda x:choices[x])
    subset=data.loc[data.factor.eq(factor)].copy()
    subset["label"]=subset.apply(lambda r:f"{r['group']} (n={r['total']:,})",axis=1)
    subset["rate_label"]=subset.dropout_rate.map(lambda x:f"{x:.2%}")
    subset["Ukuran kelompok"] = subset.total.map(lambda n: "n < 100 (sampel kecil)" if n < 100 else "n ≥ 100")
    st.markdown("#### Proporsi dropout berdasarkan "+choices[factor])
    chart=alt.Chart(subset).mark_bar(color="#438DBF",cornerRadiusEnd=4).encode(
        x=alt.X("dropout_rate:Q",title="Proporsi dropout",scale=alt.Scale(domain=[0,1.10]),axis=alt.Axis(format="%")),
        y=alt.Y("label:N",title=None,sort=alt.SortField("dropout_rate",order="descending"),axis=alt.Axis(labelLimit=380)),
        color=alt.Color("Ukuran kelompok:N",scale=alt.Scale(domain=["n ≥ 100","n < 100 (sampel kecil)"],range=["#438DBF","#A8BBCA"]),legend=alt.Legend(title=None)),
        tooltip=[alt.Tooltip("group:N",title="Kelompok"),alt.Tooltip("total:Q",title="Total"),alt.Tooltip("dropout:Q",title="Dropout"),alt.Tooltip("dropout_rate:Q",title="Proporsi",format=".2%")])
    rule=alt.Chart(pd.DataFrame({"baseline":[overall.dropout_rate]})).mark_rule(color="#174C73",strokeDash=[5,4]).encode(x="baseline:Q")
    labels=alt.Chart(subset).mark_text(align="left",dx=4,color="#174C73").encode(x="dropout_rate:Q",y=alt.Y("label:N",sort=alt.SortField("dropout_rate",order="descending")),text="rate_label:N")
    st.altair_chart((chart+rule+labels).properties(height=max(190, len(subset)*32)),use_container_width=True)
    st.caption("Garis putus-putus = proporsi keseluruhan 32,12%. Jumlah sampel kecil perlu ditafsirkan hati-hati.")
    col1,col2=st.columns(2)
    with col1:
        st.markdown("#### Perbandingan status")
        long=subset.melt(id_vars=["group","total"],value_vars=["dropout","enrolled","graduate"],var_name="status",value_name="jumlah")
        long["proporsi"]=long.jumlah/long.total
        st.altair_chart(alt.Chart(long).mark_bar().encode(
            x=alt.X("proporsi:Q",stack="zero",axis=alt.Axis(format="%"),title="Proporsi status"),
            y=alt.Y("group:N",title=None),
            color=alt.Color("status:N",scale=alt.Scale(domain=["dropout","enrolled","graduate"],range=["#22577A","#A6CFE4","#58A6B1"]),title="Status"),
            tooltip=["group","status","jumlah",alt.Tooltip("proporsi:Q",format=".1%")]
        ).properties(height=max(160,len(subset)*25)),use_container_width=True)
    with col2:
        st.markdown("#### Indikator utama")
        st.write("**91,64%** dropout pada kelompok 0% unit lulus semester pertama, dibanding 8,74% pada kelompok yang lulus semua unit.")
        st.write("**86,55%** pada kelompok biaya kuliah belum mutakhir, dibanding 24,74% pada kelompok mutakhir.")
        st.write("**50,75%** pada Management (evening), dengan 136 dropout dari 268 mahasiswa.")
        st.write("**62,03%** pada kelompok Debtor (312/503), dibanding 28,28% pada Non-Debtor (1.109/3.921).")
        st.write("**38,71%** tanpa beasiswa vs 12,19% dengan beasiswa; **42,86%** malam vs 30,80% siang.")
        st.caption("Hubungan statistik tidak membuktikan penyebab. Gunakan untuk merencanakan layanan dukungan agregat.")
    st.caption("Sumber: Dicoding Students' Performance. Data agregat; bukan data pemantauan langsung.")

view=st.sidebar.radio("Navigasi",["Simulasi akademik","Business Dashboard"],index=1 if st.query_params.get("view")=="dashboard" else 0)
if view=="Business Dashboard":
    st.query_params["view"]="dashboard"
    show_dashboard()
    st.stop()
elif st.query_params.get("view")=="dashboard":
    del st.query_params["view"]

@st.cache_resource
def load_artifact():
    with asset("model","model_metadata.json").open(encoding="utf-8") as f:
        config=json.load(f)
    pipeline=joblib.load(asset("model","dropout_pipeline.joblib"))
    return pipeline,config

try:
    model,meta=load_artifact()
except Exception as exc:
    st.error(f"Model belum dapat dimuat. Pastikan folder model dan versi dependensi sesuai. Detail: {exc}")
    st.stop()

st.info("Prototipe edukasi dengan data sintetis/contoh tanpa identitas. Skor bukan keputusan akademik, dan tidak boleh dipakai untuk membatasi hak mahasiswa. Informasi semester pertama harus sudah tersedia.")
tab_sim,tab_evaluasi=st.tabs(["Simulasi akademik","Tentang model"])
with tab_sim:
    left,right=st.columns([1.25,1],gap="large")
    labels={
        "Previous_qualification_grade":"Nilai kualifikasi sebelumnya (0–200)",
        "Admission_grade":"Nilai penerimaan (0–200)",
        "Curricular_units_1st_sem_credited":"Unit yang diakui",
        "Curricular_units_1st_sem_enrolled":"Unit yang diambil",
        "Curricular_units_1st_sem_evaluations":"Jumlah evaluasi",
        "Curricular_units_1st_sem_approved":"Unit yang lulus",
        "Curricular_units_1st_sem_grade":"Rata-rata nilai semester 1 (0–20)",
        "Curricular_units_1st_sem_without_evaluations":"Unit tanpa evaluasi",
    }
    float_features={"Previous_qualification_grade","Admission_grade","Curricular_units_1st_sem_grade"}
    examples={
        "Contoh akademik kuat":[145,145,0,6,6,6,14,0],
        "Contoh membutuhkan dukungan":[110,115,0,6,7,2,8,1],
        "Contoh sedang":[125,125,0,6,8,4,11,0],
    }
    with left:
        st.subheader("Informasi akademik")
        st.caption("Pilih skenario fiktif, lalu sesuaikan nilai. Tidak ada nama, nomor induk, demografi, atau data keuangan.")
        scenario=st.selectbox("Skenario contoh",list(examples),index=2)
        # Key per skenario membuat preset berubah konsisten.
        with st.form("academic_form"):
            cols=st.columns(2)
            values={}
            for i,feature in enumerate(meta["features"]):
                rng=meta["ranges"][feature]
                val=examples[scenario][i]
                with cols[i%2]:
                    if feature in float_features:
                        minval=0.0
                        maxval=20.0 if feature.endswith("_grade") and "sem" in feature else 200.0
                        values[feature]=st.number_input(labels[feature],min_value=minval,max_value=maxval,value=float(val),step=0.1,key=f"{scenario}_{feature}")
                    else:
                        values[feature]=st.number_input(labels[feature],min_value=0,max_value=int(rng["max"]),value=int(val),step=1,key=f"{scenario}_{feature}")
            submitted=st.form_submit_button("Analisis skenario",type="primary",use_container_width=True)
        if submitted:
            if values["Curricular_units_1st_sem_approved"]>values["Curricular_units_1st_sem_enrolled"]:
                st.warning("Unit lulus tidak boleh melebihi unit yang diambil dalam skenario ini.")
                st.session_state.pop("result",None)
            else:
                row=pd.DataFrame([values],columns=meta["features"])
                st.session_state["result"]={"prob":model.predict_proba(row)[0].tolist(),"scenario":scenario,
                                            "outside": any(not meta["ranges"][f]["min"]<=values[f]<=meta["ranges"][f]["max"] for f in meta["features"])}
    with right:
        st.subheader("Hasil simulasi")
        result=st.session_state.get("result")
        if result is None or result["scenario"]!=scenario:
            st.markdown("Pilih skenario dan tekan **Analisis skenario** untuk melihat kelas prediksi dan dua skor model.")
        else:
            prob=dict(zip(meta["classes"], result["prob"]))
            labels_id={"Dropout":"Dropout","Graduate":"Graduate (lulus)"}
            predicted="Dropout" if prob["Dropout"]>=meta["threshold"] else "Graduate"
            st.markdown("#### Kelas prediksi: **"+predicted+"**")
            st.caption(f"Ambang keputusan: {meta['threshold']:.2%} (dipilih dari OOF training). Kelas Graduate bukan jaminan kelulusan.")
            st.metric("Skor model untuk kelas Dropout",f"{prob['Dropout']:.1%}")
            st.caption("Skor model bukan peluang kejadian terkalibrasi. Enrolled tidak dilatih sebagai kelas; hasil hanya klasifikasi biner untuk skenario fiktif.")
            for key in ["Dropout","Graduate"]:
                st.write(f"**{labels_id[key]}:** {prob[key]:.1%}")
                st.progress(float(prob[key]))
            if result["outside"]:
                st.warning("Salah satu nilai di luar rentang data pelatihan; hasil kurang dapat diandalkan.")
            st.markdown("#### Tindak lanjut yang aman")
            st.write("Tinjau kebutuhan bimbingan belajar, akses konsultasi akademik, dan dukungan studi secara sukarela. Gunakan informasi aktual, bukan skor ini, untuk membicarakan kebutuhan dukungan.")
with tab_evaluasi:
    st.subheader("Evaluasi model")
    st.write(f"Model: **{meta['model']}** · Cutoff fitur: akhir semester pertama · 2 kelas (Dropout vs Graduate)")
    metrics=meta["metrics"]
    a,b,c,d=st.columns(4)
    a.metric("Accuracy",f"{metrics['Accuracy']:.1%}")
    b.metric("Recall Dropout",f"{metrics['Dropout recall']:.1%}")
    c.metric("F1 Dropout",f"{metrics['Dropout F1']:.1%}")
    d.metric("Average Precision",f"{metrics['Dropout AP']:.3f}")
    p,q=st.columns(2)
    p.metric("Precision Dropout",f"{metrics['Dropout precision']:.2%}")
    q.metric("ROC-AUC",f"{metrics['ROC AUC']:.4f}")
    st.caption(f"Threshold: {meta['threshold']:.6f} | 2.904 data latih, 726 data uji, 794 Enrolled terpisah.")
    st.dataframe(pd.DataFrame(meta["cv_results"]).round(4),hide_index=True,use_container_width=True)
    st.markdown("#### Confusion matrix (data uji)")
    st.dataframe(pd.DataFrame(meta["confusion_matrix"],index=["Aktual Graduate","Aktual Dropout"],columns=["Prediksi Graduate","Prediksi Dropout"]))
    st.markdown("#### Simulasi Enrolled (tanpa outcome final)")
    n1,n2=st.columns(2)
    n1.metric("Ditandai Dropout",meta["enrolled_summary"]["Dropout"])
    n2.metric("Ditandai Graduate",meta["enrolled_summary"]["Graduate"])
    st.caption("Hasil simulasi 794 catatan, bukan dropout atau kelulusan aktual.")
    st.markdown("#### Kontribusi prediktif")
    imp=pd.DataFrame(meta["importance"]).sort_values("mean_ap_decrease",ascending=False)
    st.dataframe(imp.round(4),hide_index=True,use_container_width=True)
    st.write("**Keterbatasan:** tanpa tanggal kejadian dan validasi eksternal, hasil tidak membuktikan prediksi prospektif. Model tidak menggunakan demografi atau status finansial; evaluasi keadilan dan validasi dengan data baru tetap diperlukan. Jangan gunakan untuk memutuskan penerimaan, kelulusan, bantuan finansial, pembatasan akses, atau hukuman.")
    st.caption("Sumber: dataset publik Dicoding Students' Performance. Proyek pembelajaran, bukan sistem operasional institusi.")
