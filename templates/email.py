def render_email(stories: list, date_str: str) -> str:
    story_html = ""
    for story in stories:
        image_html = ""
        if story.get("image"):
            image_html = f'''
            <div style="margin-bottom:16px;">
                <img src="{story['image']}" alt="" style="width:100%;max-height:280px;object-fit:cover;border-radius:8px;display:block;" />
            </div>'''

        story_html += f'''
        <div style="margin-bottom:40px;padding-bottom:40px;border-bottom:1px solid #1e1e1e;">
            {image_html}
            <p style="font-size:11px;color:#555;margin:0 0 8px;letter-spacing:0.06em;text-transform:uppercase;">{story['source']}</p>
            <h2 style="font-size:20px;font-weight:600;color:#f0f0f0;margin:0 0 12px;line-height:1.3;">{story['headline']}</h2>
            <p style="font-size:15px;color:#aaa;line-height:1.7;margin:0 0 14px;">{story['body']}</p>
            <a href="{story['url']}" style="font-size:12px;color:#555;text-decoration:none;letter-spacing:0.04em;">READ FULL ARTICLE →</a>
        </div>'''

    return f'''<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI Digest — {date_str}</title>
</head>
<body style="margin:0;padding:0;background:#0a0a0a;font-family:'SF Mono',monospace;">
<div style="max-width:620px;margin:0 auto;padding:40px 24px;">

    <div style="margin-bottom:40px;padding-bottom:24px;border-bottom:1px solid #1e1e1e;">
        <p style="font-size:11px;color:#444;letter-spacing:0.1em;text-transform:uppercase;margin:0 0 8px;">AI Digest</p>
        <h1 style="font-size:28px;font-weight:500;color:#f0f0f0;margin:0 0 6px;letter-spacing:-0.01em;">What actually happened in AI today.</h1>
        <p style="font-size:12px;color:#444;margin:0;">{date_str}</p>
    </div>

    {story_html}

    <div style="margin-top:20px;padding-top:24px;border-top:1px solid #1e1e1e;text-align:center;">
        <p style="font-size:11px;color:#333;letter-spacing:0.04em;">You're receiving this because you built it. Impressive.</p>
    </div>

</div>
</body>
</html>'''
