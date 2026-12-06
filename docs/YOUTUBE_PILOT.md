# YouTube pilot — private only

This is a local OAuth pilot, not automated publishing. Watch the generated MP4 before approving any upload. The review artifact expires on 2026-12-13; extract the MP4 locally. Never paste tokens into chat or commit OAuth credentials.

1. Create a Google Cloud project, enable YouTube Data API v3, configure Google Auth Platform (External test user for a personal account), and create a Desktop app OAuth client. Save the downloaded client JSON outside this repository. Testing refresh tokens can expire after 7 days.
2. On your own PC with Python 3.10+ and the AI LAB repository, install google-api-python-client and google-auth-oauthlib in a local virtual environment.
3. Run `python scripts/youtube_pilot.py authorize --client-file "PATH_TO_CLIENT_JSON"` and consent in your browser. Verify the channel name and ID before entering YES. Tokens and receipts stay under LOCALAPPDATA/ai-lab (Windows) or ~/.config/ai-lab; OS permissions still matter.
4. Preview: `python scripts/youtube_pilot.py preview --metadata production/news-4f74d0be62886077.youtube.json`.
5. Only after checking audio, video, facts and rights, run `python scripts/youtube_pilot.py upload --metadata production/news-4f74d0be62886077.youtube.json --video "PATH_TO_MP4/news-4f74d0be62886077.mp4" --channel-id "YOUR_CHANNEL_ID" --confirm-private`. Read the metadata, channel and file SHA-256, and type UPLOAD PRIVATE only if approved. The script creates a local exclusive receipt before requesting upload; if interrupted, do not delete it or retry until you verify Studio. It does not guarantee deduplication across machines, and does not automatically publish, schedule or retry.
6. Check processing, synthetic-media disclosure, audience setting and private visibility in YouTube Studio. Public posting requires separate approval.

Official references: https://developers.google.com/youtube/v3/docs/videos/insert ; https://developers.google.com/identity/protocols/oauth2/native-app

CI checks metadata only. No real OAuth or upload has been tested. No publishing credential is needed in the public GitHub repository for this local pilot.
