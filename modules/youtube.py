import tempfile
import os
import yt_dlp


def download_audio(url: str) -> tuple[str, str]:
    """
    Scarica l'audio da un URL (YouTube, Vimeo, ecc.).
    Ritorna (path_file_temporaneo, nome_originale)
    """
    tmp_dir = tempfile.mkdtemp()
    output_template = os.path.join(tmp_dir, "%(title)s.%(ext)s")

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
        "quiet": True,
        "no_warnings": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        title = info.get("title", "audio")

    files = os.listdir(tmp_dir)
    if not files:
        raise FileNotFoundError("Download fallito: nessun file trovato")

    audio_path = os.path.join(tmp_dir, files[0])
    return audio_path, f"{title}.mp3"
