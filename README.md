# Semantic Search & Vector Database

## Project Information

**Nama Project:**

Semantic Search Kuliner Nusantara

**Tema Dataset:**

Makanan & Kuliner Nusantara (makanan berat, jajanan, minuman, dan sambal khas Indonesia)

**Deskripsi Singkat:**

Aplikasi backend berbasis **FastAPI**, **SentenceTransformers**, dan **Qdrant** untuk melakukan pencarian semantik (*semantic search*) terhadap informasi kuliner khas Nusantara. Pengguna dapat memasukkan query dalam bahasa natural (misalnya menggambarkan rasa, tekstur, bahan, atau suasana menikmati makanan/minuman) dan aplikasi akan mengembalikan daftar kuliner yang paling relevan berdasarkan kemiripan makna (*cosine similarity*), bukan sekadar kecocokan kata persis.

------------------------------------------------------

# Dataset

### Jumlah Data

`32` data kuliner Nusantara yang tersimpan pada file `data.json`.

### Kategori yang Digunakan

Terdapat **4 kategori** (masing-masing terdiri dari 8 data):

1. `makanan_berat` — Rendang, Soto Lamongan, Rawon, Gudeg, Pempek, Sate Madura, Nasi Liwet Solo, Coto Makassar
2. `jajanan` — Klepon, Martabak Manis, Pisang Goreng, Onde-onde, Serabi Solo, Lemper Ayam, Risoles Mayo, Kue Lumpur
3. `minuman` — Es Cendol Dawet, Wedang Jahe, Bajigur, Es Teler, Bandrek, Teh Talua, Es Doger, Bir Pletok
4. `sambal` — Sambal Matah, Sambal Terasi, Sambal Ijo Padang, Sambal Roa, Sambal Bawang, Sambal Dabu-dabu, Sambal Kacang, Sambal Andaliman

### Kenapa memilih dataset tersebut?

Kuliner Nusantara memiliki kekayaan deskripsi rasa, tekstur, bahan baku, cara pengolahan, dan daerah asal yang sangat beragam. Tema ini sangat cocok untuk menguji kemampuan *semantic search* karena pengguna sering kali mencari makanan dari ciri-cirinya (contoh: *"minuman hangat untuk hujan"*, *"camilan bulat isi gula cair"*, atau *"makanan ikan berkuah asam pedas"*) tanpa harus tahu nama hidangannya secara persis.

------------------------------------------------------

# Tech Stack

- **Python 3.12** — bahasa pemrograman utama
- **FastAPI** (`fastapi[standard]`) — framework web API beserta dokumentasi interaktif Swagger UI (`/docs`)
- **SentenceTransformers** (`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`) — model embedding multibahasa (mendukung Bahasa Indonesia) dengan dimensi vektor `384`
- **Qdrant** (`qdrant-client`) — vector database lokal persisten (`path="qdrant_data"`) dengan metrik `Distance.COSINE`
- **Pydantic** — validasi skema request dan response API

------------------------------------------------------

# Application Flow

```text
Dataset (data.json)
↓
Embedding (SentenceTransformer)
↓
Vector (384 dimensi)
↓
Qdrant (Collection: kuliner_nusantara)
```

Kemudian saat pencarian:

```text
User Query
↓
Embedding (SentenceTransformer)
↓
Qdrant Search (Cosine Similarity)
↓
Top-K Results
```

**Penjelasan:**

1. **Tahap Indexing (`POST /index`):** Aplikasi membaca seluruh 32 data dari `data.json`, mengambil teks deskripsi masing-masing kuliner, lalu mengubah setiap teks menjadi vektor numerik berdimensi 384 menggunakan model `paraphrase-multilingual-MiniLM-L12-v2`. Setiap vektor kemudian disimpan ke collection `kuliner_nusantara` di Qdrant sebagai `PointStruct` lengkap dengan `id` dan `payload` metadata.
2. **Tahap Pencarian (`POST /search`):** Ketika pengguna mengirim kalimat query dan nilai `top_k`, teks query tersebut diubah menjadi vektor 384 dimensi menggunakan model embedding yang sama. Qdrant lalu membandingkan vektor query terhadap seluruh vektor yang tersimpan menggunakan metrik *Cosine Similarity* (serta filter kategori jika disertakan) dan mengembalikan `top_k` dokumen dengan skor kemiripan tertinggi beserta teks, kategori, dan skornya.

------------------------------------------------------

# Embedding Model

Model yang digunakan:

```text
sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
```

### Menurut kalian, apa fungsi embedding model pada project ini?

Embedding model berfungsi mengubah teks berbahasa manusia (deskripsi kuliner di dataset maupun kalimat query dari pengguna) menjadi representasi angka dalam bentuk vektor berdimensi tetap (`384` angka desimal). Teks dengan makna yang mirip akan dipetakan ke posisi yang berdekatan di ruang vektor meskipun kata-kata yang digunakan berbeda, sehingga komputer dapat menghitung tingkat kemiripan maknanya secara matematis. Model ini juga mendukung Bahasa Indonesia sehingga cocok untuk dataset kuliner Nusantara.

------------------------------------------------------

# Vector Database

### Apa fungsi Qdrant pada aplikasi kalian?

Qdrant berfungsi sebagai penyimpanan khusus (*vector database*) untuk menyimpan vektor embedding hasil generasi model beserta metadata dokumennya secara persisten di folder lokal `qdrant_data/`. Selain menyimpan data, Qdrant juga menangani proses pencarian *nearest neighbor* menggunakan metrik `Distance.COSINE` serta mendukung filtering berdasarkan metadata (seperti `category`) dengan cepat dan terstruktur.

### Apa saja data yang kalian simpan di payload?

Setiap point di Qdrant menyimpan payload JSON berikut:

- `name`: nama hidangan/kuliner (contoh: `"Wedang Jahe"`)
- `origin`: daerah asal kuliner (contoh: `"Jawa Tengah"`)
- `category`: kategori kuliner (`makanan_berat`, `jajanan`, `minuman`, atau `sambal`)
- `text`: deskripsi lengkap kuliner yang diubah menjadi embedding

------------------------------------------------------

# API Endpoint

| Method | Endpoint | Deskripsi |
| --- | --- | --- |
| `GET` | `/health` | Mengecek status server, nama model embedding, dimensi vektor, dan jumlah dokumen yang sudah di-index di Qdrant |
| `POST` | `/index` | Membaca `data.json`, membuat ulang collection `kuliner_nusantara`, menghasilkan embedding, dan menyimpan seluruh point ke Qdrant |
| `POST` | `/search` | Melakukan pencarian semantik berdasarkan `query`, `top_k` (default `3`), dan filter opsional `category` |

### Cara Menjalankan Aplikasi

```bash
# 1. Buat & aktifkan virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 2. Install dependency
pip install -r requirements.txt

# 3. Jalankan server FastAPI
fastapi dev main.py
```

Buka dokumentasi interaktif Swagger UI di `http://127.0.0.1:8000/docs`, jalankan `POST /index` terlebih dahulu, lalu uji pencarian melalui `POST /search`.

------------------------------------------------------

# Example Request

`POST /search`

```json
{
  "query": "makanan kenyal berbahan ikan yang dinikmati dengan kuah asam pedas",
  "top_k": 3
}
```

------------------------------------------------------

# Example Response

```json
{
  "query": "makanan kenyal berbahan ikan yang dinikmati dengan kuah asam pedas",
  "top_k": 3,
  "category_filter": null,
  "results": [
    {
      "id": 5,
      "name": "Pempek",
      "origin": "Sumatera Selatan",
      "category": "makanan_berat",
      "text": "Pempek adalah makanan olahan daging ikan tenggiri dan tepung sagu khas Palembang yang digoreng kenyal lalu disiram kuah cuko asam manis pedas.",
      "score": 0.763
    },
    {
      "id": 2,
      "name": "Soto Lamongan",
      "origin": "Jawa Timur",
      "category": "makanan_berat",
      "text": "Soto Lamongan merupakan sup ayam berkuah kuning bening yang gurih, disajikan bersama soun, kol, telur rebus, dan taburan bubuk koya udang yang renyah.",
      "score": 0.6158
    },
    {
      "id": 12,
      "name": "Onde-onde",
      "origin": "Jawa Timur",
      "category": "jajanan",
      "text": "Onde-onde adalah kue goreng berbentuk bulat dari tepung ketan yang bagian luarnya penuh taburan biji wijen dan di dalamnya berisi pasta kacang hijau manis.",
      "score": 0.6124
    }
  ]
}
```

------------------------------------------------------

# Experiment 1 - Semantic Search

## Query 1

**Query:**

`minuman tradisional untuk menghangatkan badan saat cuaca dingin atau hujan`

**Top Result:**

- **Nama:** Wedang Jahe (`minuman`)
- **Text:** `"Wedang Jahe adalah minuman tradisional hangat berbahan dasar jahe bakar yang direbus bersama gula merah dan serai, cocok diminum saat malam hari atau cuaca hujan untuk menghangatkan tubuh."`

**Similarity Score:**

`0.6848`

**Menurut kalian apakah hasilnya relevan? Kenapa?**

Sangat relevan. Meskipun query tidak menyebut nama "Wedang Jahe" atau bahan "jahe", model mampu menangkap makna kebutuhan minuman tradisional hangat di saat cuaca dingin/hujan dan menempatkan Wedang Jahe di peringkat pertama dengan selisih skor cukup jauh dari hasil kedua (`0.5564`).

------------------------------------------------------

## Query 2

**Query:**

`makanan kenyal berbahan ikan yang dinikmati dengan kuah asam pedas`

**Top Result:**

- **Nama:** Pempek (`makanan_berat`)
- **Text:** `"Pempek adalah makanan olahan daging ikan tenggiri dan tepung sagu khas Palembang yang digoreng kenyal lalu disiram kuah cuko asam manis pedas."`

**Similarity Score:**

`0.763`

**Menurut kalian apakah hasilnya relevan? Kenapa?**

Sangat relevan. Query sama sekali tidak menyebut kata "Pempek", "Palembang", "tenggiri", ataupun "cuko", namun model berhasil menghubungkan makna tekstur kenyal berbahan ikan dan kuah asam pedas langsung ke Pempek dengan skor kemiripan tertinggi (`0.763`).

------------------------------------------------------

## Query 3

**Query:**

`camilan manis berbentuk bulat yang isinya gula cair pecah saat digigit`

**Top Result:**

- **Nama:** Klepon (`jajanan`)
- **Text:** `"Klepon adalah jajanan pasar berbentuk bola kecil berwarna hijau dari tepung ketan berisi gula merah cair yang pecah di mulut, lalu dibalut parutan kelapa segar."`

**Similarity Score:**

`0.6355`

**Menurut kalian apakah hasilnya relevan? Kenapa?**

Sangat relevan. Model memahami kesamaan makna antara "camilan manis berbentuk bulat" dengan "jajanan pasar berbentuk bola kecil" serta "gula cair pecah saat digigit" dengan "gula merah cair yang pecah di mulut" tanpa perlu kecocokan kata persis.

------------------------------------------------------

## Query 4

**Query:**

`sambal segar yang hanya diiris tipis dengan aroma wangi jeruk dan serai`

**Top Result:**

- **Nama:** Sambal Dabu-dabu (`sambal`)
- **Text:** `"Sambal Dabu-dabu adalah sambal segar khas Manado berisi potongan dadu tomat merah, cabai rawit, bawang merah, dan daun kemangi yang diberi perasan jeruk nipis untuk menemani ikan bakar."`

**Similarity Score:**

`0.6115`

**Menurut kalian apakah hasilnya relevan? Kenapa?**

Cukup relevan secara kategori dan karakteristik utama karena Sambal Dabu-dabu memang sambal segar mentah yang dipotong-potong dan diberi perasan jeruk. Namun, hasil ini belum sepenuhnya tepat terhadap target spesifik yang memakai serai dan irisan tipis (Sambal Matah). Ini menunjukkan embedding menangkap konsep besar (*sambal segar + jeruk*), tetapi bobot detail bahan tertentu seperti "serai" kadang kalah oleh kemiripan struktur kalimat secara keseluruhan.

------------------------------------------------------

## Query 5

**Query:**

`hidangan daging sapi yang dimasak lama sampai bumbunya meresap dan kering`

**Top Result:**

- **Nama:** Sate Madura (`makanan_berat`)
- **Text:** `"Sate Madura berupa potongan daging ayam atau kambing yang ditusuk dan dibakar di atas bara arang, kemudian disajikan dengan siraman bumbu kacang kental, kecap manis, dan irisan bawang merah."`

**Similarity Score:**

`0.722` *(catatan: Rendang berada tepat di peringkat ke-2 dengan skor `0.7009`)*

**Menurut kalian apakah hasilnya relevan? Kenapa?**

Sebagian relevan karena tetap mengembalikan hidangan utama berbahan daging dengan bumbu kental (`makanan_berat`), tetapi kurang tepat untuk posisi Top-1 karena target yang paling sesuai seharusnya **Rendang** (yang muncul di peringkat ke-2 dengan selisih skor tipis `0.0211`). Hal ini memperlihatkan bahwa model embedding kadang memberi bobot kuat pada kesamaan tema umum (*olahan daging berbumbu*), sehingga dokumen yang sangat mirip secara domain bisa bersaing ketat di peringkat atas.

------------------------------------------------------

# Experiment 2 - Top-K

Gunakan query yang sama.

### Query

`minuman tradisional untuk menghangatkan badan saat cuaca dingin atau hujan`

------------------------------------------------------

## Top-K = 1

Actual Result:

```json
[
  {
    "id": 18,
    "name": "Wedang Jahe",
    "category": "minuman",
    "text": "Wedang Jahe adalah minuman tradisional hangat berbahan dasar jahe bakar yang direbus bersama gula merah dan serai, cocok diminum saat malam hari atau cuaca hujan untuk menghangatkan tubuh.",
    "score": 0.6848
  }
]
```

------------------------------------------------------

## Top-K = 3

Actual Result:

```json
[
  {
    "id": 18,
    "name": "Wedang Jahe",
    "category": "minuman",
    "text": "Wedang Jahe adalah minuman tradisional hangat berbahan dasar jahe bakar yang direbus bersama gula merah dan serai, cocok diminum saat malam hari atau cuaca hujan untuk menghangatkan tubuh.",
    "score": 0.6848
  },
  {
    "id": 24,
    "name": "Bir Pletok",
    "category": "minuman",
    "text": "Bir Pletok adalah minuman herbal tradisional Betawi tanpa alkohol yang berwarna merah cerah dari kayu secang serta diperkaya aroma jahe, kapulaga, serai, dan pala.",
    "score": 0.5564
  },
  {
    "id": 22,
    "name": "Teh Talua",
    "category": "minuman",
    "text": "Teh Talua adalah minuman khas Minang berupa campuran kuning telur bebek atau ayam kampung yang dikocok hingga berbusa lalu diseduh dengan teh hitam panas, gula, dan perasan jeruk nipis.",
    "score": 0.5474
  }
]
```

------------------------------------------------------

## Top-K = 5

Actual Result:

```json
[
  {
    "id": 18,
    "name": "Wedang Jahe",
    "category": "minuman",
    "text": "Wedang Jahe adalah minuman tradisional hangat berbahan dasar jahe bakar yang direbus bersama gula merah dan serai, cocok diminum saat malam hari atau cuaca hujan untuk menghangatkan tubuh.",
    "score": 0.6848
  },
  {
    "id": 24,
    "name": "Bir Pletok",
    "category": "minuman",
    "text": "Bir Pletok adalah minuman herbal tradisional Betawi tanpa alkohol yang berwarna merah cerah dari kayu secang serta diperkaya aroma jahe, kapulaga, serai, dan pala.",
    "score": 0.5564
  },
  {
    "id": 22,
    "name": "Teh Talua",
    "category": "minuman",
    "text": "Teh Talua adalah minuman khas Minang berupa campuran kuning telur bebek atau ayam kampung yang dikocok hingga berbusa lalu diseduh dengan teh hitam panas, gula, dan perasan jeruk nipis.",
    "score": 0.5474
  },
  {
    "id": 21,
    "name": "Bandrek",
    "category": "minuman",
    "text": "Bandrek adalah minuman rempah panas khas pegunungan Sunda yang diracik dari jahe, gula merah, kayu manis, cengkih, dan daun pandan untuk membantu meredakan masuk angin.",
    "score": 0.5048
  },
  {
    "id": 19,
    "name": "Bajigur",
    "category": "minuman",
    "text": "Bajigur merupakan minuman hangat khas Sunda yang terbuat dari campuran santan, gula aren, sedikit jahe, dan aroma pandan sehingga terasa manis gurih menenangkan.",
    "score": 0.4671
  }
]
```

------------------------------------------------------

### Apa perubahan yang kalian lihat ketika nilai Top-K diperbesar?

Jumlah hasil yang dikembalikan bertambah sesuai nilai `top_k` (dari 1 menjadi 3 lalu 5), sementara urutan dan skor dokumen di peringkat atas tetap konsisten. Terlihat skor kemiripan terus menurun dari peringkat ke-1 (`0.6848`) hingga peringkat ke-5 (`0.4671`). Pada `top_k = 1`, kita hanya mendapatkan Wedang Jahe, sedangkan ketika dinaikkan ke `top_k = 5`, kandidat minuman hangat lain yang juga sangat cocok seperti **Bandrek** (`0.5048`) dan **Bajigur** (`0.4671`) ikut muncul.

### Apakah menambah Top-K selalu membuat hasil pencarian menjadi lebih baik?

Tidak selalu. Memperbesar `top_k` memang meningkatkan *recall* (peluang menemukan dokumen relevan lain yang tidak berada di peringkat pertama, seperti Bandrek dan Bajigur di atas). Namun, karena Qdrant selalu mengembalikan sejumlah `top_k` vektor terdekat meskipun skornya rendah, nilai `top_k` yang terlalu besar akan menurunkan *precision* dan mulai memasukkan hasil yang tidak relevan (noise) jika tidak dibatasi dengan `score_threshold`.

------------------------------------------------------

# Experiment 3 - Bad Retrieval

### Query

`minuman beralkohol yang memabukkan`

### Actual Results

```json
[
  {
    "id": 24,
    "name": "Bir Pletok",
    "category": "minuman",
    "text": "Bir Pletok adalah minuman herbal tradisional Betawi tanpa alkohol yang berwarna merah cerah dari kayu secang serta diperkaya aroma jahe, kapulaga, serai, dan pala.",
    "score": 0.5349
  },
  {
    "id": 18,
    "name": "Wedang Jahe",
    "category": "minuman",
    "text": "Wedang Jahe adalah minuman tradisional hangat berbahan dasar jahe bakar yang direbus bersama gula merah dan serai, cocok diminum saat malam hari atau cuaca hujan untuk menghangatkan tubuh.",
    "score": 0.4629
  },
  {
    "id": 22,
    "name": "Teh Talua",
    "category": "minuman",
    "text": "Teh Talua adalah minuman khas Minang berupa campuran kuning telur bebek atau ayam kampung yang dikocok hingga berbusa lalu diseduh dengan teh hitam panas, gula, dan perasan jeruk nipis.",
    "score": 0.3526
  }
]
```

### Similarity Score

- Peringkat 1 (`Bir Pletok`): `0.5349`
- Peringkat 2 (`Wedang Jahe`): `0.4629`
- Peringkat 3 (`Teh Talua`): `0.3526`

### Kenapa menurut kalian hasil tersebut kurang relevan?

Query secara eksplisit mencari **"minuman beralkohol yang memabukkan"**, tetapi hasil peringkat pertama yang dikembalikan justru **Bir Pletok** yang di deskripsinya jelas tertulis **"tanpa alkohol"** (minuman herbal rempah), diikuti Wedang Jahe dan Teh Talua yang juga sama sekali tidak mengandung alkohol. Makna hasil ini justru bertolak belakang dengan maksud pencarian pengguna.

### Menurut kalian apa yang mungkin menyebabkan hasil tersebut?

Ada dua penyebab utama:

1. **Keterbatasan model embedding dalam memahami negasi:** Model *dense embedding* cenderung memetakan kata *"Bir"* dan *"alkohol"* pada frasa *"Bir Pletok ... tanpa alkohol"* agar tetap berdekatan di ruang vektor dengan query *"minuman beralkohol"*, karena bobot kata negasi *"tanpa"* tidak membalik arah vektor secara tegas.
2. **Data di luar cakupan dataset (*out-of-domain*) tanpa batas skor minimum:** Dataset tidak memiliki data minuman beralkohol sama sekali, tetapi pencarian Top-K di vector database tetap memaksa mengembalikan 3 tetangga terdekat dari kategori `minuman` meskipun tidak ada yang benar-benar cocok.

------------------------------------------------------

# Personal Reflection

> *Catatan: Bagian berikut merupakan draf refleksi awal berdasarkan hasil eksperimen yang dijalankan—silakan tinjau dan sesuaikan kembali dengan pengalaman pribadi Anda sebelum mengumpulkan tugas.*

### 1. Sebelum mengerjakan tugas ini, bagaimana kalian membayangkan sebuah search engine bekerja? Apakah ada perbedaan setelah mempelajari semantic search?

Sebelumnya saya membayangkan mesin pencari hanya mencocokkan kata kunci (*keyword matching*) seperti operator `LIKE` di SQL atau mencari kemunculan kata yang sama persis di dokumen. Setelah mempelajari semantic search, saya melihat bahwa pencarian modern bisa memahami maksud kalimat menggunakan representasi vektor (embedding), sehingga kata yang berbeda tetapi bermakna serupa tetap bisa ditemukan.

### 2. Menurut kalian apa perbedaan terbesar antara keyword search dan semantic search?

Perbedaan terbesarnya adalah cara mengukur kecocokan: *keyword search* bergantung pada kesamaan teks/leksikal secara harfiah, sedangkan *semantic search* membandingkan kedekatan makna di ruang vektor. Karena itu, semantic search lebih tangguh terhadap sinonim dan parafrase, meski di sisi lain bisa keliru pada detail negasi atau kata kunci eksak seperti nama kode tertentu.

### 3. Menurut kalian apa fungsi embedding di dalam semantic search?

Embedding berperan sebagai penerjemah dari teks menjadi angka (vektor) yang menyimpan informasi semantik. Tanpa embedding, komputer tidak bisa menghitung jarak kemiripan makna antara kalimat query dan dokumen dataset.

### 4. Kenapa embedding tidak cukup hanya disimpan di list Python jika jumlah data menjadi sangat banyak?

Jika hanya disimpan di list Python, setiap pencarian harus menghitung cosine similarity satu per satu ke seluruh data (*linear scan* `O(N)`), yang akan sangat lambat dan memakan RAM besar ketika data mencapai ratusan ribu atau jutaan. Selain itu, list Python hilang saat program dimatikan. Vector database seperti Qdrant menyediakan penyimpanan persisten, indeks pencarian vektor cepat (ANN seperti HNSW), dan dukungan filter metadata secara efisien.

### 5. Bagian project mana yang paling sulit kalian pahami?

Bagian yang paling menantang untuk dipahami adalah bagaimana model embedding menentukan skor kemiripan ketika dua kalimat terlihat sangat mirip di mata manusia, namun skornya bisa kalah tipis dari dokumen lain (seperti Rendang yang berada tepat di bawah Sate Madura) atau ketika kata negasi seperti *"tanpa alkohol"* tetap menghasilkan skor tinggi pada query *"beralkohol"*.

### 6. Bagian kode mana yang paling banyak dibantu oleh AI?

Bagian yang paling banyak dibantu AI adalah penyusunan struktur endpoint FastAPI dengan `lifespan` untuk memuat model SentenceTransformer dan QdrantClient secara bersih, penggunaan API `query_points` di `qdrant-client` terbaru, validasi schema Pydantic, serta penyusunan skrip pengujian otomatis untuk eksperimen.

### 7. Jelaskan dengan bahasa kalian sendiri bagaimana bagian kode tersebut bekerja.

Saat server FastAPI mulai berjalan, fungsi `lifespan` memuat model `paraphrase-multilingual-MiniLM-L12-v2` sekali saja ke memori dan membuka penyimpanan lokal Qdrant di folder `qdrant_data`. Ketika endpoint `POST /index` dipanggil, aplikasi membaca `data.json`, mengubah semua field `text` menjadi daftar vektor 384 dimensi dengan `model.encode()`, membuat collection Qdrant dengan metrik `COSINE`, lalu menyimpan setiap vektor beserta payload (`name`, `origin`, `category`, `text`) melalui `client.upsert()`. Saat `POST /search` dipanggil, query pengguna di-encode menjadi vektor, lalu `client.query_points()` mencari `top_k` point dengan skor cosine tertinggi (beserta filter kategori jika diberikan) dan mengembalikannya sebagai JSON terstruktur.

### 8. Menurut kalian, aplikasi semantic search yang kalian buat bisa dikembangkan menjadi aplikasi apa jika project ini dilanjutkan?

Aplikasi ini dapat dikembangkan menjadi **Asisten Rekomendasi Kuliner Nusantara** (misalnya membantu wisatawan mencari makanan daerah sesuai selera, cuaca, atau pantangan bahan), atau ditingkatkan menjadi sistem **RAG (Retrieval-Augmented Generation)** dengan menambahkan LLM setelah tahap retrieval Qdrant serta fitur *hybrid search* (menggabungkan keyword + semantic) dan `score_threshold` agar hasil pencarian semakin akurat.

------------------------------------------------------

# AI Usage

### AI tools yang digunakan

Antigravity (AI Coding Assistant)

### AI digunakan untuk membantu bagian apa?

- Merancang struktur project FastAPI (`main.py`), skema Pydantic, integrasi Qdrant (`query_points`), dan `.gitignore`.
- Membantu menyusun ide variasi dataset 32 kuliner Nusantara dalam 4 kategori (`data.json`).
- Menjalankan server lokal, melakukan pengujian endpoint (`GET /health`, `POST /index`, `POST /search`), serta mengumpulkan output aktual untuk eksperimen Top-K dan Bad Retrieval.
- Menyusun draf dokumentasi `README.md`.

### Bagian apa yang kalian ubah atau tentukan sendiri setelah mendapatkan hasil dari AI?

- Menentukan lokasi project terpisah (`/home/musuko/Projects/tugas-semantic-search`), tema dataset **Makanan & Kuliner Nusantara** dengan 4 kategori (`makanan_berat`, `jajanan`, `minuman`, `sambal`), serta meninjau dan menyesuaikan hasil eksperimen, analisis, dan refleksi pribadi agar sesuai dengan pemahaman sendiri sebelum di-push ke GitHub.
