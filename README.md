# mpv-webm
Simple WebM maker for [mpv][mpv], with no external dependencies.

![sample](/img/sample.jpg)

## Changes in this fork
This is a fork of [ekisu/mpv-webm][upstream]. It mostly changes how VP9 WebMs are fitted to a target filesize.

### VP9 encodes fit the target filesize
The filesize method comes from Kagami's [webm.py][webm.py]:

- **The target is a limit for the whole file.** For VP9, `target_filesize` is in KiB, so `4096` is 4 MiB. The video bitrate is what is left of it after the audio (`audio_bitrate`, lowered on long clips).
- **Two-pass encoding now works with VP9.** It was turned off for this format. The encoder also uses webm.py's settings (`row-mt`, `auto-alt-ref`, `lag-in-frames`, `cpu-used`).
- **Files over the limit are encoded again** at a lower bitrate, up to 4 attempts in total. Only the last pass is repeated. The final size is shown when the encode finishes, with a warning if it is still over the limit.
- **Streams get two passes too.** The clip is fetched once into a temporary lossless file, which is deleted after the encode. It can be large: a 3 second 1080p60 clip took about 160 MB.

With `run_detached=yes`, VP9 is still encoded in a single pass, without the size check.

### Playback speed can be turned off
The playback speed is now part of "Apply Current Video Filters":

- **On:** the clip is saved at the speed it is played. All frames are kept, so a 30 fps video played at 0.8x is saved as 24 fps.
- **Off:** the clip is saved at its normal speed.

For VP9, the encoder is also told the resulting frame rate, so slowed down clips still use the whole target filesize.

### Other changes
- Fixed encodes that failed with `Cannot add a stream at runtime` when `mpv.conf` sets `force-window=immediate`, for example on a `[protocol.https]` profile.
- The on screen controller is hidden while cropping, so it doesn't cover the video when the mouse moves. Press `h` on the crop page to hide its text too.
- More "Scale Height" steps: 600, 840, 960, 1200, 1280, 1600, 1800 and 1920.

### New options
| Option | Default | Description |
| --- | --- | --- |
| `audio_bitrate` | `96` | VP9 audio bitrate in kilobits, taken out of the target filesize. |
| `vp9_speed` | `1` | libvpx speed of the final pass, from 0 (slowest) to 8. |
| `size_retries` | `yes` | Encode again when a VP9 file is over the target filesize. |

The script's other defaults are the same as upstream. To make VP9 WebMs of up to 4 MiB, put this on your `webm.conf`:

```ini
output_format=webm-vp9
target_filesize=4096
twopass=yes
crf=-1
scale_height=1080
threads=16
```

## Installation
Place [this][build] in your mpv `scripts` folder. The `scripts` folder can be found (or created, if it does not already exist) in the following paths:
- Linux/macOS: `~/.config/mpv/scripts`, where `~` is your user's home folder;
- Windows: mpv will try to load scripts from `%APPDATA%\mpv\scripts`, followed by `<mpv binary folder>\portable_config\scripts` and `<mpv binary folder>\mpv\scripts`; where `%APPDATA%` is a Windows-specific directory (typing `%APPDATA%` on Windows + R should take you to that folder), and `<mpv binary folder>` is the folder that contains the `mpv.exe` binary.

Additional details about the folder structure can be found in the [mpv's manual][file locations].

### Encoder executable

Encoding starts a separate `mpv` process. The `mpv` executable must be available on the `PATH` inherited by the player, including when the player is opened from a desktop shortcut or file manager.

- **Windows:** follow the [Windows encoder setup guide](docs/windows-encoder-setup.md) for step-by-step instructions to add mpv to `Path`, verify it, and troubleshoot desktop launches.
- **Linux/macOS:** run `command -v mpv` to check your shell's `PATH`. If encoding reports `mpv: command not found` when launched from the desktop, ensure that launch environment also includes the executable's directory. Homebrew commonly installs it in `/opt/homebrew/bin` on Apple Silicon and `/usr/local/bin` on Intel Macs.

If encoding instead reports a missing codec, check `mpv --ovc=help` for video encoders or `mpv --oac=help` for audio encoders. These lists come from the FFmpeg libraries used by **mpv**; installing a separate `ffmpeg` executable does not necessarily add codecs to mpv. On macOS, the Homebrew formula (`brew install mpv`) is one source of an encoder-enabled build.

By default, the script is activated by the W (shift+w) key.

## Usage
Follow the on-screen instructions. Encoded WebM files will have audio/subs based on the current playback options (i.e. will be muted if no audio, won't have hardcoded subs if subs aren't visible).

### Uploading

Press `u` (encode & upload) on the WebM maker page to encode a clip and upload it in one step. The destination is set in the options (`o`) and stored in `webm.conf`:

- `upload_host` — `catbox` (permanent) or `litterbox` (temporary).
- `litterbox_time` — expiry for litterbox uploads: `1h`, `12h`, `24h` or `72h`.
- `catbox_userhash` — optional Catbox account hash; account uploads are permanent and manageable.
- `upload_curl_path` — the `curl` executable used for the multipart upload.
- `open_after_upload` — open the link in the browser as soon as it is ready.

Uploads use `curl`; when it is not on `PATH`, the `u` line is hidden. The resulting URL is copied to the clipboard (mpv's `clipboard/text` when available, otherwise `wl-copy`, `xclip` or `pbcopy`). Only the Catbox services are supported: Streamable requires an account for uploads, so it is not offered.

## Configuration
You can configure the script's defaults by either changing the `options` at the beginning of the script, or placing a `webm.conf` inside the `script-opts` directory. A sample `webm.conf` file with the default options can be found [here][conf]. Note that you don't need to specify all options, only the ones you wish to override.

## Building (development)
Building requires [`moonc`, the MoonScript compiler][moonscript], added to the PATH, and a GNUMake compatible make. Run `make` on the root directory. The output files will be placed under the `build` directory. The `dist` directory has a copy of the last build of this fork.

[build]: https://raw.githubusercontent.com/kpg-anon/mpv-webm/master/dist/webm.lua
[file locations]: https://mpv.io/manual/master/#files
[conf]: https://raw.githubusercontent.com/kpg-anon/mpv-webm/master/dist/webm.conf
[mpv]: http://mpv.io
[upstream]: https://github.com/ekisu/mpv-webm
[webm.py]: https://github.com/Kagami/webm.py
[moonscript]: http://moonscript.org
