# Personal Photo Library

**English** · [Tiếng Việt](README.vi.md)

An Android app for storing personal photos, finding them by description or text, and organizing them into albums.

Search combines image embeddings, OCR, dates, and location filters. A conversational assistant helps refine searches and prepare albums. Users review and confirm an album proposal before it is created.

## Features

- Upload JPEG and PNG photos to private storage, browse the library, and view photo details.
- Search by a description, words inside an image, capture or upload date, and location.
- Create and manage albums through the Android app.
- Refine a search in conversation, select photos by position, and return to earlier results.
- Review, edit, cancel, or confirm album proposals. Undo changes to conversation filters.
- Sign in with email and password or Google; email registration includes verification.
- Track image processing and recover interrupted requests without repeating completed writes.

The current interface and assistant prompts are primarily in Vietnamese.

## Architecture

| Component | Role |
|---|---|
| [Android app](android/README.md) | Kotlin, Jetpack Compose, library browsing, search, albums, and chat |
| [Backend](services/backend/README.md) | FastAPI, authentication, photo access, search, conversations, and request tracking |
| [Image worker](services/worker/README.md) | Background EXIF extraction, OCR, and image embedding jobs |
| [Model service](services/model/README.md) | PE-Core image and text encoders |
| [Database](db/README.md) | PostgreSQL with pgvector and PostGIS |
| Storage and integrations | Supabase Storage, an OpenAI text gateway, and optional email/Google authentication services |

Photos are processed in the background after upload. Search reads the resulting metadata, text, and vectors. The text model interprets requests; the backend resolves photo references, checks access, and executes confirmed actions.

## Try the conversation workflows

The offline evaluation runs with synthetic accounts, model responses, and search results. It needs no database, API key, or GPU.

Use Python 3.12 or later. From the repository root, in PowerShell:

~~~powershell
python -m venv services/backend/.venv
.\services\backend\.venv\Scripts\python.exe -m pip install -c services/backend/requirements.lock -e "./services/backend[test]"
.\services\backend\.venv\Scripts\python.exe tools/evaluate_harness.py
~~~

Use `--list` to see the scenarios or `--only <id>` to run one. These checks cover conversation state and album workflows. Search quality requires separate evaluation with real photos.

## Run the application

The supplied orchestration scripts target Windows and PowerShell. A full setup needs:

- Android Studio with SDK 36; the app supports Android 8.0 and later.
- Python 3.12 or later for the backend and worker, plus Python 3.11 for the model service.
- PostgreSQL with pgvector and PostGIS, and a private Supabase Storage bucket.
- A CUDA-capable GPU and the configured PE-Core checkpoint for the current encoder service.
- An OpenAI API key for intent parsing and translating search descriptions. Email verification and Google sign-in need their respective provider settings.

### Configure the services

Copy the environment example, then fill in your database, storage, and provider settings:

~~~powershell
Copy-Item .env.example .env
~~~

See [backend configuration](services/backend/README.md), [worker setup](services/worker/README.md), and [model setup](services/model/README.md). The worker and model service have separate Python environments.

After those environments and settings are ready:

~~~powershell
.\scripts\demo\bootstrap.ps1 -Profile live -SkipInstall -EnsureBucket
.\scripts\demo\start.ps1 -Profile live
~~~

Bootstrap applies migrations; `-EnsureBucket` also prepares the storage bucket. Add `-SeedAccounts` if you need the configured demo accounts. The `live` profile uses real configured services; it is not a production deployment preset.

For process status or shutdown:

~~~powershell
.\scripts\demo\start.ps1 -Profile live -Status
.\scripts\demo\start.ps1 -Profile live -Stop
~~~

### Connect Android

Create `android/local.properties` with your SDK path and API address:

~~~properties
sdk.dir=C:/path/to/Android/Sdk
API_BASE_URL=http://localhost:8000/v1/
~~~

For a USB-connected device or emulator, from the `android` directory:

~~~powershell
.\gradlew.bat assembleDebug
adb reverse tcp:8000 tcp:8000
adb install -r app\build\outputs\apk\debug\app-debug.apk
~~~

For a remote API, use an HTTPS URL ending in `/v1/`. Google sign-in also needs `GOOGLE_WEB_CLIENT_ID`; see the [Android setup guide](android/README.md).

## Development and testing

The backend, worker, and Android app have separate test suites. Start with the [test guide](tests/README.md) for backend and API contract checks, or the [Android guide](android/README.md) for JVM and device tests.

The [assistant evaluation guide](docs/PRESENTATION-HARNESS.md) covers offline scenarios, optional live-model checks, and the limits of each test mode. Live-model evaluation is explicitly enabled with `--live-llm` and uses the configured API account.

Current scope and limitations:

- The API is configured for one worker. Rate limiting needs shared storage before running multiple API workers.
- Conversational actions cover photo search and new album proposals. Other library actions use the app screens.
- Results can be partial while photos are still being processed. Recall is scoped to the current conversation.

## Project layout

~~~text
android/       Android client
services/      Backend, image worker, and model service
db/            Migrations and seed data
contracts/     API schemas and request/response examples
tests/         Cross-module and end-to-end tests
evals/         Conversation evaluation scenarios
scripts/       Local setup and process management
docs/          Architecture notes, setup guides, and project history
reports/       Original requirements, design, and test reports
tools/         Evaluation and documentation utilities
~~~

Use feature branches for changes, integrate through `dev`, and promote reviewed changes to `main`. See [CONTRIBUTING.md](CONTRIBUTING.md) for repository conventions.

## Authors and project history

| Contributor | GitHub |
|---|---|
| Ngô Nguyễn Đông Quân | [DongQuanz](https://github.com/DongQuanz) |
| Nguyễn Phạm Xuân Cương | [meoden2k](https://github.com/meoden2k) |
| Nguyễn Lê Thanh Huy | [thanhhuy0217](https://github.com/thanhhuy0217) |
| Nguyễn Ngọc Phúc | [nguyenngocphucmkkt-cyber](https://github.com/nguyenngocphucmkkt-cyber) |

The project began as a software engineering course project. Original reports and course materials remain in [reports/](reports/) and [docs/course/](docs/course/).

## License

A project license has not been added. Refer to upstream packages and model distributions for their license terms.
