# -*- coding: utf-8 -*-

import sys
from pathlib import Path

from openai import OpenAI

# OpenAI API anahtarı (buraya kendi anahtarını yaz)
OPENAI_API_KEY = ""

# OpenAI model ayarları
AUDIO_MODEL = "gpt-4o-mini-transcribe"
CHAT_MODEL = "gpt-4o-mini"

# Desteklenen ses dosyası uzantıları
AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".webm"}

# Script'in bulunduğu klasör
SCRIPT_DIR = Path(__file__).resolve().parent


def find_audio_file(folder: Path) -> Path:
    """Klasördeki ses dosyasını bulur."""
    files = sorted(
        f for f in folder.iterdir()
        if f.is_file() and f.suffix.lower() in AUDIO_EXTENSIONS
    )
    if not files:
        raise FileNotFoundError(f"Ses dosyası bulunamadı: {folder}")
    if len(files) > 1:
        print(f"Birden fazla ses dosyası var, kullanılan: {files[0].name}")
    return files[0]


def transcribe_audio(client: OpenAI, audio_path: Path) -> str:
    """Ses dosyasını OpenAI ile metne çevirir."""
    with open(audio_path, "rb") as f:
        return client.audio.transcriptions.create(
            model=AUDIO_MODEL,
            file=f,
            response_format="text",
        )


def create_minutes(client: OpenAI, transcript: str) -> str:
    """Transkriptten toplantı tutanağı üretir."""
    response = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "Transkriptlerden toplantı tutanağı hazırla. "
                    "Çıktı markdown formatında olsun, kod bloğu kullanma."
                ),
            },
            {
                "role": "user",
                "content": (
                    "Aşağıdaki transkriptten markdown tutanak yaz. Şunları ekle:\n"
                    "- özet (katılımcılar, yer, tarih)\n"
                    "- tartışma noktaları\n"
                    "- çıkarımlar\n"
                    "- sorumlularıyla birlikte yapılacaklar\n\n"
                    f"Transkript:\n{transcript}"
                ),
            },
        ],
    )
    return response.choices[0].message.content.strip()


def save_markdown(path: Path, content: str) -> None:
    """İçeriği markdown dosyası olarak kaydeder."""
    path.write_text(content, encoding="utf-8")
    print(f"Kaydedildi: {path}")


def main() -> None:
    if not OPENAI_API_KEY:
        sys.exit("Hata: OPENAI_API_KEY tanımlı değil.")

    client = OpenAI(api_key=OPENAI_API_KEY)

    # Ses dosyası yolu: argüman verilmişse onu, yoksa klasördeki dosyayı kullan
    if len(sys.argv) > 1:
        audio_path = Path(sys.argv[1])
        if not audio_path.is_absolute():
            audio_path = SCRIPT_DIR / audio_path
    else:
        audio_path = find_audio_file(SCRIPT_DIR)

    if not audio_path.exists():
        sys.exit(f"Hata: Dosya bulunamadı: {audio_path}")

    output_dir = audio_path.parent
    name = audio_path.stem

    # Transkribe et ve markdown olarak kaydet
    print(f"İşleniyor: {audio_path.name}")
    transcript = transcribe_audio(client, audio_path)
    save_markdown(output_dir / f"{name}_transkript.md", f"# Transkript\n\n{transcript}")

    # Tutanak oluştur ve kaydet
    minutes = create_minutes(client, transcript)
    save_markdown(output_dir / f"{name}_tutanak.md", minutes)

    print("Tamamlandı.")


if __name__ == "__main__":
    main()
