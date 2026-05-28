import os
import shutil
import glob

def setup_ffmpeg():
    # If already on PATH, do nothing
    if shutil.which("ffmpeg") and shutil.which("ffprobe"):
        return None

    # Try to locate winget install path
    user_profile = os.environ.get("USERPROFILE")
    if user_profile:
        pattern = os.path.join(
            user_profile,
            "AppData",
            "Local",
            "Microsoft",
            "WinGet",
            "Packages",
            "Gyan.FFmpeg_*",
            "ffmpeg-*",
            "bin"
        )
        matches = glob.glob(pattern)
        if matches:
            bin_dir = matches[0]
            ffmpeg_exe = os.path.join(bin_dir, "ffmpeg.exe")
            ffprobe_exe = os.path.join(bin_dir, "ffprobe.exe")
            if os.path.isfile(ffmpeg_exe) and os.path.isfile(ffprobe_exe):
                # Add to PATH so yt-dlp, pydub and other child processes can find it
                os.environ["PATH"] = bin_dir + os.pathsep + os.environ["PATH"]
                return bin_dir
    return None

setup_ffmpeg()

import yt_dlp
from pydub import AudioSegment

DOWNLOAD_DIR = 'downloades'
os.makedirs(DOWNLOAD_DIR,exist_ok = True)

import tempfile

def download_youtube_audio(url :str) ->str:
    # Use system temp directory to avoid OneDrive file locking issues during download/post-processing
    temp_dir = tempfile.gettempdir()
    temp_output_path = os.path.join(temp_dir, "%(title)s.%(ext)s")
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": temp_output_path,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "wav",
                "preferredquality": "192",
            }
        ],
        "quiet": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        temp_filename = ydl.prepare_filename(info)
        temp_filename = os.path.splitext(temp_filename)[0] + ".wav"
        
    # Copy the finished WAV file to the local DOWNLOAD_DIR
    final_filename = os.path.join(DOWNLOAD_DIR, os.path.basename(temp_filename))
    shutil.copy2(temp_filename, final_filename)
    
    # Try to clean up the temp file
    try:
        os.remove(temp_filename)
    except Exception:
        pass
        
    return final_filename



def convert_to_wav(input_path: str) -> str:
    """Convert any audio/video file to WAV format using pydub."""
    output_path = os.path.splitext(input_path)[0] + "_converted.wav"
    audio = AudioSegment.from_file(input_path)
    audio = audio.set_channels(1).set_frame_rate(16000) #16khz
    audio.export(output_path, format="wav")
    return output_path



def chunk_audio(wav_path : str , chunk_minutes : int = 10) -> list:
    audio = AudioSegment.from_wav(wav_path)
    chunk_ms = chunk_minutes * 60 * 1000 

    chunks = []

    for i, start in enumerate(range(0,len(audio),chunk_ms)):
        chunk = audio[start : start + chunk_ms]
        chunk_path = f"{wav_path}_chunk_{i}.wav"
        chunk.export(chunk_path , format = "wav")

        chunks.append(chunk_path)
    
    return chunks

def process_input(source: str) -> list:
    if source.startswith("http://") or source.startswith("https://"):
        print("Detected YouTube URL. Downloading audio...")
        wav_path = download_youtube_audio(source)
    else:
        print("Detected local file. Converting to WAV...")
        wav_path = convert_to_wav(source)

    print("Chunking audio...")
    chunks = chunk_audio(wav_path)
    print(f"Audio ready — {len(chunks)} chunk(s) created.")
    return chunks


