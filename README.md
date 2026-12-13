<h1 align="center">Personal Photo Library</h1>

<p align="center">
  <strong>Find the photo you remember.</strong><br/>
  An Android photo library with semantic search, text recognition, and a conversational assistant.
</p>

<p align="center">
  <a href="android/README.md"><img src="https://img.shields.io/badge/Android-8.0%2B-3DDC84?logo=android&amp;logoColor=white" alt="Android 8.0 and later"/></a>
  <a href="android/app/build.gradle.kts"><img src="https://img.shields.io/badge/Kotlin-Jetpack_Compose-7F52FF?logo=kotlin&amp;logoColor=white" alt="Kotlin and Jetpack Compose"/></a>
  <a href="services/backend/pyproject.toml"><img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&amp;logoColor=white" alt="Backend and worker: Python 3.12 and later"/></a>
  <a href="services/backend/README.md"><img src="https://img.shields.io/badge/FastAPI-REST_%2B_SSE-009688?logo=fastapi&amp;logoColor=white" alt="FastAPI with REST and server-sent events"/></a>
  <a href="db/README.md"><img src="https://img.shields.io/badge/PostgreSQL-pgvector_%2B_PostGIS-4169E1?logo=postgresql&amp;logoColor=white" alt="PostgreSQL with pgvector and PostGIS"/></a>
</p>

<p align="center">
  <strong>English</strong> · <a href="README.vi.md">Tiếng Việt</a>
</p>

<p align="center">
  <a href="#features">Features</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#getting-started">Getting started</a> ·
  <a href="#documentation">Documentation</a> ·
  <a href="#contributing">Contributing</a>
</p>

Search for a scene, read words inside a photo, or narrow the results by date and location. Continue in chat to adjust the search, choose photos, and prepare an album you can review before saving.

## Preview

<p align="center">
  <a href="reports/Template3/evidence/integrated-pe/android-library.jpg"><img src="reports/Template3/evidence/integrated-pe/android-library.jpg" width="250" alt="Android photo library with a featured photo and a grid of recent photos"/></a>
  <a href="reports/Template3/evidence/integrated-pe/android-proposal.jpg"><img src="reports/Template3/evidence/integrated-pe/android-proposal.jpg" width="250" alt="Assistant album proposal with a selected photo and an explicit confirmation button"/></a>
</p>

<p align="center"><sub>Actual Android screenshots from integration testing. The interface is primarily in Vietnamese.</sub></p>

<a id="features"></a>

## Features

| Capability | What you can do |
|---|---|
| **Search by meaning** | Describe a scene and retrieve photos through PE-Core image and text embeddings. |
| **Find text and metadata** | Combine OCR keywords with capture or upload dates and location filters. |
| **Refine in conversation** | Add or remove filters, select photos by position, and return to earlier results in the same conversation. |
| **Organize into albums** | Manage albums in the app or ask the assistant to prepare a new album for review and confirmation. |
| **Keep a personal library** | Upload JPEG and PNG files to private storage; browse photos, details, favorites, and memories. |
| **Follow work in progress** | Track background processing, handle partial results, and recover interrupted requests. |

Email/password authentication includes email verification. Google sign-in is available with the corresponding provider configuration.

<a id="architecture"></a>

## Architecture

The API coordinates access to the library and conversation state. Image processing and GPU inference run in separate services, so an upload can finish before OCR and embeddings are ready.

```mermaid
flowchart LR
    App["Android app<br/>Jetpack Compose"]
    API["FastAPI<br/>Assistant runtime"]
    Worker["Image worker<br/>EXIF / OCR"]
    DB[("PostgreSQL<br/>pgvector / PostGIS")]
    Storage["Supabase Storage<br/>Private photos"]
    Model["PE-Core service<br/>Image / text encoders"]
    LLM["OpenAI gateway<br/>Intent / translation"]

    App -->|REST / SSE| API
    App -.->|Signed URLs| Storage
    API --> DB
    API -->|Upload| Storage
    API --> LLM
    API -->|Text| Model
    Worker -->|Jobs / results| DB
    Worker -->|Read photos| Storage
    Worker -->|Images| Model
```

1. **Upload and index.** The backend stores the original and thumbnail, then records processing jobs in PostgreSQL. The worker extracts EXIF and OCR, calls the image encoder, and saves the results.
2. **Search.** A description is translated and encoded as a text vector. PostgreSQL ranks matching photos with the requested OCR, date, and location filters, within the user's library.
3. **Continue in chat.** The text model returns structured intent. The backend resolves references, checks ownership, updates conversation state, and prepares album proposals. Creating an album requires confirmation of the current proposal.

### The assistant runtime

The harness lives in [`api/assistant`](services/backend/api/assistant/README.md) and coordinates the text gateway, search, and album services:

- **Memory and context:** structured task state, bounded recent messages, compact result checkpoints, and retrieval of older results within the conversation.
- **Interaction:** fresh searches, follow-up filters, photo selection, filter undo, and proposal cancellation.
- **Execution:** schema and reference validation, call and time budgets, bounded retries, and request tracking to avoid repeating completed writes.
- **Recovery:** suggested next messages and explicit retry controls in Android, with the draft preserved after an error.

See the [harness guide](docs/PRESENTATION-HARNESS.md) for implementation details and evaluation scenarios.

<a id="getting-started"></a>

## Getting started

### Try the conversation workflows locally

This is the shortest way to explore the assistant logic. The evaluation uses synthetic accounts, fixed model responses, and search fixtures; it needs no database, GPU, or API key.

With **Python 3.12+**, run from the repository root in PowerShell:

```powershell
python -m venv services/backend/.venv
.\services\backend\.venv\Scripts\python.exe -m pip install -c services/backend/requirements.lock -e "./services/backend[test]"
.\services\backend\.venv\Scripts\python.exe tools/evaluate_harness.py
```

List the scenarios with `--list`, or choose one with `--only album-name-memory`. The suite exercises conversation state and album creation. Retrieval quality needs separate evaluation with real photos and the encoder service.

### Run the full application

The supplied orchestration scripts target **Windows and PowerShell**. Set up the services below before starting them.

| Component | Requirements | Setup |
|---|---|---|
| Android | Android Studio, SDK 36; Android 8.0+ device or emulator | [Android guide](android/README.md) |
| Backend | Python 3.12+, PostgreSQL with pgvector and PostGIS, private Supabase Storage | [Backend guide](services/backend/README.md) |
| Image worker | Separate Python 3.12+ environment, OCR dependencies | [Worker guide](services/worker/README.md) |
| Model service | Python 3.11, CUDA-capable GPU, configured PE-Core checkpoint | [Model guide](services/model/README.md) |
| Text gateway | OpenAI API key for intent parsing and search-description translation | [Gateway configuration](services/backend/api/integrations/llm/README.md) |

<details>
<summary><strong>Configuration, startup, and Android connection</strong></summary>

Copy the environment example and fill in your database, storage, and provider settings:

```powershell
Copy-Item .env.example .env
```

After installing each service using the guides above, apply migrations, prepare the bucket, and start the stack:

```powershell
.\scripts\demo\bootstrap.ps1 -Profile live -SkipInstall -EnsureBucket
.\scripts\demo\start.ps1 -Profile live
```

Add `-SeedAccounts` to bootstrap if you need the configured demo accounts. The `live` profile uses real configured services; deployment settings still need to suit your host.

Create `android/local.properties`:

```properties
sdk.dir=C:/path/to/Android/Sdk
API_BASE_URL=http://localhost:8000/v1/
```

From the `android` directory, build and connect a USB device or emulator:

```powershell
.\gradlew.bat assembleDebug
adb reverse tcp:8000 tcp:8000
adb install -r app\build\outputs\apk\debug\app-debug.apk
```

For a remote API, use an HTTPS URL ending in `/v1/`. Google sign-in also needs `GOOGLE_WEB_CLIENT_ID`; email verification needs the email-provider settings.

Use `start.ps1 -Profile live -Status` to inspect the processes and `start.ps1 -Profile live -Stop` to shut them down. See the [script guide](scripts/README.md) for other options.

</details>

<a id="documentation"></a>

## Documentation

| Guide | Contents |
|---|---|
| [API contracts](contracts/README.md) | OpenAPI schemas and request/response examples |
| [Assistant runtime](services/backend/api/assistant/README.md) | Conversation state, supported intents, proposals, and confirmation |
| [Harness evaluation](docs/PRESENTATION-HARNESS.md) | Offline scenarios, optional live-model evaluation, and test limitations |
| [Testing](tests/README.md) | Backend and API contract checks; Android tests are documented in the Android guide |
| [Database](db/README.md) | Migrations and seed data |
| [Services](services/README.md) | Backend, worker, and model service entry points |

### Current scope

The assistant supports **photo search and new album proposals**. Other library actions use the app screens. Recall stays within the current conversation, and results may be partial while photos are being processed.

The API currently runs with one worker; multiple workers require shared rate-limit state. Offline evaluations check workflow behavior. Device testing, real-image retrieval quality, and live-provider testing are separate checks. Live-model evaluation is enabled explicitly with `--live-llm`.

<a id="contributing"></a>

## Contributing

Use a feature branch, integrate through `dev`, and promote changes to `main`. Include a description of the change and the checks you ran. See [CONTRIBUTING.md](CONTRIBUTING.md) for repository conventions.

Built by [Ngô Nguyễn Đông Quân](https://github.com/DongQuanz), [Nguyễn Phạm Xuân Cương](https://github.com/meoden2k), [Nguyễn Lê Thanh Huy](https://github.com/thanhhuy0217), and [Nguyễn Ngọc Phúc](https://github.com/nguyenngocphucmkkt-cyber).

The project began in a software engineering course. Original [reports](reports/) and [course materials](docs/course/) remain available as project history.

## License

A project license has not been added. Dependencies and model distributions retain their respective license terms.
