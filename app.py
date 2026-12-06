import random
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Pengacak Kelompok Belajar Mahasiswa",
    page_icon="🎓",
    layout="wide",
)

st.title("🎓 Pengacak Kelompok Belajar Mahasiswa")
st.caption(
    "Pembagian kelompok otomatis dari daftar nama dengan penomoran urut siklik (setelah 50 kembali ke 1)."
)


def nomor_urut_siklik(index_satu_berbasis: int, batas: int = 50) -> int:
    """Mengembalikan nomor urut 1..50; setelah 50 kembali ke 1."""
    return ((index_satu_berbasis - 1) % batas) + 1


def parse_daftar_nama(teks: str) -> list[str]:
    """Membersihkan dan mengubah input teks per baris menjadi daftar nama."""
    bersih = []
    for baris in teks.splitlines():
        nama = baris.strip()
        if nama:
            bersih.append(nama)
    return bersih


def bagi_kelompok(
    daftar_nama: list[str],
    jumlah_kelompok: int,
    acak: bool = True,
    seed: int | None = None,
) -> list[list[str]]:
    """Membagi daftar nama ke dalam sejumlah kelompok secara merata."""
    peserta = daftar_nama.copy()
    if acak:
        rng = random.Random(seed) if seed is not None else random.Random()
        rng.shuffle(peserta)

    kelompok = [[] for _ in range(jumlah_kelompok)]
    for idx, nama in enumerate(peserta):
        kelompok[idx % jumlah_kelompok].append(nama)
    return kelompok


with st.sidebar:
    st.header("⚙️ Pengaturan Kelompok")
    jumlah_kelompok = st.number_input(
        "Jumlah Kelompok", min_value=1, max_value=50, value=4, step=1
    )
    acak_nama = st.checkbox("Acak urutan nama sebelum dibagi", value=True)
    gunakan_seed = st.checkbox("Gunakan Seed (agar hasil bisa diulang)", value=False)
    seed_val = (
        st.number_input("Angka Seed", min_value=0, max_value=999999, value=42, step=1)
        if gunakan_seed
        else None
    )
    st.divider()
    st.info(
        "**Aturan No. Urut:**\n"
        "Nomor urut dihitung mulai dari **1** sampai **50**. "
        "Jika jumlah anggota melebihi 50, nomor otomatis kembali ke **1**."
    )

contoh_nama = "\n".join([f"Mahasiswa {i}" for i in range(1, 56)])

st.subheader("📝 Input Daftar Nama Mahasiswa")
col_in1, col_in2 = st.columns([3, 1])

with col_in1:
    input_teks = st.text_area(
        "Masukkan satu nama per baris",
        value=contoh_nama,
        height=220,
        help="Ketik atau tempel daftar nama mahasiswa, satu nama per baris.",
    )

with col_in2:
    file_csv = st.file_uploader("Atau unggah file (.csv / .txt)", type=["csv", "txt"])
    if file_csv is not None:
        konten = file_csv.read().decode("utf-8", errors="ignore")
        if file_csv.name.endswith(".csv"):
            df_upload = pd.read_csv(file_csv)
            kolom_pertama = df_upload.columns[0]
            input_teks = "\n".join(df_upload[kolom_pertama].dropna().astype(str).tolist())
        else:
            input_teks = konten

daftar_nama = parse_daftar_nama(input_teks)
st.write(f"**Total mahasiswa terdeteksi:** `{len(daftar_nama)}` orang")

if st.button("🎲 Acak & Buat Kelompok", type="primary"):
    if len(daftar_nama) == 0:
        st.warning("Daftar nama masih kosong. Silakan isi minimal 1 nama.")
    elif jumlah_kelompok > len(daftar_nama):
        st.warning(
            f"Jumlah kelompok ({jumlah_kelompok}) lebih banyak dari jumlah mahasiswa ({len(daftar_nama)}). "
            "Kurangi jumlah kelompok agar setiap kelompok memiliki anggota."
        )
    else:
        hasil_kelompok = bagi_kelompok(
            daftar_nama=daftar_nama,
            jumlah_kelompok=int(jumlah_kelompok),
            acak=acak_nama,
            seed=int(seed_val) if seed_val is not None else None,
        )

        st.success("Kelompok berhasil dibentuk!")
        st.subheader("📋 Hasil Pembagian Kelompok")

        counter_global = 0
        baris_export = []

        cols = st.columns(2)
        for i, anggota in enumerate(hasil_kelompok, start=1):
            with cols[(i - 1) % 2]:
                st.markdown(f"### Kelompok {i} ({len(anggota)} orang)")
                data_tabel = []
                for nama in anggota:
                    counter_global += 1
                    no_urut = nomor_urut_siklik(counter_global, batas=50)
                    data_tabel.append({"No. Urut": no_urut, "Nama Mahasiswa": nama})
                    baris_export.append(
                        {
                            "Kelompok": f"Kelompok {i}",
                            "No. Urut": no_urut,
                            "Nama Mahasiswa": nama,
                        }
                    )
                st.dataframe(
                    pd.DataFrame(data_tabel),
                    use_container_width=True,
                    hide_index=True,
                )

        df_hasil = pd.DataFrame(baris_export)
        csv_bytes = df_hasil.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Unduh Hasil Kelompok (CSV)",
            data=csv_bytes,
            file_name="hasil_kelompok_belajar.csv",
            mime="text/csv",
        )
