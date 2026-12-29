# Jalankan di folder yang sama dengan video:  python isi_suara.py
import subprocess, wave
from supertonic import TTS

VIDEO, HASIL = "lampu_di_rumah_kosong_720p.mp4", "lampu_bersuara.mp4"
NARATOR, KAKEK = "F1", "M2"   # pilihan suara: F1-F5, M1-M5
tts = TTS(auto_download=True)

# (durasi adegan dalam detik, [(suara, teks), ...])
ADEGAN = [
(25, [(NARATOR, "Rumah itu sudah kosong tiga tahun. Listriknya sudah diputus. Tapi setiap jam dua belas malam, lampunya menyala.")]),
(35, [(NARATOR, "Raka sudah mencatatnya selama sebelas malam. Tidak pernah terlambat, tidak pernah terlewat. Ibunya bilang itu cuma pantulan lampu jalan. Masalahnya, lampu jalan di sana sudah lama mati.")]),
(35, [(NARATOR, "Di malam kedua belas, ada yang baru. Sebuah bayangan. Bungkuk, pelan, dan berhenti tepat di tengah jendela. Lalu bayangan itu melambaikan tangan. Kepada Raka.")]),
(40, [(NARATOR, "Besoknya, Raka tidak menunggu di kamar. Kakinya gemetar, tapi rasa penasarannya lebih besar. Pintu depan tidak terkunci. Dari dalam tercium bau yang aneh untuk rumah kosong: teh hangat.")]),
(45, [(NARATOR, "Di sana duduk seorang kakek. Namanya Pak Wiryo, pemilik lama rumah ini. Setiap malam ia datang diam-diam dari panti di ujung kota."),
      (KAKEK, "Dulu istri saya selalu menyalakan lampu kalau saya pulang larut. Sekarang giliran saya. Siapa tahu dia mencari jalan pulang.")]),
(35, [(NARATOR, "Raka tidak tahu harus berkata apa. Jadi ia duduk saja. Malam itu, untuk pertama kalinya dalam tiga tahun, cangkir kedua tidak dibiarkan dingin.")]),
(35, [(NARATOR, "Sekarang, setiap jam dua belas, bukan hanya satu lampu yang menyala. Sebab kadang, orang yang kesepian tidak butuh dikasihani. Ia hanya butuh tahu ada yang melihat cahayanya.")]),
]

masukan, filter_, label, mulai, n = ["-i", VIDEO], [], [], 0, 0
for durasi, baris in ADEGAN:
    posisi = mulai + 0.8
    for suara, teks in baris:
        wav, _ = tts.synthesize(teks, voice_style=tts.get_voice_style(voice_name=suara), lang="id", speed=0.95)
        berkas = f"suara_{n}.wav"
        tts.save_audio(wav, berkas)
        with wave.open(berkas) as w:
            panjang = w.getnframes() / w.getframerate()
        n += 1
        masukan += ["-i", berkas]
        ms = int(posisi * 1000)
        filter_.append(f"[{n}:a]aresample=44100,adelay={ms}:all=1[s{n}]")
        label.append(f"[s{n}]")
        posisi += panjang + 0.8
    if posisi > mulai + durasi:
        print(f"Peringatan: suara adegan mulai detik {mulai} terlalu panjang")
    mulai += durasi

filter_.append("[0:a]volume=0.35[musik]")
filter_.append("[musik]" + "".join(label) + f"amix=inputs={n+1}:duration=first:normalize=0[a]")
subprocess.run(["ffmpeg", "-y", *masukan, "-filter_complex", ";".join(filter_),
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", HASIL], check=True)
print("Selesai:", HASIL)
