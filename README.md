<div align="center">

# 🎵 YouTube Music Lyrics API

### Search Music • Fetch Lyrics • Sync Every Line

An asynchronous REST API built with **FastAPI** and **YouTube Music InnerTube**.

Search tracks and retrieve lyrics in synchronized (`LRC`), plain text, or structured (`JSON`) formats.

<br/>

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Framework-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![YouTube Music](https://img.shields.io/badge/YouTube_Music-API-FF0000?style=for-the-badge&logo=youtubemusic&logoColor=white)](https://music.youtube.com/)
[![License](https://img.shields.io/badge/License-MIT-white?style=for-the-badge&logo=opensourceinitiative&logoColor=black)](LICENSE)

<br/>

[Overview](#-overview) •
[Features](#-features) •
[Installation](#-installation) •
[Endpoints](#-api-endpoints) •
[Examples](#-usage-examples) •
[Errors](#-error-handling)

<br/>

</div>

---

## 📖 Overview

**YouTube Music Lyrics API** is an unofficial REST API wrapper built with FastAPI.

It uses YouTube Music InnerTube clients to search for music tracks and retrieve their available lyrics.

The API supports multiple response formats, allowing developers to integrate lyrics into music players, Discord bots, applications, and other projects.

### ⚡ How It Works

```mermaid
flowchart TD
    A["👤 Client Application"] --> B["🌐 FastAPI"]
    B --> C{"Request Type"}

    C -->|Search| D["WEB_REMIX /search"]
    D --> D1["Songs Filter + General Fallback"]
    D1 --> D2["Parse & Split Artists + Fuzzy Rank"]
    D2 --> J["JSON Response"]

    C -->|Lyrics| E{"Has videoId?"}
    E -->|No| E1["WEB_REMIX /search"]
    E1 --> E2["Rank Studio Candidates (up to 5)"]
    E2 --> E3["WEB_REMIX /next"]
    E -->|Yes| E3
    E3 --> E4["Extract Metadata & MPLYt browseId"]
    E4 --> E5["ANDROID_MUSIC /browse"]
    E5 --> E6["Parse timedLyricsData"]
    E6 --> K{"Output Format"}
    K -->|Default| L["LRC + Plain"]
    K -->|JSON| M["Structured Lyrics"]
    K -->|LRC| N["Timestamped Lyrics"]
    K -->|Plain| O["Text Lyrics"]
    L --> J
    M --> J
    N --> J
    O --> J

    C -->|Health| F["Health Checker (5s timeout)"]
    F --> F1["WEB_REMIX /search"]
    F --> F2["ANDROID_MUSIC /config"]
    F1 --> I["healthy / degraded / unhealthy"]
    F2 --> I
    I --> J

    J --> A
```

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔍 Music Search | Search tracks by title, artist, or album |
| 🎤 Synced Lyrics | Retrieve timestamped lyrics |
| 📝 Plain Lyrics | Retrieve lyrics without timestamps |
| 📦 JSON Format | Structured lyrics with start and end times |
| 🎼 LRC Format | Standard timestamped lyrics format |
| 🌍 Localization | Supports language and country parameters |
| 🔎 Smart Search | Prefers studio tracks when searching by name |
| ⚡ Async | Asynchronous API requests |
| ❤️ Health Check | Monitor upstream service availability |
| 📚 API Documentation | Interactive Swagger and ReDoc |

### 🎧 Supported Lyrics Formats

| Format | Description | Default |
|---|---|---|
| `default` | LRC and Plain lyrics | ✅ |
| `json` | Structured lyrics with timestamps | |
| `lrc` | Timestamped lyrics | |
| `plain` | Plain text lyrics | |

---

## 🛠️ Technology Stack

<div align="center">

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![Uvicorn](https://img.shields.io/badge/Uvicorn-4051B5?style=flat-square&logo=gunicorn&logoColor=white)
![Requests](https://img.shields.io/badge/HTTP-Client-black?style=flat-square&logo=internetarchive&logoColor=white)
![JSON](https://img.shields.io/badge/JSON-000000?style=flat-square&logo=json&logoColor=white)

</div>

- **Python** — Main programming language.
- **FastAPI** — Asynchronous web framework.
- **Uvicorn** — ASGI server.
- **YouTube Music InnerTube** — Music search and lyrics source.
- **JSON** — API response format.

---

## 📦 Installation

### Requirements

- Python 3.10 or later
- pip
- Internet connection

### 1. Clone Repository

```bash
git clone https://github.com/Voravit09/ytmusic-lyrics-api.git
cd ytmusic-lyrics-api
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Start Server

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. Access API

Once the server is running:

| Service | URL |
|---|---|
| API Base URL | `http://localhost:8000` |
| Swagger UI | `http://localhost:8000/docs` |
| ReDoc | `http://localhost:8000/redoc` |
| Health Check | `http://localhost:8000/api/v1/health` |

---

## 🌐 API Endpoints

Base URL:

```text
http://localhost:8000
```

| Method | Endpoint | Description |
|:---:|---|---|
| `GET` | `/api/v1/health` | Check API health |
| `GET` | `/api/v1/search` | Search music tracks |
| `GET` | `/api/v1/lyrics` | Retrieve lyrics |

---

### ❤️ 1. Health Check

```http
GET /api/v1/health
```

Checks the availability of both YouTube Music clients:

- `WEB_REMIX` — Search service.
- `ANDROID_MUSIC` — Lyrics service.

**Example Request**

```bash
curl "http://localhost:8000/api/v1/health"
```

**Example Response**

```json
{
  "success": true,
  "status": "healthy",
  "service": "YouTube Music Lyrics API",
  "version": "1.0.0",
  "locale": {
    "hl": "en",
    "gl": "US"
  },
  "checks": {
    "webRemix": {
      "status": "ok",
      "httpStatus": 200,
      "latencyMs": 120.5
    },
    "androidMusic": {
      "status": "ok",
      "httpStatus": 200,
      "latencyMs": 95.2
    }
  }
}
```

**Possible Status Codes**

| HTTP Status | Description |
|:---:|---|
| `200` | Service is healthy or degraded |
| `503` | Service is unhealthy |

---

### 🔍 2. Search Tracks

```http
GET /api/v1/search
```

Search for music tracks using one or more search parameters.

**Query Parameters**

| Parameter | Type | Required | Default | Description |
|---|---|:---:|---|---|
| `title` | string | No* | — | Track title |
| `artist` | string | No* | — | Artist name |
| `album` | string | No* | — | Album name |
| `limit` | integer | No | `10` | Maximum results (`1–20`) |
| `hl` | string | No | `en` | Language |
| `gl` | string | No | `US` | Country code |

> **Note:** At least one of `title`, `artist`, or `album` is required.

**Example Request**

```bash
curl "http://localhost:8000/api/v1/search?title=Example%20Song&artist=Demo%20Artist&limit=10"
```

**Example Response**

```json
{
  "success": true,
  "results": [
    {
      "videoId": "AbCdEfGhIjK",
      "title": "Example Song",
      "artists": [
        "Demo Artist",
        "Guest Artist"
      ],
      "album": "Sample Album",
      "duration": "3:45",
      "thumbnail": "https://example.com/thumbnail.jpg"
    }
  ]
}
```

**Response Fields**

| Field | Type | Description |
|---|---|---|
| `videoId` | string | YouTube Video ID |
| `title` | string | Track title |
| `artists` | array | List of artists |
| `album` | string | Album name |
| `duration` | string | Track duration |
| `thumbnail` | string | Thumbnail URL |

The API also splits collaborating artists into individual entries in the `artists` array.

---

### 🎤 3. Get Lyrics

```http
GET /api/v1/lyrics
```

Retrieve lyrics using either a YouTube Video ID or track information.

**Query Parameters**

| Parameter | Type | Required | Default | Description |
|---|---|:---:|---|---|
| `videoId` | string | No* | — | YouTube Video ID (11 characters) |
| `title` | string | No* | — | Track title |
| `artist` | string | No | — | Artist name |
| `album` | string | No | — | Album name |
| `format` | string | No | `default` | Lyrics output format |

> **Note:** Provide either `videoId` or at least one of `title`, `artist`, or `album`.

**Supported Formats**

| Format | Output |
|---|---|
| `default` | LRC + Plain |
| `json` | Structured JSON |
| `lrc` | LRC lyrics |
| `plain` | Plain text lyrics |

Format values are case-insensitive.

#### Search by Track Information

```bash
curl "http://localhost:8000/api/v1/lyrics?title=Example%20Song&artist=Demo%20Artist"
```

When searching by name, the API prefers studio tracks and selects the first top candidate with available synchronized lyrics.

#### Fetch by Video ID

```bash
curl "http://localhost:8000/api/v1/lyrics?videoId=AbCdEfGhIjK"
```

---

## 📄 Response Formats

### 1. Default Format

Returns both synchronized and plain lyrics.

```http
GET /api/v1/lyrics?videoId=AbCdEfGhIjK
```

**Example Response**

```json
{
  "success": true,
  "track": {
    "videoId": "AbCdEfGhIjK",
    "title": "Example Song",
    "artists": [
      "Demo Artist",
      "Guest Artist"
    ],
    "album": "Sample Album"
  },
  "lyrics": {
    "lrc": {
      "available": true,
      "content": "[00:01.200]This is an example lyric line\n[00:05.400]This is another example line"
    },
    "plain": {
      "available": true,
      "content": "This is an example lyric line\nThis is another example line"
    }
  }
}
```

### 2. JSON Format

Returns structured lyrics with timestamps in milliseconds.

```http
GET /api/v1/lyrics?videoId=AbCdEfGhIjK&format=json
```

**Example Response**

```json
{
  "success": true,
  "synced": true,
  "track": {
    "videoId": "AbCdEfGhIjK",
    "title": "Example Song",
    "artists": [
      "Demo Artist",
      "Guest Artist"
    ],
    "album": "Sample Album"
  },
  "lines": [
    {
      "id": 1,
      "start": 1200,
      "end": 5400,
      "text": "This is an example lyric line"
    },
    {
      "id": 2,
      "start": 5400,
      "end": null,
      "text": "This is another example line"
    }
  ]
}
```

**JSON Fields**

| Field | Type | Description |
|---|---|---|
| `success` | boolean | Request status |
| `synced` | boolean | Whether lyrics are synchronized |
| `track` | object | Track metadata |
| `lines` | array | Lyrics lines |
| `id` | integer | Line identifier |
| `start` | integer | Start timestamp in milliseconds |
| `end` | integer / null | End timestamp in milliseconds |
| `text` | string | Lyrics text |

### 3. LRC Format

Returns timestamped lyrics in standard LRC-style notation.

```http
GET /api/v1/lyrics?videoId=AbCdEfGhIjK&format=lrc
```

**Example Response**

```json
{
  "available": true,
  "content": "[00:01.200]This is an example lyric line\n[00:05.400]This is another example line"
}
```

### 4. Plain Format

Returns lyrics without timestamps.

```http
GET /api/v1/lyrics?videoId=AbCdEfGhIjK&format=plain
```

**Example Response**

```json
{
  "available": true,
  "content": "This is an example lyric line\nThis is another example line"
}
```

---

## ⚠️ Error Handling

The API uses standard HTTP status codes and descriptive error codes.

| HTTP Status | Error Code | Description |
|:---:|---|---|
| `400` | `MISSING_QUERY` | No search parameters provided |
| `400` | `INVALID_FORMAT` | Unsupported lyrics format |
| `400` | `INVALID_VIDEO_ID` | Invalid Video ID |
| `404` | `TRACK_NOT_FOUND` | Track not found |
| `404` | `LYRICS_NOT_FOUND` | Lyrics unavailable |
| `502` | `INNERTUBE_ERROR` | Upstream InnerTube request failed |
| `500` | `INTERNAL_ERROR` | Internal server error |

---

## 💡 Usage Examples

### Search Music

```bash
curl "http://localhost:8000/api/v1/search?title=Example%20Song"
```

### Get Default Lyrics

```bash
curl "http://localhost:8000/api/v1/lyrics?title=Example%20Song&artist=Demo%20Artist"
```

### Get JSON Lyrics

```bash
curl "http://localhost:8000/api/v1/lyrics?videoId=AbCdEfGhIjK&format=json"
```

### Get LRC Lyrics

```bash
curl "http://localhost:8000/api/v1/lyrics?videoId=AbCdEfGhIjK&format=lrc"
```

### Get Plain Lyrics

```bash
curl "http://localhost:8000/api/v1/lyrics?videoId=AbCdEfGhIjK&format=plain"
```

---

## 🌍 Localization

The API supports language and country parameters.

| Parameter | Default | Example |
|---|---|---|
| `hl` | `en` | `th`, `en`, `ja` |
| `gl` | `US` | `TH`, `US`, `JP` |

**Example**

```bash
curl "http://localhost:8000/api/v1/search?title=Example%20Song&hl=th&gl=TH"
```

If no localization parameters are specified, the API uses:

- Language: `en`
- Country: `US`

---

## 📚 API Documentation

Interactive API documentation is automatically generated by FastAPI.

| Documentation | URL |
|---|---|
| Swagger UI | `/docs` |
| ReDoc | `/redoc` |
| OpenAPI Schema | `/openapi.json` |

---

## ⚙️ Configuration

The API does not require a `.env` file for the default configuration.

Default settings:

| Setting | Value |
|---|---|
| Host | `0.0.0.0` |
| Port | `8000` |
| Search Client | `WEB_REMIX` |
| Lyrics Client | `ANDROID_MUSIC` |
| Default Language | `en` |
| Default Country | `US` |

---

## ⚖️ Disclaimer

This project is an unofficial implementation and is not affiliated with, endorsed by Google LLC or YouTube.

This project uses YouTube Music InnerTube endpoints, which are unofficial and may change without notice.

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<div align="center">

### 🎵 YouTube Music Lyrics API

**Search Music. Retrieve Lyrics. Build Something Great.**

<br/>

![Made with Python](https://img.shields.io/badge/Made_with-Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Powered by FastAPI](https://img.shields.io/badge/Powered_by-FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)

<sub>Unofficial project • Open Source • MIT License</sub>

</div>
