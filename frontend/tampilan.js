const info = document.getElementById('info');
const tabel = document.getElementById('isi-tabel');
const modal = document.getElementById('modal-1');
const tutupModal = document.getElementById('tutup-modal');
const teksBubble = document.getElementById('teks-bubble');
let DaftarTugas = [];

async function muatData() {
    try {
        const response = await fetch('https://4projek-automasideadline-production.up.railway.app/tugas');
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const data = await response.json();
        DaftarTugas = data.tugas;
        teksBubble.textContent = `halo Gatfan abangkuh, kamu memiliki ${data.jumlah_tugas} tugas`;
        tabel.innerHTML = '';
        data.tugas.forEach((tugas, idx) => {
            const row = document.createElement('tr');

            const matkul = document.createElement('td');
            matkul.className = 'border border-black bg-white';

            const nama_tugas = document.createElement('td');
            nama_tugas.className = 'border border-black bg-white';

            const deadline = document.createElement('td');
            deadline.className = 'border border-black bg-white';

            const aksi = document.createElement('td');
            aksi.className = 'border border-black bg-white justify-center text-center';

            const button = document.createElement('button');
            button.className = 'bg-blue-500 hover:bg-blue-600 text-white p-2 font-medium rounded';

            matkul.textContent = tugas.nama_mata_kuliah;
            nama_tugas.textContent = tugas.nama_tugas;
            deadline.textContent = tugas.deadline;
            button.textContent = 'Detail Tugas';
            button.type = 'button';

            aksi.appendChild(button);
            row.appendChild(matkul);
            row.appendChild(nama_tugas);
            row.appendChild(deadline);
            row.appendChild(aksi);
            tabel.appendChild(row);

            button.addEventListener('click', () => bukaModal(idx));
        });
    }
    catch (error) {
        info.textContent = 'Terjadi error : ' + error.message;
    }
}

async function bukaModal(idx) {
    const tugas = DaftarTugas[idx];
    document.getElementById('judul').textContent = tugas.nama_tugas;
    document.getElementById('deadline').textContent = tugas.deadline;
    document.getElementById('matkul').textContent = tugas.nama_mata_kuliah;
    document.getElementById('deskripsi').textContent = tugas.Deskripsi_pengerjaan;
    document.getElementById('saran').textContent = tugas.Saran_Pengerjaan;

    modal.classList.remove('hidden');
    tutupModal.addEventListener('click', () => ModalDitutup())
}

async function ModalDitutup() {
    modal.classList.add('hidden');
}

muatData();