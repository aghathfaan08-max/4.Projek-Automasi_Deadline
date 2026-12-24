const info = document.getElementById('info');
const tabel = document.getElementById('isi-tabel');

async function muatData() {
    try {
        const response = await fetch('https://4projek-automasideadline-production.up.railway.app/tugas');
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const data = await response.json();
        info.textContent = `Data berhasil dimuat, jumlah tugas : ${data.jumlah_tugas}`;
        tabel.innerHTML = '';
        data.tugas.forEach((tugas) => {
            const row = document.createElement('tr');
            const matkul = document.createElement('td');
            const nama_tugas = document.createElement('td');
            const deadline = document.createElement('td');
            const deskripsi = document.createElement('td');
            const saran = document.createElement('td');

            matkul.textContent = tugas.nama_mata_kuliah;
            nama_tugas.textContent = tugas.nama_tugas;
            deadline.textContent = tugas.deadline;
            deskripsi.textContent = tugas.Deskripsi_pengerjaan;
            saran.textContent = tugas.Saran_Pengerjaan;

            row.appendChild(matkul);
            row.appendChild(nama_tugas);
            row.appendChild(deadline);
            row.appendChild(deskripsi);
            row.appendChild(saran);
            tabel.appendChild(row);
        });
    }
    catch (error) {
        info.textContent = 'Terjadi error : ' + error.message;
    }
}

muatData();