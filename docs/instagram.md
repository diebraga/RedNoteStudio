# Schedule Instagram Reels in Meta Business Suite

Use this workflow only when the user explicitly asks to schedule Instagram Reels. Editing, exporting and requests for other platforms do not authorize an Instagram upload. The editor creates local files. Scheduling uses the signed-in browser and requires no API keys.

## Prepare the batch

1. Open [Meta Business Suite](https://business.facebook.com/) in Chrome. Check the professional Instagram handle and open **Content → Scheduled** and **Published**. If Meta asks to convert the account or change visibility, pause for approval.
2. Compare the requested series days with the RedNote history and `Suivi/Historique-Instagram.csv`. Match the MP4 in `Videos/` by filename, topic and preview. Skip scheduled or published duplicates. Reconcile uncertain entries before retrying.
3. Keep the original day numbers, even when catching up on multiple days. Follow the requested times. Otherwise space catch-up Reels 90 minutes apart and regular episodes two hours apart. Check the planner time zone against Europe/Dublin, including daylight saving. Pick future slots within the requested date. Never substitute immediate publication or silently move a missed slot to another day.

## Schedule each Reel

1. Choose **Create reel** and verify **Share to** shows only the intended Instagram profile. Check the audience. Do not enable Facebook cross-posting.
2. Select **Add video**, choose one MP4 and check the preview. In **Caption reel**, start with the day and a specific English hook. Add a natural Chinese line, relevant hashtags and a final question about pronunciation.

   > Day 2 of speaking Chinese | Making plans with friends 🎬
   > 说中文第二天｜用中文约朋友出门！
   > #LearnChinese #学中文
   > 你们觉得我的发音怎么样？

3. Wait for the upload, then use **Next → Next** to reach **Scheduling options**. Leave the existing edit and sound intact. Review any warnings before continuing.
4. Choose **Schedule**. Set date, hour, minute and AM/PM. Read back the displayed values and verify the Instagram preview and account before pressing **Schedule** once.
5. Check **Content → Scheduled** for the caption and time. A successful submission can take a moment to appear. Refresh before deciding whether anything is missing. If uncertain, record a pending check and avoid resubmitting.

## Keep the record private

The editor initializes the CSV only when missing. Update it manually after each confirmed action. Use one row per video and account, ISO dates and 24-hour Dublin times. Quote captions containing commas. Keep the ID blank when unavailable. Never store credentials or temporary URLs.

| Field | Example |
|---|---|
| jour, fichier | 2, vid-00006.mp4 |
| statut | programmé, à vérifier, publié or refusé |
| date_dublin, heure_dublin | YYYY-MM-DD, 20:00 |
| compte, titre, id_instagram | Profile handle, short caption, optional Reel ID |

A scheduled slot is not proof of publication. Verify the final list against the batch and report the count, dates, times and exceptions in French. Keep private records in `Suivi/` and only videos in `Videos/`.
