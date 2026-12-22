"""Spoken narration for dialogue and objectives.

Uses the Windows System.Speech (SAPI) engine through a single long-lived
PowerShell worker process, so no third-party packages are required. The
worker can cancel the current line when a new one arrives. On systems
without PowerShell, or during headless tests, narration silently does
nothing.
"""
import base64
import json
import os
import subprocess

_enabled = True
_worker = None

_PS_SCRIPT = r"""
Add-Type -AssemblyName System.Speech
$sp = New-Object System.Speech.Synthesis.SpeechSynthesizer
[Console]::InputEncoding = New-Object System.Text.UTF8Encoding
$voices = @($sp.GetInstalledVoices() | Where-Object {
    $_.Enabled -and $_.VoiceInfo.Culture.TwoLetterISOLanguageName -eq 'en'
})
$defaultVoice = $sp.Voice.Name

function Speak-GameLine($request) {
    $speaker = [string]$request.speaker
    $gender = 'Male'
    $rate = '-8%'
    $pitch = '-8%'
    $volume = '85'
    if ($speaker -like '*EMILY*') {
        $gender = 'Female'
        $rate = '-14%'
        $pitch = '-3%'
        $volume = '78'
    } elseif ($speaker -eq 'DANIEL') {
        $rate = '-10%'
        $pitch = '-12%'
        $volume = '92'
    } elseif ($speaker -like '*RADIO*') {
        $rate = '-16%'
        $pitch = '-14%'
        $volume = '80'
    }
    $voice = $voices | Where-Object { $_.VoiceInfo.Gender.ToString() -eq $gender } | Select-Object -First 1
    if ($null -eq $voice) { $voice = $voices | Select-Object -First 1 }
    if ($null -ne $voice) { $sp.SelectVoice($voice.VoiceInfo.Name) }
    else { $sp.SelectVoice($defaultVoice) }
    $language = $sp.Voice.Culture.Name
    $escaped = [System.Security.SecurityElement]::Escape([string]$request.text)
    $escaped = $escaped.Replace('...', '<break time="420ms"/>').Replace([string][char]0x2026, '<break time="420ms"/>')
    $ssml = "<speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' xml:lang='$language'><prosody rate='$rate' pitch='$pitch' volume='$volume'>$escaped</prosody></speak>"
    [void]$sp.SpeakSsmlAsync($ssml)
}

try {
    while ($true) {
        $line = [Console]::In.ReadLine()
        if ($null -eq $line -or $line -eq '__QUIT__') { break }
        $sp.SpeakAsyncCancelAll()
        if ($line -eq '__STOP__') { continue }
        try {
            $request = ConvertFrom-Json -InputObject $line -ErrorAction Stop
            if ([string]::IsNullOrWhiteSpace($request.text)) { continue }
            Speak-GameLine $request
        } catch {
            # An unsupported voice feature must not disable the remaining dialogue.
            if ($null -ne $request -and $request.text) {
                $sp.Rate = -1
                [void]$sp.SpeakAsync([string]$request.text)
            }
        }
    }
} finally {
    $sp.SpeakAsyncCancelAll()
    $sp.Dispose()
}
"""


def _headless():
    return (os.environ.get("SDL_VIDEODRIVER") == "dummy" or
            os.environ.get("SDL_AUDIODRIVER") == "dummy")


def available():
    return os.name == "nt" and not _headless()


def _powershell():
    root = os.environ.get("SystemRoot", r"C:\Windows")
    exe = os.path.join(root, "System32", "WindowsPowerShell", "v1.0", "powershell.exe")
    return exe if os.path.exists(exe) else "powershell.exe"


def _start():
    global _worker
    if _worker is not None and _worker.poll() is None:
        return True
    _worker = None
    if not available():
        return False
    encoded = base64.b64encode(_PS_SCRIPT.encode("utf-16-le")).decode("ascii")
    flags = 0x08000000  # CREATE_NO_WINDOW
    try:
        _worker = subprocess.Popen(
            [_powershell(), "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=flags, text=True, encoding="utf-8", bufsize=1)
    except Exception:
        _worker = None
        return False
    return True


def set_enabled(on):
    global _enabled
    _enabled = bool(on)
    if not _enabled:
        stop()


def toggle():
    set_enabled(not _enabled)
    return _enabled


def enabled():
    return _enabled


def speak(text, speaker="NARRATOR"):
    """Speak with character-specific pacing and pitch, cancelling the previous line."""
    if not _enabled or not text:
        return
    try:
        import audio
        if getattr(audio, "muted", False):
            return
    except Exception:
        pass
    line = " ".join(str(text).split())
    if not line:
        return
    if not _start():
        return
    try:
        _worker.stdin.write(json.dumps({"text": line, "speaker": speaker}) + "\n")
        _worker.stdin.flush()
    except (BrokenPipeError, OSError, ValueError):
        _reset()


def stop():
    if _worker is None:
        return
    try:
        _worker.stdin.write("__STOP__\n")
        _worker.stdin.flush()
    except (BrokenPipeError, OSError, ValueError):
        _reset()


def _reset():
    global _worker
    if _worker is not None:
        try:
            _worker.terminate()
        except Exception:
            pass
    _worker = None


def shutdown():
    global _worker
    if _worker is None:
        return
    try:
        _worker.stdin.write("__QUIT__\n")
        _worker.stdin.flush()
        _worker.wait(timeout=1)
    except Exception:
        pass
    _reset()
