# Camera & vision troubleshooting (Cipher + LiveKit)

Cipher’s agent is configured with **`video_input=True`** in `agent.py`, so the server will forward **camera frames** to Gemini Live **only if**:

1. **Your web client actually publishes a video (camera) track** to the LiveKit room.  
2. **Pillow is installed** on the machine running the agent (needed to encode video frames as JPEG for the API).

---

## 1. Install image dependencies (agent machine)

Without this, the agent can fail when processing the first video frame (often with an error mentioning `PIL` / `livekit-agents[images]`):

```bash
pip install pillow
# or, from project root:
pip install -r requirements.txt
```

`requirements.txt` includes `livekit-agents[images]` and `pillow` for this.

---

## 2. Browser / LiveKit UI: camera must be ON

The agent subscribes to the **remote participant’s** camera track (`SOURCE_CAMERA`). If you join with **microphone only**, the AI will never receive video.

**Checklist:**

- In **PreJoin** (or your join screen), turn **Camera** **on** before joining.
- If your app saves choices in `localStorage`, you may have saved **video off** — clear site data for `localhost:3000` or set defaults so **video is enabled** (e.g. `defaults={{ videoEnabled: true }}` on `PreJoin`).
- After connecting, use the **camera toggle** in the control bar so the track is **published**, not muted.
- Allow **camera** permission when the browser prompts.
- Use **`http://localhost`** or **`https://...`** — camera APIs need a [secure context](https://developer.mozilla.org/en-US/docs/Web/Security/Secure_Contexts) (localhost counts as secure).

---

## 3. Confirm the agent sees a video track

With debug logging, you should see the room attach to a **video** stream from the user. If you only ever see audio, the client is not publishing camera video.

---

## 4. Redirect from Flask (`localhost:5000` → `localhost:3000`)

Logging in only starts the **Flask** app; your **LiveKit voice UI** must still be the app on **port 3000** that connects to the **same room / project** as the agent. Fix the camera in **that** app, not only on the login page.

---

## Quick test

1. `pip install -r requirements.txt` (includes Pillow / images extra).  
2. Restart the **agent** (`python agent.py` or your usual command).  
3. Open your **:3000** client, enable **camera** before/during the session, and ask: *“What am I wearing?”* or *“Describe what you see.”*

If it still fails, check the **agent terminal** for `ImportError` (PIL) or LiveKit connection errors and share those lines.
