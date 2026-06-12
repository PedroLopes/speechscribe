# speechscribe

A small command-line wrapper around [`faster-whisper`](https://pypi.org/project/faster-whisper/) for local audio transcription.

It packages your original script as a pip-installable command:

```bash
speechscribe audio.wav
```

## Install

You can install using ``pip`` (you do not need to clone this repository) by using ``pip install speechscribe``.

The installed command and import package are also `speechscribe`.

(If you never used a global managed pip, then I suggest ``pipx install speechscribe``, which installs this in a isolated environemnt but exposes this to your command path so that calling the program does everything automatically!)

## Install locally while testing

From this directory:

```bash
python3 -m pip install -e .
speechscribe --help
```

## Usage

Transcribe with the default model (`medium`) and default compute type (`int8`):

```bash
speechscribe audio.wav
```

Use `--input` instead of the positional argument:

```bash
speechscribe --input audio.wav
```

Choose a model:

```bash
speechscribe audio.wav --model small
speechscribe audio.wav --model large-v3
```

Choose a compute type:

```bash
speechscribe audio.wav --compute-type float16
```

Write to a custom output file:

```bash
speechscribe audio.wav --output transcript.txt
```

Print timestamped segments as they are processed:

```bash
speechscribe audio.wav --verbose
```

Copy the finished transcript to the macOS clipboard with `pbcopy`:

```bash
speechscribe audio.wav --copy
```

Skip the delete-original prompt:

```bash
speechscribe audio.wav --nodelete
```

Use the DokuWiki output mode from the original script:

```bash
speechscribe audio.wav --format dokuwiki
```

By default, output is written beside the audio file as:

```text
YYYY_MM_DD_inputfilename.txt
```

## Notes

- `faster-whisper` requires Python 3.9 or newer.
- The first run may download the selected Whisper model.
- The `--copy` option is intentionally macOS-focused because it uses `pbcopy`, but you can change source-code for other commands.

## License

MIT
