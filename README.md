# StudyMate AI — user-key edition

A Windows desktop study assistant. Each user enters their own OpenRouter API key once in Settings. The key is saved locally using Windows application settings; it is not bundled with the app or sent to a StudyMate-owned backend.

## Features
- Explain a topic
- Summarize notes
- Generate practice quizzes
- Study chat
- Choose an OpenRouter model

## Build a Windows EXE
The included GitHub Actions workflow builds the EXE on a Windows runner and packages it into `StudyMateAI-Windows.zip`.

1. Upload the contents of this folder to a GitHub repository.
2. Open **Actions** in the repository.
3. Select **Build StudyMate AI for Windows**.
4. Click **Run workflow**.
5. When the workflow finishes, open its run and download the `StudyMateAI-Windows` artifact.
6. Extract the downloaded ZIP. Users run `StudyMateAI.exe`.

You can also build locally on Windows with `build_windows.bat`, but end users do not need Python.

## User setup
1. Download and extract the ZIP.
2. Double-click `StudyMateAI.exe`.
3. Open Settings and paste an OpenRouter API key.
4. Save settings and use the app.

Users obtain their own key from https://openrouter.ai/keys. Their OpenRouter account is billed for their own usage.

## Security note
The key is stored in the current Windows user's application settings. This is convenient local storage, not a dedicated encrypted secrets vault. Do not share the Windows user profile or settings files with others. Never commit an API key to the repository.
