# Videos page

Screen recordings of the app for a PR, published as the Markdown artifact `Videos`.

It is separate from the walkthrough because attachments work only on Markdown artifacts. A video embedded in the HTML page as a base64 `data:` source does not play in GitHub's frame (tried in December 2026; GitHub accepted the page itself, at 330 KB).

## When a PR gets one

Only when the task has videos. Without any, publish the walkthrough alone, and do not mention missing videos on the page or in the PR body. If they are still to come from an app task of the same story, first ask the user what [SKILL.md](./SKILL.md) says under *A backend task whose app videos are not done yet*. What the videos are decides how the page talks about them:

- **Evidence:** recorded running this PR's change. This is the usual case for tasks that change the app.
- **Illustration:** the PR is a backend one, and recordings already made, usually for another task of the same story, show how its change reaches the app. They help the reader picture the effect; they do not prove that this PR works.

For illustrative videos, the text must match that:

- Say it in the summary: which task or PR the videos were recorded for, what was running (mocked data, another branch), and that this PR's code was not, when that is so.
- Describe what the customer sees, and tie it to this PR in words ("this is the screen that opens when the service returns the new error"). Do not write "after this PR" or "this shows that it works".
- Use Before and After only if the recordings really compare this PR's change. Otherwise name the scenes for what they show, with a one-column table when there is a single video.
- Point to the real evidence, such as tests or logs, only if it exists.

Not sure which one a video is? Treat it as illustration.

## Prepare the recordings

For evidence, record the same scene twice, on the base branch and on the PR, with synthetic data only. For illustration, reuse the existing recordings, after checking that they still show how the app behaves. Work on copies and leave the originals as they are.

```bash
ffmpeg -ss <start> -to <end> -i in.mp4 -vf "fps=60,scale=604:-2" -c:v libx264 -crf 28 -preset slow -pix_fmt yuv420p -movflags +faststart -an out.mp4
```

- **Cut** to about 3 s before and after the moment that matters. Keep everything relevant; when in doubt, leave it uncut (drop `-ss` and `-to`).
- **Size**: 604 px wide is for phone recordings. Never upscale: for a narrower one, drop the `scale` filter. Keep the original when the result is not smaller.
- **Check frames** of every result: the moment is there, the text is readable, and "before" and "after" are the right way round.

## Write the page

1. A `#` title.
2. A short summary: what happens in the scene (the same one each time), what "before" and "after" are, and when it was recorded. For illustrative videos, also what *When a PR gets one* asks for.
3. For each scene, a `##` heading, the Before and After descriptions as normal paragraphs, and a table with only the two videos:

```markdown
## The provider times out

**Before:** the order fails.

**After:** the order goes through on the second try.

<table>
<tr>
<th width="130">Before</th>
<th width="130">After</th>
</tr>
<tr>
<td width="130" valign="top">

![Before: the provider times out](./timeout-before.mp4)

</td>
<td width="130" valign="top">

![After: the provider times out](./timeout-after.mp4)

</td>
</tr>
</table>
```

Keep the blank lines around each video: without them GitHub does not turn it into a player. A video fills its cell, and GitHub drops a size set on `<video>`, so the cell's `width` sets the size.

Layouts tried and rejected:

- Text inside the video cells: too narrow, the text wraps too much.
- A full-width table alternating text and video cells: the videos end up far apart, between large empty boxes.
- A full-width table with the text on the left and the videos on the right: a large empty area under the text.
- One page merged with the walkthrough: the videos do not play, as above.

## Publish

Ask before uploading any video, naming the files. The OK covers those files only.

**First time**, from the folder with the videos, with one `--attach` per file:

```bash
gh pr-artifact publish <PR> -R <owner>/<repo> --name Videos --commit <full SHA of the PR head> --body-file videos.md --attach ./timeout-before.mp4 --attach ./timeout-after.mp4
gh pr-artifact view <PR> <number> -R <owner>/<repo> --json body --jq .body
```

GitHub replaces each `./` reference with the URL of the uploaded file. Save that body beside the walkthrough's `.json`, as `<same name>-videos.md`: it is the source from now on.

**Later changes** to the text or layout: edit that file and publish it under the same name, without `--attach`, so the uploaded videos are reused.

Ask the user to open the page and play the videos: you usually cannot see it on GitHub.

In the PR body, the callout at the top links to the videos too ([SKILL.md](./SKILL.md), *Publish*). Where the videos would go, put one line, in the body's language:

> The before and after recordings are in the [`Videos`](<artifact url>) artifact, in this PR's Artifacts tab.

For illustrative videos, say so there too:

> Recordings that illustrate how this change reaches the app, made for <other PR>, are in the [`Videos`](<artifact url>) artifact, in this PR's Artifacts tab.

## On new commits

When the recordings still show what the PR does, publish the saved file again with the new `--commit`. Otherwise tell the user which scenes to record again.
