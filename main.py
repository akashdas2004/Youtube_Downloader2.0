import tempfile
from fastapi import FastAPI
from fastapi.responses import JSONResponse, FileResponse
import yt_dlp
import uuid
import os

app = FastAPI()

# =========================
# DOWNLOAD DIRECTORY
# =========================
DOWNLOAD_DIR = tempfile.gettempdir()


# =========================
# HOME
# =========================
@app.get("/")
def home():
    return {
        "message": "YouTube Downloader API Running"
    }


# =========================
# VIDEO INFO
# =========================
@app.get("/info")
async def video_info(url: str):

    try:

        ydl_opts = {
            "quiet": True,
            "noplaylist": True
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:

            info = ydl.extract_info(
                url,
                download=False
            )

        return {
            "title": info.get("title"),
            "thumbnail": info.get("thumbnail"),
            "duration": info.get("duration"),
            "views": info.get("view_count"),
            "channel": info.get("uploader"),
            "upload_date": info.get("upload_date")
        }

    except Exception as e:

        return JSONResponse(
            status_code=500,
            content={
                "error": str(e)
            }
        )


# =========================
# GET ALL VIDEO + AUDIO FORMATS
# =========================
@app.get("/formats")
async def get_formats(url: str):

    try:

        ydl_opts = {
            "quiet": True,
            "noplaylist": True
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:

            info = ydl.extract_info(
                url,
                download=False
            )

        video_formats = []
        audio_formats = []

        for f in info["formats"]:

            filesize = f.get("filesize")

            if filesize:
                filesize = round(filesize / (1024 * 1024), 2)

            item = {
                "format_id": f.get("format_id"),
                "ext": f.get("ext"),
                "filesize_mb": filesize,
                "vcodec": f.get("vcodec"),
                "acodec": f.get("acodec")
            }

            # VIDEO FORMAT
            if f.get("vcodec") != "none":

                item["resolution"] = f.get("resolution")
                item["fps"] = f.get("fps")

                video_formats.append(item)

            # AUDIO FORMAT
            elif f.get("acodec") != "none":

                item["audio_quality"] = f.get("format_note")

                audio_formats.append(item)

        return {
            "title": info.get("title"),
            "thumbnail": info.get("thumbnail"),
            "video_formats": video_formats,
            "audio_formats": audio_formats
        }

    except Exception as e:

        return JSONResponse(
            status_code=500,
            content={
                "error": str(e)
            }
        )


# =========================
# DOWNLOAD VIDEO FORMAT
# =========================
@app.get("/download/video")
async def download_video(
    url: str,
    format_id: str
):

    try:

        file_id = str(uuid.uuid4())

        output_template = os.path.join(
            DOWNLOAD_DIR,
            f"{file_id}.%(ext)s"
        )

        ydl_opts = {
    "format": f"{format_id}+bestaudio/best",
    "cookiefile": "cookies.txt",
    "merge_output_format": "mp4",
    "outtmpl": output_template,
    "noplaylist": True,
}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:

            info = ydl.extract_info(
                url,
                download=True
            )

            downloaded_file = ydl.prepare_filename(info)

            final_file = os.path.splitext(
                downloaded_file
            )[0] + ".mp4"

        return FileResponse(
            path=final_file,
            media_type="video/mp4",
            filename=f"{info['title']}.mp4"
        )

    except Exception as e:

        return JSONResponse(
            status_code=500,
            content={
                "error": str(e)
            }
        )


# =========================
# DOWNLOAD AUDIO FORMAT
# =========================
@app.get("/download/audio")
async def download_audio(
    url: str,
    format_id: str
):

    try:

        file_id = str(uuid.uuid4())

        output_template = os.path.join(
            DOWNLOAD_DIR,
            f"{file_id}.%(ext)s"
        )

        ydl_opts = {
            "format": format_id,
            "outtmpl": output_template,
            "noplaylist": True,
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192"
                }
            ]
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:

            info = ydl.extract_info(
                url,
                download=True
            )

        final_file = os.path.join(
            DOWNLOAD_DIR,
            f"{file_id}.mp3"
        )

        return FileResponse(
            path=final_file,
            media_type="audio/mpeg",
            filename=f"{info['title']}.mp3"
        )

    except Exception as e:

        return JSONResponse(
            status_code=500,
            content={
                "error": str(e)
            }
        )