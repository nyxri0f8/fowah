// The automatic reply. Change the words here; keep the text and HTML versions saying the same thing.
const BROCHURE = 'https://fowah.net/FOWAH-Brochure.pdf'
const list = a => a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' and ' + a.at(-1)

export function welcome(name, picks) {
  const hi = name ? `Hi ${name},` : 'Hello,'
  const p = [
    'Thank you for writing to FOWAH. Your message has reached us, and our sales team will be in touch with you shortly.',
    picks.length ? `You asked about ${list(picks.map(s => s.toLowerCase()))}. We’ll start there.` : '',
    'While you wait, our brochure explains what we do and how we work.',
  ].filter(Boolean)
  const end = 'If you think of anything else, just reply to this email.'
  const css = 'margin:0 0 18px;font:400 17px/1.55 Helvetica,Arial,sans-serif;color:#4a0d05'
  return {
    subject: 'Welcome to FOWAH. We’ve got your message',
    text: [hi, ...p, `Download the brochure: ${BROCHURE}`, end, 'The FOWAH team\nTechnology built around your business\nhttps://fowah.net'].join('\n\n'),
    html: `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Welcome to FOWAH</title></head>
<body style="margin:0;background:#faf4ee"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#faf4ee"><tr><td align="center" style="padding:28px 14px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;background:#fffdfa">
<tr><td style="background:#ff5c1a;padding:26px 32px;font:800 30px/1 Helvetica,Arial,sans-serif;letter-spacing:1px;color:#4a0d05">FOWAH</td></tr>
<tr><td style="padding:34px 32px 16px"><p style="${css}">${hi}</p>${p.map(t => `<p style="${css}">${t}</p>`).join('')}
<table role="presentation" cellpadding="0" cellspacing="0" style="margin:6px 0 26px"><tr><td style="background:#0b4a3b"><a href="${BROCHURE}" style="display:inline-block;padding:15px 24px;font:700 16px/1 Helvetica,Arial,sans-serif;color:#fffdfa;text-decoration:none">Download the brochure</a></td></tr></table>
<p style="${css}">${end}</p><p style="${css}">The FOWAH team</p></td></tr>
<tr><td style="background:#0b4a3b;padding:20px 32px;font:400 14px/1.5 Helvetica,Arial,sans-serif;color:#fffdfa">Technology built around your business<br><a href="https://fowah.net" style="color:#ffbe3d">fowah.net</a></td></tr>
</table></td></tr></table></body></html>`,
  }
}
