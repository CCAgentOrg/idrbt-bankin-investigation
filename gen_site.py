#!/usr/bin/env python3
"""Generate a compact landing page for IDRBT .bank.in investigation.

Short teaser → big Download Report button. Multi-lingual via TR dict.
"""
import os, shutil, json, re

REPO = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(REPO, "site")

os.makedirs(OUT, exist_ok=True)

# ── Copy assets ─────────────────────────────────────────────────
shutil.copy2(os.path.join(REPO, "report.pdf"), os.path.join(OUT, "report.pdf"))
try:
    for fn in os.listdir(os.path.join(REPO, "assets")):
        shutil.copy2(os.path.join(REPO, "assets", fn), os.path.join(OUT, fn))
except FileNotFoundError:
    pass

shutil.copytree(os.path.join(REPO, "open-data"), os.path.join(OUT, "open-data"), dirs_exist_ok=True)

# ── Translations ────────────────────────────────────────────────

# English
TR_EN = {
    "label": "English",
    "trans_d": "",
    "tag": "Security Investigation",
    "h1": "RBI's .bank.in Failure: From Trust Mandate to Security Vulnerability",
    "byline": '<strong>CashlessConsumer</strong> &nbsp;·&nbsp; <span class="date">June 28, 2026</span>',
    "subtitle": "33+ unauthenticated API endpoints exposed 5,576 bank employees' credentials <span class='nowrap'>for over a year.</span>",
    "lead": "RBI created <tt>.bank.in</tt> as a trust anchor — a domain suffix that tells citizens, \"this website is genuinely your bank.\" But the portal that issues these banking domains was built without a public tender, without a published security baseline, and without any vulnerability disclosure program. And for over a year, it leaked every credential it held.",
    "p1": "The IDRBT Domain Registration Portal (<tt>registrar.idrbt.ac.in</tt>) — the exclusive registrar for India's <tt>.bank.in</tt> namespace — exposed its entire REST API via <strong>33+ unauthenticated endpoints</strong>. Anyone with <tt>curl</tt> could retrieve the bcrypt password hashes, mobile numbers, email addresses, login IPs, and device fingerprints of all <strong>5,576 bank employees</strong> trusted with managing India's banking domains. The very system meant to secure banking was itself the weakest link.",
    "p2": "The portal was built by <strong>IKCON Technologies</strong> in a single-source award — no tender, no RFP, no competitive process — in direct violation of <strong>IDRBT's own procurement handbook</strong>. IKCON held 22 employee accounts including 3 with global Super Admin access. No security researcher reviewed this system before it went live. No independent auditor tested it. The RBI circular made adoption mandatory — but made security optional.",
    "p3": "The vulnerability was reported to CERT-In on June 8 and confirmed fixed by IDRBT on June 25. But the deeper accountability questions remain: Who at RBI and IDRBT is responsible for a national security infrastructure built without process, oversight, or a single external security review? Why did no one — not IDRBT's own VAPT contractor, not the internal team — notice that the entire user database was publicly readable for over a year?",
    "h2_scenarios": "What a Bad Actor Could Have Done",
    "scenario1": "Imagine you're a fraudster with <tt>curl</tt>. You download <strong>5,576 user records</strong> — names, email addresses, mobile numbers, the exact bank each person works for. You now have a precision-targeted list for spear-phishing: \"Dear SBI branch manager, your .bank.in domain registration is expiring. Click here to renew.\" These emails look legitimate because they contain internal details only the real IDRBT portal should know. <strong>One compromised credential</strong> — one employee who clicks — gives you authenticated portal access. You're inside India's banking domain registry.",
    "scenario2": "Inside, you find <strong>1,072 orphan Super Admin accounts</strong> — accounts with no organization attached, meaning they can modify any bank's domain settings. Their bcrypt password hashes are sitting in the data you already downloaded. Password <tt>password123</tt>? Cracked in seconds. You change the DNS A record for <tt>sirsadccb.bank.in</tt> — a real cooperative bank — from its legitimate server to a phishing site on a cheap overseas host. Let's Encrypt gives you a free SSL certificate. The customer's browser shows a green padlock next to the fake site. They enter their username, password, OTP. You drain their account. <strong>They have no way to know</strong> — every visible signal (the <tt>.bank.in</tt> domain, the padlock, the familiar layout) tells them this is legitimate.",
    "scenario3": "None of these scenarios required a zero-day, a firewall bypass, or exploit code. Only <tt>curl</tt> against 33 open endpoints. The sole reason they did not materialize is that CashlessConsumer found the vulnerability first and reported it responsibly — before any malicious actor did.",
    "callout_text": "5,576 bank employee credentials exposed · 1,072 orphan Super Admin accounts · 33+ unauthenticated endpoints · Zero public tender · Live for over 13 months · Reported to CERT-In Jun 8 · Fixed Jun 25",
    "eli5": "Think of <tt>.bank.in</tt> as a special padlock RBI put on every bank website so you know it's real. This investigation found that the padlock maker's own system was leaking all the keys — and the report explains how, why it matters, and what's still broken.",
    "h2_data": "Exposed Data",
    "h2_timeline": "Timeline",
    "timeline_intro": "It took ~18 days for a trivial auth-gate fix. A fix that should have been there from day one.",
    "data_footnote": "Data feeds into the <a href='https://github.com/CCAgentOrg/bank-in-domains'>bank-in-domains</a> daily audit (CT logs, Wayback Machine, urlscan.io at 02:30 UTC). PII and credential hashes are never published — only domain names and metadata that were already publicly accessible.",
    "h2_links": "Links",
    "dl_report": "📄 Download Full Report (PDF)",
    "dl_open": "📦 Exposed Data & Datasets",
    "ln_code": "💻 Source Code",
    "ln_audit": "🔍 Daily Audit Feed",
    "ln_archive": "📋 Evidence Archive",
    "ln_llms": "🤖 LLMs.txt",
    "about_title": "CashlessConsumer",
    "about_text": "A consumer collective that tracks the digital payments industry in India, producing awareness resources, technical analysis, open data, and policy inputs toward a fair cashless society. This investigation follows a consistent methodology: public records, OSINT, RTI, and responsible disclosure — no hacking, no stolen data, no adversarial techniques.",
    "about_ref": "Prior work: KillerLoanApps · BFIL Consent Scam · Fintech Governance RTI Program",
    "about_links": "cashlessconsumer.in · GitHub",
    "footer": "Published under responsible disclosure principles. © June 2026. Report by Srikanth L, CashlessConsumer.",

    # New Security Claims section
    "h2_claims": "Security Claims vs Reality",
    "claims_intro": "IDRBT's published <a href='https://registrar.idrbt.ac.in/assets/files/privacy%20policy.pdf'>Privacy &amp; Security Policy</a> makes specific claims about security auditing, authentication, and data protection for the Domain Registration Portal. Our investigation found every one of these claims to be false.",
    "claims_caption": "Left: What IDRBT's Security Policy claimed. Right: What our investigation found.",
    "h3_claim1": "❌ Claim #1: \"Audited for vulnerabilities before launch — all addressed\"",
    "claims_text1": "The Security Policy claims: <em>\"The website was audited for known application-level vulnerabilities before the launch, and all the known vulnerability was addressed.\"</em> Our investigation found <strong>33+ unauthenticated API endpoints</strong> that exposed the entire user database, billing records, system configuration, and DSC proxy — a comprehensive failure that no competent security audit could have missed. The portal also had <strong>no vulnerability disclosure program (security.txt)</strong>, making it impossible for researchers to report issues through official channels.",
    "h3_claim2": "❌ Claim #2: \"Content is authenticated\"",
    "claims_text2": "The policy states: <em>\"Content is authenticated and is provided for general information.\"</em> Accessing every discovered endpoint required <strong>zero authentication</strong> — no login, no API key, no session cookie, no token. Anyone with <tt>curl</tt> could download the entire user database. The only thing protecting India's banking domain registry was security through obscurity.",
    "h3_claim3": "❌ Claim #3: \"Procedural safeguards that comply with applicable laws\"",
    "claims_text3": "The policy pledges: <em>\"We protect your personal information by maintaining physical, electronic, and procedural safeguards that comply with applicable laws.\"</em> Exposing bcrypt password hashes, phone numbers, and device fingerprints of 5,576 bank employees without authentication violates every principle of data protection under the Digital Personal Data Protection Act, 2023, and RBI's own cybersecurity framework (RBI/2023-24/90).",
    "claims_callout": "<strong>Bottom line:</strong> IDRBT's published security policy is a work of fiction. It claims the site was audited for vulnerabilities but 33+ endpoints were wide open. It claims content is authenticated but no endpoint required a login. It claims procedural safeguards but the portal violated India's data protection law and RBI's own cyber framework.",
}

# Hindi
TR_HI = {
    "label": "हिन्दी",
    "trans_d": "⚠️ AI-generated translation. English original is authoritative.",
    "tag": "सुरक्षा जांच",
    "h1": "RBI's .bank.in Failure: From Trust Mandate to Security Vulnerability",
    "byline": '<strong>CashlessConsumer</strong> · <span class="date">28 जून 2026</span>',
    "subtitle": "33+ असुरक्षित API ने 5,576 बैंक कर्मचारियों के क्रेडेंशियल्स को एक वर्ष से अधिक समय तक उजागर किया",
    "lead": "भारत का <tt>.bank.in</tt> RBI का प्रमुख एंटी-फिशिंग प्रयास था — एक डोमेन सफिक्स जो नागरिकों के लिए विश्वास एंकर बनना था। इसके बजाय, इन बैंकिंग डोमेन को जारी करने वाला पोर्टल ही अपने सभी क्रेडेंशियल्स लीक कर रहा था।",
    "p1": "IDRBT डोमेन रजिस्ट्रेशन पोर्टल (<tt>registrar.idrbt.ac.in</tt>) — भारत के <tt>.bank.in</tt> बैंकिंग नेमस्पेस का एकमात्र रजिस्ट्रार — ने <strong>33+ अनऑथेंटिकेटेड एंडपॉइंट्स</strong> के माध्यम से अपनी पूरी REST API उजागर कर दी। <tt>curl</tt> वाला कोई भी व्यक्ति भारत के बैंकिंग डोमेन के प्रबंधन के लिए जिम्मेदार <strong>5,576 बैंक कर्मचारियों</strong> के bcrypt पासवर्ड हैश, मोबाइल नंबर, ईमेल पते और लॉगिन IP प्राप्त कर सकता था।",
    "p2": "पोर्टल <strong>IKCON Technologies</strong> द्वारा बिना किसी सार्वजनिक निविदा के बनाया गया, जो IDRBT की अपनी क्रय पुस्तिका का उल्लंघन है। IKCON के 22 कर्मचारी खाते थे जिनमें 3 ग्लोबल सुपर एडमिन एक्सेस वाले थे।",
    "callout_text": "कमजोरी की सूचना CERT-In को (8 जून, 05:30 UTC) दी गई और IDRBT द्वारा <strong>25 जून 2026</strong> को ठीक होने की पुष्टि की गई। उजागर एंडपॉइंट अब सुलभ नहीं हैं।",
    "eli5": "<tt>.bank.in</tt> को एक विशेष ताले की तरह समझें जो RBI ने हर बैंक वेबसाइट पर लगाया है ताकि आप जान सकें कि यह असली है। इस जांच में पाया गया कि ताले बनाने वाले की अपनी प्रणाली सभी चाबियाँ लीक कर रही थी — और रिपोर्ट बताती है कि कैसे, क्यों यह मायने रखता है, और अभी भी क्या टूटा हुआ है।",
    "h2_data": "खुला डेटा",
    "h2_links": "लिंक",
    "dl_report": "📄 पूरी रिपोर्ट डाउनलोड करें (PDF)",
    "dl_open": "📦 खुला डेटा और डेटासेट",
    "ln_code": "💻 स्रोत कोड",
    "ln_audit": "🔍 दैनिक ऑडिट फीड",
    "ln_archive": "📋 साक्ष्य संग्रह",
    "about_title": "CashlessConsumer",
    "about_text": "एक उपभोक्ता सामूहिक जो भारत में डिजिटल भुगतान उद्योग को ट्रैक करता है, जागरूकता संसाधन, तकनीकी विश्लेषण, खुला डेटा और नीति इनपुट तैयार करता है। यह जांच एक सुसंगत पद्धति का पालन करती है: सार्वजनिक रिकॉर्ड, OSINT, RTI और जिम्मेदार खुलासा — कोई हैकिंग नहीं, कोई चुराया डेटा नहीं।",
    "about_ref": "पूर्व कार्य: KillerLoanApps · BFIL Consent Scam · Fintech Governance RTI Program",
    "about_links": "cashlessconsumer.in · GitHub",
    "footer": "जिम्मेदार खुलासा सिद्धांतों के तहत प्रकाशित। © जून 2026। Srikanth L, CashlessConsumer द्वारा।",
}

# Tamil
TR_TA = {
    "label": "தமிழ்",
    "trans_d": "⚠️ AI உருவாக்கிய மொழிபெயர்ப்பு. ஆங்கில அசலே அதிகாரப்பூர்வமானது.",
    "tag": "பாதுகாப்பு ஆய்வு",
    "h1": "RBI's .bank.in Failure: From Trust Mandate to Security Vulnerability",
    "byline": '<strong>CashlessConsumer</strong> · <span class="date">28 ஜூன் 2026</span>',
    "subtitle": "33+ அங்கீகாரமற்ற API எண்ட்பாயின்ட்கள் 5,576 வங்கி ஊழியர்களின் கிரெடென்ஷியல்களை ஒரு வருடத்திற்கும் மேலாக வெளிப்படுத்தின",
    "lead": "இந்தியாவின் <tt>.bank.in</tt> என்பது RBIயின் முதன்மையான எதிர்ப்பு ஃபிஷிங் முயற்சியாகும் — குடிமக்கள் நம்பக்கூடிய ஒரு நம்பிக்கை நங்கூரமாக இருக்க வேண்டிய டொமைன் பின்னொட்டு. அதற்கு பதிலாக, இந்த வங்கி டொமைன்களை வழங்கும் போர்டலே தான் வைத்திருந்த ஒவ்வொரு கிரெடென்ஷியலையும் கசியவிட்டது.",
    "p1": "IDRBT டொமைன் பதிவு போர்டல் (<tt>registrar.idrbt.ac.in</tt>) — இந்தியாவின் <tt>.bank.in</tt> வங்கி நேம்ஸ்பேஸின் பிரத்யேக பதிவாளர் — <strong>33+ அங்கீகாரமற்ற எண்ட்பாயின்ட்கள்</strong> மூலம் அதன் முழு REST API ஐ வெளிப்படுத்தியது. <tt>curl</tt> உள்ள எவரும் இந்தியாவின் வங்கி டொமைன்களை நிர்வகிக்கும் <strong>5,576 வங்கி ஊழியர்களின்</strong> bcrypt கடவுச்சொல் ஹாஷ்கள், மொபைல் எண்கள், மின்னஞ்சல் முகவரிகள் மற்றும் உள்நுழைவு IPகளைப் பெற முடிந்தது.",
    "p2": "இந்த போர்ட்டல் <strong>IKCON டெக்னாலஜிஸ்</strong> நிறுவனத்தால் எந்த பொது டெண்டரும் இன்றி உருவாக்கப்பட்டது, IDRBT இன் சொந்த கொள்முதல் கையேட்டை மீறி. IKCON ஊழியர்களுக்கு 22 கணக்குகள் இருந்தன, அவற்றில் 3 உலகளாவிய சூப்பர் அட்மின் அணுகலுடன்.",
    "callout_text": "இந்த பாதிப்பு CERT-In க்கு (ஜூன் 8, 05:30 UTC) தெரிவிக்கப்பட்டது, மேலும் IDRBT ஆல் <strong>ஜூன் 25, 2026</strong> அன்று சரி செய்யப்பட்டது. வெளிப்பட்ட எண்ட்பாயின்ட்கள் இனி அணுக முடியாது.",
    "eli5": "<tt>.bank.in</tt> என்பது RBI ஒவ்வொரு வங்கி இணையதளத்திலும் பொருத்திய ஒரு சிறப்பு பூட்டு போன்றது — நீங்கள் உண்மையான தளத்தில்தான் இருக்கிறீர்கள் என்பதை உறுதிப்படுத்த. இந்த விசாரணை கண்டுபிடித்தது: அந்த பூட்டை தயாரிக்கும் நிறுவனத்தின் சொந்த அமைப்பே அனைத்து சாவிகளையும் கசியவிட்டுக்கொண்டிருந்தது — எப்படி, ஏன் இது முக்கியமானது, இன்னும் என்ன உடைந்துள்ளது என்பதை அறிக்கை விளக்குகிறது.",
    "h2_data": "திறந்த தரவு",
    "h2_links": "இணைப்புகள்",
    "dl_report": "📄 முழு அறிக்கையைப் பதிவிறக்கவும் (PDF)",
    "dl_open": "📦 திறந்த தரவு மற்றும் தரவுத்தொகுப்புகள்",
    "ln_code": "💻 மூலக் குறியீடு",
    "ln_audit": "🔍 தினசரி தணிக்கை ஊட்டம்",
    "ln_archive": "📋 ஆதார சேகரிப்பு",
    "about_title": "CashlessConsumer",
    "about_text": "இந்தியாவில் டிஜிட்டல் கட்டணத் துறையைக் கண்காணிக்கும் ஒரு நுகர்வோர் குழுமம், விழிப்புணர்வு ஆதாரங்கள், தொழில்நுட்ப பகுப்பாய்வு, திறந்த தரவு மற்றும் கொள்கை உள்ளீடுகளை உருவாக்குகிறது. இந்த விசாரணை ஒரு நிலையான வழிமுறையைப் பின்பற்றுகிறது: பொது பதிவுகள், OSINT, RTI மற்றும் பொறுப்பான வெளிப்படுத்தல் — ஹேக்கிங் இல்லை, திருடப்பட்ட தரவு இல்லை.",
    "about_ref": "முந்தைய பணி: KillerLoanApps · BFIL Consent Scam · Fintech Governance RTI Program",
    "about_links": "cashlessconsumer.in · GitHub",
    "footer": "பொறுப்பான வெளிப்படுத்தல் கொள்கைகளின் கீழ் வெளியிடப்பட்டது. © ஜூன் 2026. Srikanth L, CashlessConsumer ஆல் அறிக்கை.",
}

ALL_LANGS = {
    "en": {
  "label": "English",
  "trans_d": "",
  "tag": "Security Investigation",
  "h1": "RBI's .bank.in Failure: From Trust Mandate to Security Vulnerability",
  "byline": "<strong>CashlessConsumer</strong> &nbsp;·&nbsp; <span class=\"date\">June 28, 2026</span>",
  "subtitle": "33+ unauthenticated API endpoints exposed 5,576 bank employees' credentials <span class='nowrap'>for over a year.</span>",
  "lead": "RBI created <tt>.bank.in</tt> as a trust anchor — a domain suffix that tells citizens, \"this website is genuinely your bank.\" But the portal that issues these banking domains was built without a public tender, without a published security baseline, and without any vulnerability disclosure program. And for over a year, it leaked every credential it held.",
  "p1": "The IDRBT Domain Registration Portal (<tt>registrar.idrbt.ac.in</tt>) — the exclusive registrar for India's <tt>.bank.in</tt> namespace — exposed its entire REST API via <strong>33+ unauthenticated endpoints</strong>. Anyone with <tt>curl</tt> could retrieve the bcrypt password hashes, mobile numbers, email addresses, login IPs, and device fingerprints of all <strong>5,576 bank employees</strong> trusted with managing India's banking domains. The very system meant to secure banking was itself the weakest link.",
  "p2": "The portal was built by <strong>IKCON Technologies</strong> in a single-source award — no tender, no RFP, no competitive process — in direct violation of <strong>IDRBT's own procurement handbook</strong>. IKCON held 22 employee accounts including 3 with global Super Admin access. No security researcher reviewed this system before it went live. No independent auditor tested it. The RBI circular made adoption mandatory — but made security optional.",
  "p3": "The vulnerability was reported to CERT-In on June 8 and confirmed fixed by IDRBT on June 25. But the deeper accountability questions remain: Who at RBI and IDRBT is responsible for a national security infrastructure built without process, oversight, or a single external security review? Why did no one — not IDRBT's own VAPT contractor, not the internal team — notice that the entire user database was publicly readable for over a year?",
  "h2_scenarios": "What a Bad Actor Could Have Done",
  "scenario1": "Imagine you're a fraudster with <tt>curl</tt>. You download <strong>5,576 user records</strong> — names, email addresses, mobile numbers, the exact bank each person works for. You now have a precision-targeted list for spear-phishing: \"Dear SBI branch manager, your .bank.in domain registration is expiring. Click here to renew.\" These emails look legitimate because they contain internal details only the real IDRBT portal should know. <strong>One compromised credential</strong> — one employee who clicks — gives you authenticated portal access. You're inside India's banking domain registry.",
  "scenario2": "Inside, you find <strong>1,072 orphan Super Admin accounts</strong> — accounts with no organization attached, meaning they can modify any bank's domain settings. Their bcrypt password hashes are sitting in the data you already downloaded. Password <tt>password123</tt>? Cracked in seconds. You change the DNS A record for <tt>sirsadccb.bank.in</tt> — a real cooperative bank — from its legitimate server to a phishing site on a cheap overseas host. Let's Encrypt gives you a free SSL certificate. The customer's browser shows a green padlock next to the fake site. They enter their username, password, OTP. You drain their account. <strong>They have no way to know</strong> — every visible signal (the <tt>.bank.in</tt> domain, the padlock, the familiar layout) tells them this is legitimate.",
  "scenario3": "None of these scenarios required a zero-day, a firewall bypass, or exploit code. Only <tt>curl</tt> against 33 open endpoints. The sole reason they did not materialize is that CashlessConsumer found the vulnerability first and reported it responsibly — before any malicious actor did.",
  "callout_text": "5,576 bank employee credentials exposed · 1,072 orphan Super Admin accounts · 33+ unauthenticated endpoints · Zero public tender · Live for over 13 months · Reported to CERT-In Jun 8 · Fixed Jun 25",
  "eli5": "Think of <tt>.bank.in</tt> as a special padlock RBI put on every bank website so you know it's real. This investigation found that the padlock maker's own system was leaking all the keys — and the report explains how, why it matters, and what's still broken.",
  "h2_data": "Exposed Data",
  "h2_timeline": "Timeline",
  "timeline_intro": "It took ~18 days for a trivial auth-gate fix. A fix that should have been there from day one.",
  "data_footnote": "Data feeds into the <a href='https://github.com/CCAgentOrg/bank-in-domains'>bank-in-domains</a> daily audit (CT logs, Wayback Machine, urlscan.io at 02:30 UTC). PII and credential hashes are never published — only domain names and metadata that were already publicly accessible.",
  "h2_links": "Links",
  "dl_report": "📄 Download Full Report (PDF)",
  "dl_open": "📦 Exposed Data & Datasets",
  "ln_code": "💻 Source Code",
  "ln_audit": "🔍 Daily Audit Feed",
  "ln_archive": "📋 Evidence Archive",
  "ln_llms": "🤖 LLMs.txt",
  "about_title": "CashlessConsumer",
  "about_text": "A consumer collective that tracks the digital payments industry in India, producing awareness resources, technical analysis, open data, and policy inputs toward a fair cashless society. This investigation follows a consistent methodology: public records, OSINT, RTI, and responsible disclosure — no hacking, no stolen data, no adversarial techniques.",
  "about_ref": "Prior work: KillerLoanApps · BFIL Consent Scam · Fintech Governance RTI Program",
  "about_links": "cashlessconsumer.in · GitHub",
  "footer": "Published under responsible disclosure principles. © June 2026. Report by Srikanth L, CashlessConsumer.",
  "h2_claims": "Security Claims vs Reality",
  "claims_intro": "IDRBT's published <a href='https://registrar.idrbt.ac.in/assets/files/privacy%20policy.pdf'>Privacy &amp; Security Policy</a> makes specific claims about security auditing, authentication, and data protection for the Domain Registration Portal. Our investigation found every one of these claims to be false.",
  "claims_caption": "Left: What IDRBT's Security Policy claimed. Right: What our investigation found.",
  "h3_claim1": "❌ Claim #1: \"Audited for vulnerabilities before launch — all addressed\"",
  "claims_text1": "The Security Policy claims: <em>\"The website was audited for known application-level vulnerabilities before the launch, and all the known vulnerability was addressed.\"</em> Our investigation found <strong>33+ unauthenticated API endpoints</strong> that exposed the entire user database, billing records, system configuration, and DSC proxy — a comprehensive failure that no competent security audit could have missed. The portal also had <strong>no vulnerability disclosure program (security.txt)</strong>, making it impossible for researchers to report issues through official channels.",
  "h3_claim2": "❌ Claim #2: \"Content is authenticated\"",
  "claims_text2": "The policy states: <em>\"Content is authenticated and is provided for general information.\"</em> Accessing every discovered endpoint required <strong>zero authentication</strong> — no login, no API key, no session cookie, no token. Anyone with <tt>curl</tt> could download the entire user database. The only thing protecting India's banking domain registry was security through obscurity.",
  "h3_claim3": "❌ Claim #3: \"Procedural safeguards that comply with applicable laws\"",
  "claims_text3": "The policy pledges: <em>\"We protect your personal information by maintaining physical, electronic, and procedural safeguards that comply with applicable laws.\"</em> Exposing bcrypt password hashes, phone numbers, and device fingerprints of 5,576 bank employees without authentication violates every principle of data protection under the Digital Personal Data Protection Act, 2023, and RBI's own cybersecurity framework (RBI/2023-24/90).",
  "claims_callout": "<strong>Bottom line:</strong> IDRBT's published security policy is a work of fiction. It claims the site was audited for vulnerabilities but 33+ endpoints were wide open. It claims content is authenticated but no endpoint required a login. It claims procedural safeguards but the portal violated India's data protection law and RBI's own cyber framework."
},
    "hi": {
  "label": "हिन्दी",
  "trans_d": "⚠️ AI-generated translation. English original is authoritative.",
  "tag": "सुरक्षा जांच",
  "h1": "RBI's .bank.in Failure: From Trust Mandate to Security Vulnerability",
  "byline": "<strong>CashlessConsumer</strong> · <span class=\"date\">28 जून 2026</span>",
  "subtitle": "33+ असुरक्षित API ने 5,576 बैंक कर्मचारियों के क्रेडेंशियल्स को एक वर्ष से अधिक समय तक उजागर किया",
  "lead": "भारत का <tt>.bank.in</tt> RBI का प्रमुख एंटी-फिशिंग प्रयास था — एक डोमेन सफिक्स जो नागरिकों के लिए विश्वास एंकर बनना था। इसके बजाय, इन बैंकिंग डोमेन को जारी करने वाला पोर्टल ही अपने सभी क्रेडेंशियल्स लीक कर रहा था।",
  "p1": "IDRBT डोमेन रजिस्ट्रेशन पोर्टल (<tt>registrar.idrbt.ac.in</tt>) — भारत के <tt>.bank.in</tt> बैंकिंग नेमस्पेस का एकमात्र रजिस्ट्रार — ने <strong>33+ अनऑथेंटिकेटेड एंडपॉइंट्स</strong> के माध्यम से अपनी पूरी REST API उजागर कर दी। <tt>curl</tt> वाला कोई भी व्यक्ति भारत के बैंकिंग डोमेन के प्रबंधन के लिए जिम्मेदार <strong>5,576 बैंक कर्मचारियों</strong> के bcrypt पासवर्ड हैश, मोबाइल नंबर, ईमेल पते और लॉगिन IP प्राप्त कर सकता था।",
  "p2": "पोर्टल <strong>IKCON Technologies</strong> द्वारा बिना किसी सार्वजनिक निविदा के बनाया गया, जो IDRBT की अपनी क्रय पुस्तिका का उल्लंघन है। IKCON के 22 कर्मचारी खाते थे जिनमें 3 ग्लोबल सुपर एडमिन एक्सेस वाले थे।",
  "callout_text": "कमजोरी की सूचना CERT-In को (8 जून, 05:30 UTC) दी गई और IDRBT द्वारा <strong>25 जून 2026</strong> को ठीक होने की पुष्टि की गई। उजागर एंडपॉइंट अब सुलभ नहीं हैं।",
  "eli5": "<tt>.bank.in</tt> को एक विशेष ताले की तरह समझें जो RBI ने हर बैंक वेबसाइट पर लगाया है ताकि आप जान सकें कि यह असली है। इस जांच में पाया गया कि ताले बनाने वाले की अपनी प्रणाली सभी चाबियाँ लीक कर रही थी — और रिपोर्ट बताती है कि कैसे, क्यों यह मायने रखता है, और अभी भी क्या टूटा हुआ है।",
  "h2_data": "खुला डेटा",
  "h2_links": "लिंक",
  "dl_report": "📄 पूरी रिपोर्ट डाउनलोड करें (PDF)",
  "dl_open": "📦 खुला डेटा और डेटासेट",
  "ln_code": "💻 स्रोत कोड",
  "ln_audit": "🔍 दैनिक ऑडिट फीड",
  "ln_archive": "📋 साक्ष्य संग्रह",
  "about_title": "CashlessConsumer",
  "about_text": "एक उपभोक्ता सामूहिक जो भारत में डिजिटल भुगतान उद्योग को ट्रैक करता है, जागरूकता संसाधन, तकनीकी विश्लेषण, खुला डेटा और नीति इनपुट तैयार करता है। यह जांच एक सुसंगत पद्धति का पालन करती है: सार्वजनिक रिकॉर्ड, OSINT, RTI और जिम्मेदार खुलासा — कोई हैकिंग नहीं, कोई चुराया डेटा नहीं।",
  "about_ref": "पूर्व कार्य: KillerLoanApps · BFIL Consent Scam · Fintech Governance RTI Program",
  "about_links": "cashlessconsumer.in · GitHub",
  "footer": "जिम्मेदार खुलासा सिद्धांतों के तहत प्रकाशित। © जून 2026। Srikanth L, CashlessConsumer द्वारा।",
  "timeline_intro": "It took ~18 days for a trivial auth-gate fix. A fix that should have been there from day one.",
  "h2_timeline": "Timeline",
  "ln_llms": "🤖 LLMs.txt",
  "p3": "यह कमजोरी 8 जून को CERT-In को रिपोर्ट की गई थी और IDRBT द्वारा 25 जून को इसे ठीक करने की पुष्टि की गई। लेकिन जवाबदेही के गहरे सवाल बने हुए हैं: RBI और IDRBT में कौन जिम्मेदार है एक राष्ट्रीय सुरक्षा बुनियादी ढांचे के लिए जो बिना किसी प्रक्रिया, निगरानी, या एक भी बाहरी सुरक्षा समीक्षा के बनाया गया? किसी ने — न IDRBT के अपने VAPT ठेकेदार, न आंतरिक टीम — यह क्यों नहीं देखा कि पूरा उपयोगकर्ता डेटाबेस एक साल से अधिक समय से सार्वजनिक रूप से पढ़ने योग्य था?",
  "h2_scenarios": "एक दुर्भावनापूर्ण अभिनेता क्या कर सकता था",
  "scenario1": "कल्पना करें कि आप <tt>curl</tt> वाला एक धोखेबाज हैं। आप <strong>5,576 उपयोगकर्ता रिकॉर्ड</strong> डाउनलोड करते हैं — नाम, ईमेल पते, मोबाइल नंबर, प्रत्येक व्यक्ति जिस बैंक में काम करता है। अब आपके पास स्पीयर-फ़िशिंग के लिए एक सटीक-लक्षित सूची है: \"प्रिय SBI शाखा प्रबंधक, आपका .bank.in डोमेन पंजीकरण समाप्त हो रहा है। नवीनीकरण के लिए यहाँ क्लिक करें।\" ये ईमेल वैध लगते हैं क्योंकि इनमें आंतरिक विवरण होते हैं जो केवल वास्तविक IDRBT पोर्टल को ही पता होने चाहिए। <strong>एक समझौता किया गया क्रेडेंशियल</strong> — एक कर्मचारी जो क्लिक करता है — आपको प्रमाणित पोर्टल पहुँच देता है। आप भारत के बैंकिंग डोमेन रजिस्ट्री के अंदर हैं।",
  "scenario2": "अंदर, आपको <strong>1,072 अनाथ सुपर एडमिन खाते</strong> मिलते हैं — बिना किसी संगठन के खाते, जिसका अर्थ है कि वे किसी भी बैंक की डोमेन सेटिंग्स बदल सकते हैं। उनके bcrypt पासवर्ड हैश उस डेटा में हैं जो आप पहले ही डाउनलोड कर चुके हैं। पासवर्ड <tt>password123</tt>? सेकंडों में क्रैक हो जाता है। आप <tt>sirsadccb.bank.in</tt> — एक वास्तविक सहकारी बैंक — का DNS A रिकॉर्ड उसके वैध सर्वर से एक सस्ते विदेशी होस्ट पर फ़िशिंग साइट में बदल देते हैं। Let's Encrypt आपको मुफ्त SSL प्रमाणपत्र देता है। ग्राहक का ब्राउज़र नकली साइट के बगल में हरा पैडलॉक दिखाता है। वे अपना उपयोगकर्ता नाम, पासवर्ड, OTP दर्ज करते हैं। आप उनका खाता खाली कर देते हैं। <strong>उन्हें पता लगाने का कोई तरीका नहीं है</strong> — हर दृश्य संकेत (<tt>.bank.in</tt> डोमेन, पैडलॉक, परिचित लेआउट) उन्हें बताता है कि यह वैध है।",
  "scenario3": "इनमें से किसी भी परिदृश्य के लिए जीरो-डे, फ़ायरवॉल बायपास, या एक्सप्लॉइट कोड की आवश्यकता नहीं थी। केवल 33 खुले एंडपॉइंट्स के खिलाफ <tt>curl</tt>। इनके साकार न होने का एकमात्र कारण यह है कि CashlessConsumer ने पहले कमजोरी पाई और जिम्मेदारी से रिपोर्ट की — किसी भी दुर्भावनापूर्ण अभिनेता से पहले।",
  "data_footnote": "डेटा <a href='https://github.com/CCAgentOrg/bank-in-domains'>bank-in-domains</a> दैनिक ऑडिट (CT लॉग्स, Wayback Machine, urlscan.io 02:30 UTC पर) में फीड होता है। PII और क्रेडेंशियल हैश कभी प्रकाशित नहीं किए जाते — केवल डोमेन नाम और मेटाडेटा जो पहले से सार्वजनिक रूप से सुलभ थे।",
  "h2_claims": "सुरक्षा दावे बनाम वास्तविकता",
  "claims_intro": "IDRBT की प्रकाशित <a href='https://registrar.idrbt.ac.in/assets/files/privacy%20policy.pdf'>गोपनीयता &amp; सुरक्षा नीति</a> डोमेन पंजीकरण पोर्टल के लिए सुरक्षा ऑडिटिंग, प्रमाणीकरण, और डेटा सुरक्षा के बारे में विशिष्ट दावे करती है। हमारी जांच ने पाया कि ये सभी दावे झूठे हैं।",
  "claims_caption": "बाएँ: IDRBT की सुरक्षा नीति ने क्या दावा किया। दाएँ: हमारी जांच ने क्या पाया।",
  "h3_claim1": "❌ दावा #1: \"लॉन्च से पहले कमजोरियों के लिए ऑडिट किया गया — सभी का समाधान किया गया\"",
  "claims_text1": "सुरक्षा नीति दावा करती है: <em>\"लॉन्च से पहले वेबसाइट का ज्ञात एप्लिकेशन-स्तरीय कमजोरियों के लिए ऑडिट किया गया था, और सभी ज्ञात कमजोरियों का समाधान किया गया था।\"</em> हमारी जांच में <strong>33+ अप्रमाणित API एंडपॉइंट</strong> पाए गए जिन्होंने पूरे उपयोगकर्ता डेटाबेस, बिलिंग रिकॉर्ड, सिस्टम कॉन्फ़िगरेशन, और DSC प्रॉक्सी को उजागर किया — एक व्यापक विफलता जो किसी भी सक्षम सुरक्षा ऑडिट से छूट नहीं सकती थी। पोर्टल में <strong>कोई कमजोरी प्रकटीकरण कार्यक्रम (security.txt)</strong> भी नहीं था, जिससे शोधकर्ताओं के लिए आधिकारिक चैनलों के माध्यम से समस्याओं की रिपोर्ट करना असंभव हो गया।",
  "h3_claim2": "❌ दावा #2: \"सामग्री प्रमाणित है\"",
  "claims_text2": "नीति कहती है: <em>\"सामग्री प्रमाणित है और सामान्य जानकारी के लिए प्रदान की जाती है।\"</em> हर खोजे गए एंडपॉइंट तक पहुँचने के लिए <strong>शून्य प्रमाणीकरण</strong> की आवश्यकता थी — कोई लॉगिन नहीं, कोई API कुंजी नहीं, कोई सत्र कुकी नहीं, कोई टोकन नहीं। <tt>curl</tt> वाला कोई भी व्यक्ति पूरा उपयोगकर्ता डेटाबेस डाउनलोड कर सकता था। भारत के बैंकिंग डोमेन रजिस्ट्री की रक्षा करने वाली एकमात्र चीज़ अस्पष्टता के माध्यम से सुरक्षा थी।",
  "h3_claim3": "❌ दावा #3: \"लागू कानूनों का अनुपालन करने वाली प्रक्रियात्मक सुरक्षाएँ\"",
  "claims_text3": "नीति वचन देती है: <em>\"हम आपकी व्यक्तिगत जानकारी की सुरक्षा लागू कानूनों का अनुपालन करने वाली भौतिक, इलेक्ट्रॉनिक और प्रक्रियात्मक सुरक्षाएँ बनाए रखकर करते हैं।\"</em> 5,576 बैंक कर्मचारियों के bcrypt पासवर्ड हैश, फ़ोन नंबर और डिवाइस फ़िंगरप्रिंट को बिना प्रमाणीकरण के उजागर करना डिजिटल व्यक्तिगत डेटा संरक्षण अधिनियम, 2023, और RBI के स्वयं के साइबर सुरक्षा ढाँचे (RBI/2023-24/90) के तहत डेटा संरक्षण के हर सिद्धांत का उल्लंघन करता है।",
  "claims_callout": "<strong>निचली पंक्ति:</strong> IDRBT की प्रकाशित सुरक्षा नीति एक काल्पनिक कहानी है। यह दावा करती है कि साइट का कमजोरियों के लिए ऑडिट किया गया था लेकिन 33+ एंडपॉइंट खुले थे। यह दावा करती है कि सामग्री प्रमाणित है लेकिन किसी भी एंडपॉइंट के लिए लॉगिन की आवश्यकता नहीं थी। यह प्रक्रियात्मक सुरक्षाओं का दावा करती है लेकिन पोर्टल ने भारत के डेटा संरक्षण कानून और RBI के स्वयं के साइबर फ्रेमवर्क का उल्लंघन किया।"
},
    "ta": {
  "label": "தமிழ்",
  "trans_d": "⚠️ AI உருவாக்கிய மொழிபெயர்ப்பு. ஆங்கில அசலே அதிகாரப்பூர்வமானது.",
  "tag": "பாதுகாப்பு ஆய்வு",
  "h1": "RBI's .bank.in Failure: From Trust Mandate to Security Vulnerability",
  "byline": "<strong>CashlessConsumer</strong> · <span class=\"date\">28 ஜூன் 2026</span>",
  "subtitle": "33+ அங்கீகாரமற்ற API எண்ட்பாயின்ட்கள் 5,576 வங்கி ஊழியர்களின் கிரெடென்ஷியல்களை ஒரு வருடத்திற்கும் மேலாக வெளிப்படுத்தின",
  "lead": "இந்தியாவின் <tt>.bank.in</tt> என்பது RBIயின் முதன்மையான எதிர்ப்பு ஃபிஷிங் முயற்சியாகும் — குடிமக்கள் நம்பக்கூடிய ஒரு நம்பிக்கை நங்கூரமாக இருக்க வேண்டிய டொமைன் பின்னொட்டு. அதற்கு பதிலாக, இந்த வங்கி டொமைன்களை வழங்கும் போர்டலே தான் வைத்திருந்த ஒவ்வொரு கிரெடென்ஷியலையும் கசியவிட்டது.",
  "p1": "IDRBT டொமைன் பதிவு போர்டல் (<tt>registrar.idrbt.ac.in</tt>) — இந்தியாவின் <tt>.bank.in</tt> வங்கி நேம்ஸ்பேஸின் பிரத்யேக பதிவாளர் — <strong>33+ அங்கீகாரமற்ற எண்ட்பாயின்ட்கள்</strong> மூலம் அதன் முழு REST API ஐ வெளிப்படுத்தியது. <tt>curl</tt> உள்ள எவரும் இந்தியாவின் வங்கி டொமைன்களை நிர்வகிக்கும் <strong>5,576 வங்கி ஊழியர்களின்</strong> bcrypt கடவுச்சொல் ஹாஷ்கள், மொபைல் எண்கள், மின்னஞ்சல் முகவரிகள் மற்றும் உள்நுழைவு IPகளைப் பெற முடிந்தது.",
  "p2": "இந்த போர்ட்டல் <strong>IKCON டெக்னாலஜிஸ்</strong> நிறுவனத்தால் எந்த பொது டெண்டரும் இன்றி உருவாக்கப்பட்டது, IDRBT இன் சொந்த கொள்முதல் கையேட்டை மீறி. IKCON ஊழியர்களுக்கு 22 கணக்குகள் இருந்தன, அவற்றில் 3 உலகளாவிய சூப்பர் அட்மின் அணுகலுடன்.",
  "callout_text": "இந்த பாதிப்பு CERT-In க்கு (ஜூன் 8, 05:30 UTC) தெரிவிக்கப்பட்டது, மேலும் IDRBT ஆல் <strong>ஜூன் 25, 2026</strong> அன்று சரி செய்யப்பட்டது. வெளிப்பட்ட எண்ட்பாயின்ட்கள் இனி அணுக முடியாது.",
  "eli5": "<tt>.bank.in</tt> என்பது RBI ஒவ்வொரு வங்கி இணையதளத்திலும் பொருத்திய ஒரு சிறப்பு பூட்டு போன்றது — நீங்கள் உண்மையான தளத்தில்தான் இருக்கிறீர்கள் என்பதை உறுதிப்படுத்த. இந்த விசாரணை கண்டுபிடித்தது: அந்த பூட்டை தயாரிக்கும் நிறுவனத்தின் சொந்த அமைப்பே அனைத்து சாவிகளையும் கசியவிட்டுக்கொண்டிருந்தது — எப்படி, ஏன் இது முக்கியமானது, இன்னும் என்ன உடைந்துள்ளது என்பதை அறிக்கை விளக்குகிறது.",
  "h2_data": "திறந்த தரவு",
  "h2_links": "இணைப்புகள்",
  "dl_report": "📄 முழு அறிக்கையைப் பதிவிறக்கவும் (PDF)",
  "dl_open": "📦 திறந்த தரவு மற்றும் தரவுத்தொகுப்புகள்",
  "ln_code": "💻 மூலக் குறியீடு",
  "ln_audit": "🔍 தினசரி தணிக்கை ஊட்டம்",
  "ln_archive": "📋 ஆதார சேகரிப்பு",
  "about_title": "CashlessConsumer",
  "about_text": "இந்தியாவில் டிஜிட்டல் கட்டணத் துறையைக் கண்காணிக்கும் ஒரு நுகர்வோர் குழுமம், விழிப்புணர்வு ஆதாரங்கள், தொழில்நுட்ப பகுப்பாய்வு, திறந்த தரவு மற்றும் கொள்கை உள்ளீடுகளை உருவாக்குகிறது. இந்த விசாரணை ஒரு நிலையான வழிமுறையைப் பின்பற்றுகிறது: பொது பதிவுகள், OSINT, RTI மற்றும் பொறுப்பான வெளிப்படுத்தல் — ஹேக்கிங் இல்லை, திருடப்பட்ட தரவு இல்லை.",
  "about_ref": "முந்தைய பணி: KillerLoanApps · BFIL Consent Scam · Fintech Governance RTI Program",
  "about_links": "cashlessconsumer.in · GitHub",
  "footer": "பொறுப்பான வெளிப்படுத்தல் கொள்கைகளின் கீழ் வெளியிடப்பட்டது. © ஜூன் 2026. Srikanth L, CashlessConsumer ஆல் அறிக்கை.",
  "timeline_intro": "It took ~18 days for a trivial auth-gate fix. A fix that should have been there from day one.",
  "h2_timeline": "Timeline",
  "ln_llms": "🤖 LLMs.txt",
  "p3": "இந்த பாதிப்பு ஜூன் 8 அன்று CERT-In-க்கு தெரிவிக்கப்பட்டு, ஜூன் 25 அன்று IDRBT ஆல் சரிசெய்யப்பட்டதாக உறுதிப்படுத்தப்பட்டது. ஆனால் ஆழமான பொறுப்புக்கூறல் கேள்விகள் நீடிக்கின்றன: செயல்முறை, மேற்பார்வை அல்லது ஒரு வெளிப்புற பாதுகாப்பு மதிப்பாய்வு கூட இல்லாமல் கட்டப்பட்ட ஒரு தேசிய பாதுகாப்பு உள்கட்டமைப்புக்கு RBI மற்றும் IDRBT-யில் யார் பொறுப்பு? IDRBT-யின் சொந்த VAPT ஒப்பந்ததாரரோ, உள் குழுவோ — முழு பயனர் தரவுத்தளமும் ஒரு வருடத்திற்கும் மேலாக பொதுவில் படிக்கக்கூடியதாக இருந்ததை ஏன் யாரும் கவனிக்கவில்லை?",
  "h2_scenarios": "ஒரு தீய நடிகர் என்ன செய்திருக்க முடியும்",
  "scenario1": "நீங்கள் <tt>curl</tt> உடன் ஒரு மோசடி நிபுணர் என்று கற்பனை செய்யுங்கள். நீங்கள் <strong>5,576 பயனர் பதிவுகளை</strong> பதிவிறக்கம் செய்கிறீர்கள் — பெயர்கள், மின்னஞ்சல் முகவரிகள், கைபேசி எண்கள், ஒவ்வொருவரும் பணிபுரியும் வங்கியின் பெயர். உங்களிடம் இப்போது ஃபிஷிங் தாக்குதலுக்கான துல்லிய இலக்கு பட்டியல் உள்ளது: 'அன்புடன் SBI கிளை மேலாளர் அவர்களே, உங்கள் .bank.in டொமைன் பதிவு காலாவதியாகிறது. புதுப்பிக்க இங்கே கிளிக் செய்யவும்.' இந்த மின்னஞ்சல்கள் உண்மையானவை போல் தெரிகின்றன, ஏனெனில் உண்மையான IDRBT போர்ட்டலுக்கு மட்டுமே தெரிந்திருக்க வேண்டிய உள் விவரங்களை அவை கொண்டுள்ளன. <strong>ஒரு சமரசம் செய்யப்பட்ட நற்சான்றிதழ்</strong> — கிளிக் செய்யும் ஒரு ஊழியர் — உங்களுக்கு அங்கீகரிக்கப்பட்ட போர்ட்டல் அணுகலை வழங்குகிறது. நீங்கள் இந்தியாவின் வங்கி டொமைன் பதிவேட்டின் உள்ளே இருக்கிறீர்கள்.",
  "scenario2": "உள்ளே, <strong>1,072 அனாதை சூப்பர் அட்மின் கணக்குகளை</strong> காண்கிறீர்கள் — எந்த நிறுவனத்துடனும் இணைக்கப்படாத கணக்குகள், அதாவது அவை எந்த வங்கியின் டொமைன் அமைப்புகளையும் மாற்ற முடியும். அவற்றின் bcrypt கடவுச்சொல் ஹாஷ்கள் நீங்கள் ஏற்கனவே பதிவிறக்கம் செய்த தரவில் உள்ளன. கடவுச்சொல் <tt>password123</tt>? நொடிகளில் உடைக்கப்பட்டது. <tt>sirsadccb.bank.in</tt> — ஒரு உண்மையான கூட்டுறவு வங்கி — இன் DNS A பதிவேட்டை அதன் சட்டப்பூர்வ சேவையகத்திலிருந்து மலிவான வெளிநாட்டு ஹோஸ்டில் உள்ள ஃபிஷிங் தளத்திற்கு மாற்றுகிறீர்கள். Let's Encrypt உங்களுக்கு இலவச SSL சான்றிதழை வழங்குகிறது. வாடிக்கையாளரின் உலாவி போலி தளத்தின் அருகில் பச்சை பேட்லாக்கைக் காட்டுகிறது. அவர்கள் தங்கள் பயனர்பெயர், கடவுச்சொல், OTP-ஐ உள்ளிடுகிறார்கள். நீங்கள் அவர்களின் கணக்கை காலி செய்கிறீர்கள். <strong>அவர்களுக்கு தெரிய எந்த வழியும் இல்லை</strong> — ஒவ்வொரு புலப்படும் சமிக்ஞையும் (<tt>.bank.in</tt> டொமைன், பேட்லாக், பழக்கமான அமைப்பு) இது சட்டப்பூர்வமானது என்று அவர்களுக்கு உணர்த்துகிறது.",
  "scenario3": "இந்த காட்சிகளில் எதற்கும் ஜீரோ-டே, ஃபயர்வால் பைபாஸ் அல்லது எக்ஸ்ப்ளாயிட் குறியீடு தேவைப்படவில்லை. 33 திறந்த எண்ட்பாயின்ட்களுக்கு எதிராக <tt>curl</tt> மட்டுமே. இவை நடைமுறைக்கு வராமல் இருந்ததற்கு ஒரே காரணம், CashlessConsumer முதலில் பாதிப்பைக் கண்டுபிடித்து, பொறுப்புடன் தெரிவித்தது — எந்த தீய நடிகரும் செய்வதற்கு முன்பு.",
  "data_footnote": "தரவு <a href='https://github.com/CCAgentOrg/bank-in-domains'>bank-in-domains</a> தினசரி தணிக்கைக்கு (CT பதிவுகள், Wayback Machine, urlscan.io 02:30 UTC-யில்) அளிக்கப்படுகிறது. PII மற்றும் நற்சான்றிதழ் ஹாஷ்கள் ஒருபோதும் வெளியிடப்படுவதில்லை — ஏற்கனவே பொதுவில் அணுகக்கூடிய டொமைன் பெயர்கள் மற்றும் மெட்டாடேட்டா மட்டுமே வெளியிடப்படுகிறது.",
  "h2_claims": "பாதுகாப்பு கூற்றுகள் vs உண்மை",
  "claims_intro": "IDRBT-யின் வெளியிடப்பட்ட <a href='https://registrar.idrbt.ac.in/assets/files/privacy%20policy.pdf'>தனியுரிமை &amp; பாதுகாப்புக் கொள்கை</a> டொமைன் பதிவு போர்ட்டலுக்கான பாதுகாப்பு தணிக்கை, அங்கீகாரம் மற்றும் தரவு பாதுகாப்பு பற்றி குறிப்பிட்ட கூற்றுகளை முன்வைக்கிறது. எங்கள் விசாரணை இந்த ஒவ்வொரு கூற்றும் பொய்யானது என கண்டறிந்தது.",
  "claims_caption": "இடது: IDRBT-யின் பாதுகாப்புக் கொள்கை கூறியது. வலது: எங்கள் விசாரணை கண்டறிந்தது.",
  "h3_claim1": "❌ கூற்று #1: 'தொடக்கத்திற்கு முன் பாதிப்புகளுக்காக தணிக்கை செய்யப்பட்டது — அனைத்தும் சரிசெய்யப்பட்டன'",
  "claims_text1": "பாதுகாப்புக் கொள்கை கூறுகிறது: <em>'தொடக்கத்திற்கு முன் இணையதளம் அறியப்பட்ட பயன்பாட்டு-நிலை பாதிப்புகளுக்காக தணிக்கை செய்யப்பட்டது, மேலும் அனைத்து அறியப்பட்ட பாதிப்புகளும் சரிசெய்யப்பட்டன.'</em> எங்கள் விசாரணை <strong>33+ அங்கீகாரம் தேவையில்லாத API எண்ட்பாயின்ட்களை</strong> கண்டறிந்தது, அவை முழு பயனர் தரவுத்தளம், பில்லிங் பதிவுகள், கணினி உள்ளமைவு மற்றும் DSC ப்ராக்ஸியை வெளிப்படுத்தின — ஒரு திறமையான பாதுகாப்பு தணிக்கை தவறவிட முடியாத ஒரு முழுமையான தோல்வி. மேலும், போர்ட்டலில் <strong>எந்த பாதிப்பு வெளிப்படுத்தல் திட்டமும் (security.txt) இல்லை</strong>, இதனால் ஆராய்ச்சியாளர்கள் அதிகாரப்பூர்வ வழிகள் மூலம் பிரச்சினைகளை தெரிவிப்பது சாத்தியமில்லாமல் போனது.",
  "h3_claim2": "❌ கூற்று #2: 'உள்ளடக்கம் அங்கீகரிக்கப்பட்டது'",
  "claims_text2": "கொள்கை கூறுகிறது: <em>'உள்ளடக்கம் அங்கீகரிக்கப்பட்டு பொதுத் தகவலுக்காக வழங்கப்படுகிறது.'</em> கண்டுபிடிக்கப்பட்ட ஒவ்வொரு எண்ட்பாயின்ட்டையும் அணுக <strong>பூஜ்ஜிய அங்கீகாரம்</strong> தேவைப்பட்டது — உள்நுழைவு இல்லை, API விசை இல்லை, அமர்வு குக்கீ இல்லை, டோக்கன் இல்லை. <tt>curl</tt> உடன் எவரும் முழு பயனர் தரவுத்தளத்தையும் பதிவிறக்கம் செய்ய முடியும். இந்தியாவின் வங்கி டொமைன் பதிவேட்டைப் பாதுகாத்த ஒரே விஷயம் தெளிவின்மை மூலம் பாதுகாப்பு மட்டுமே.",
  "h3_claim3": "❌ கூற்று #3: 'பொருந்தக்கூடிய சட்டங்களுக்கு இணங்கும் நடைமுறை பாதுகாப்புகள்'",
  "claims_text3": "கொள்கை உறுதியளிக்கிறது: <em>'பொருந்தக்கூடிய சட்டங்களுக்கு இணங்கும் உடல், மின்னணு மற்றும் நடைமுறை பாதுகாப்புகளை பராமரிப்பதன் மூலம் உங்கள் தனிப்பட்ட தகவலை நாங்கள் பாதுகாக்கிறோம்.'</em> 5,576 வங்கி ஊழியர்களின் bcrypt கடவுச்சொல் ஹாஷ்கள், தொலைபேசி எண்கள் மற்றும் சாதன கைரேகைகளை அங்கீகாரமின்றி வெளிப்படுத்துவது, டிஜிட்டல் தனிநபர் தரவு பாதுகாப்புச் சட்டம், 2023 மற்றும் RBI-யின் சொந்த சைபர் பாதுகாப்பு கட்டமைப்பின் (RBI/2023-24/90) கீழ் உள்ள ஒவ்வொரு தரவு பாதுகாப்புக் கொள்கையையும் மீறுகிறது.",
  "claims_callout": "<strong>அடிக்கோடு:</strong> IDRBT-யின் வெளியிடப்பட்ட பாதுகாப்புக் கொள்கை ஒரு கற்பனைப் படைப்பாகும். இணையதளம் பாதிப்புகளுக்காக தணிக்கை செய்யப்பட்டதாக அது கூறுகிறது, ஆனால் 33+ எண்ட்பாயின்ட்கள் திறந்திருந்தன. உள்ளடக்கம் அங்கீகரிக்கப்பட்டதாக அது கூறுகிறது, ஆனால் எந்த எண்ட்பாயின்ட்டுக்கும் உள்நுழைவு தேவைப்படவில்லை. நடைமுறை பாதுகாப்புகள் இருப்பதாக அது கூறுகிறது, ஆனால் போர்ட்டல் இந்தியாவின் தரவு பாதுகாப்புச் சட்டத்தையும் RBI-யின் சொந்த சைபர் கட்டமைப்பையும் மீறியது."
},
    "mr": {
  "label": "मराठी",
  "trans_d": "⚠️ AI-generated translation. English original is authoritative.",
  "tag": "सुरक्षा तपास",
  "h1": "IDRBT .bank.in: विश्वासाचा आधारस्तंभ ते डेटा गळती",
  "byline": "<strong>CashlessConsumer</strong> · <span class=\"date\">२८ जून २०२६</span>",
  "subtitle": "३३+ अनधिकृत API एंडपॉइंट्सनी ५,५७६ बँक कर्मचाऱ्यांची क्रेडेन्शियल्स एक वर्षाहून अधिक काळ उघडकीस आणली.",
  "lead": "भारताचे .bank.in हे RBI चे प्रमुख अँटी-फिशिंग उपक्रम होते — एक डोमेन प्रत्यय जो नागरिक विश्वासाने वापरू शकतील असा आधारस्तंभ म्हणून अभिप्रेत होता. त्याऐवजी, हे बँकिंग डोमेन जारी करणाऱ्या पोर्टलनेच स्वतःकडील सर्व क्रेडेन्शियल्स गळती केल्या.",
  "p1": "IDRBT डोमेन नोंदणी पोर्टल (registrar.idrbt.ac.in) — भारताच्या .bank.in बँकिंग नेमस्पेसचा एकमेव नोंदणीकर्ता — ने आपली संपूर्ण REST API ३३+ अनधिकृत एंडपॉइंट्सद्वारे उघडकीस आणली. curl असलेला कोणीही सर्व ५,५७६ बँक कर्मचाऱ्यांचे bcrypt पासवर्ड हॅशेस, मोबाइल क्रमांक, ईमेल पत्ते, लॉगिन IP पत्ते आणि डिव्हाइस फिंगरप्रिंट्स मिळवू शकत होता — ज्यांच्यावर भारताचे बँकिंग डोमेन व्यवस्थापित करण्याची जबाबदारी सोपवण्यात आली होती.",
  "p2": "हे पोर्टल IKCON टेक्नॉलॉजीजने कोणत्याही सार्वजनिक निविदेशिवाय बांधले होते, जे IDRBT च्या स्वतःच्या खरेदी हँडबुकचे उल्लंघन आहे. IKCON कर्मचाऱ्यांकडे २२ खाती होती, त्यापैकी ३ जागतिक सुपर अॅडमिन प्रवेशासह होती.",
  "callout_text": "ही असुरक्षा CERT-In ला (८ जून, ०५:३० UTC) कळवण्यात आली आणि IDRBT ने २५ जून २०२६ रोजी ती दुरुस्त केल्याची पुष्टी केली. उघडकीस आलेले एंडपॉइंट्स आता प्रवेशयोग्य नाहीत.",
  "eli5": ".bank.in चा विचार करा एका खास कुलूप म्हणून जे RBI ने प्रत्येक बँक संकेतस्थळावर लावले आहे जेणेकरून ते खरे आहे हे तुम्हाला कळेल. या तपासात असे आढळले की ते कुलूप बनवणाऱ्याची स्वतःची यंत्रणा सर्व चाव्या गळत करत होती — आणि अहवाल स्पष्ट करतो कसे, का हे महत्त्वाचे आहे, आणि अजून काय खराब आहे.",
  "h2_data": "मुक्त डेटा",
  "h2_links": "दुवे",
  "dl_report": "📄 संपूर्ण अहवाल डाउनलोड करा (PDF)",
  "dl_open": "📦 मुक्त डेटा आणि डेटासेट्स",
  "ln_code": "💻 स्रोत कोड",
  "ln_audit": "🔍 दैनिक ऑडिट फीड",
  "ln_archive": "📋 पुरावा संग्रह",
  "about_title": "CashlessConsumer",
  "about_text": "भारतातील डिजिटल पेमेंट उद्योगाचा मागोवा ठेवणारा एक ग्राहक समूह, जो निष्पक्ष रोखरहित समाजासाठी जागरूकता स्रोत, तांत्रिक विश्लेषण, मुक्त डेटा आणि धोरणात्मक इनपुट तयार करतो. हा तपास सातत्यपूर्ण पद्धतीचे अनुसरण करतो: सार्वजनिक नोंदी, OSINT, RTI आणि जबाबदार प्रकटीकरण — कोणतीही हॅकिंग नाही, चोरीचा डेटा नाही, प्रतिकूल तंत्रे नाहीत.",
  "about_ref": "पूर्वीचे काम: KillerLoanApps · BFIL Consent Scam · Fintech Governance RTI Program",
  "about_links": "cashlessconsumer.in · GitHub",
  "footer": "जबाबदार प्रकटीकरण तत्त्वांनुसार प्रकाशित. © जून २०२६. अहवाल: Srikanth L, CashlessConsumer.",
  "timeline_intro": "It took ~18 days for a trivial auth-gate fix. A fix that should have been there from day one.",
  "h2_timeline": "Timeline",
  "ln_llms": "🤖 LLMs.txt",
  "p3": "ही भेद्यता ८ जून रोजी CERT-In ला कळविण्यात आली आणि २५ जून रोजी IDRBT ने ती दुरुस्त केल्याची पुष्टी केली. पण मूलभूत जबाबदारीचे प्रश्न अजूनही कायम आहेत: प्रक्रिया, देखरेख किंवा एकाही बाह्य सुरक्षा पुनरावलोकनाशिवाय बांधलेल्या राष्ट्रीय सुरक्षा पायाभूत सुविधेसाठी RBI आणि IDRBT मध्ये कोण जबाबदार आहे? एका वर्षाहून अधिक काळ संपूर्ण वापरकर्ता डेटाबेस सार्वजनिकरित्या वाचनीय असताना — IDRBT च्या स्वतःच्या VAPT कंत्राटदाराने किंवा अंतर्गत टीमने — हे कोणीही का लक्षात घेतले नाही?",
  "h2_scenarios": "एक दुर्भावनापूर्ण व्यक्ती काय करू शकली असती",
  "scenario1": "कल्पना करा की तुम्ही <tt>curl</tt> असलेले फसवणूक करणारे व्यक्ती आहात. तुम्ही <strong>५,५७६ वापरकर्ता नोंदी</strong> डाउनलोड करता — नावे, ईमेल पत्ते, मोबाइल क्रमांक, प्रत्येक व्यक्ती ज्या बँकेत काम करता है। अब आपके पास स्पीअर-फिशिंगसाठी अचूक लक्ष्यित यादी आहे: 'प्रिय SBI शाखा व्यवस्थापक, तुमची .bank.in डोमेन नोंदणी कालबाह्य होत आहे. नूतनीकरणसाठी येथे क्लिक करा.' हे ईमेल वैध दिसतात कारण त्यात फक्त वास्तविक IDRBT पोर्टललाच माहित असलेले अंतर्गत तपशील आहेत. <strong>एक तडजोड केलेले क्रेडेन्शियल</strong> — एक कर्मचारी जो क्लिक करतो — तुम्हाला प्रमाणित पोर्टल प्रवेश देते. तुम्ही भारताच्या बँकिंग डोमेन नोंदणीमध्ये आहात.",
  "scenario2": "आत, तुम्हाला <strong>१,०७२ अनाथ सुपर अ‍ॅडमिन खाती</strong> सापडतात — कोणत्याही संस्थेशी संलग्न नसलेली खाती, म्हणजे ती कोणत्याही बँकेच्या डोमेन सेटिंग्जमध्ये बदल करू शकतात. त्यांचे bcrypt पासवर्ड हॅश तुम्ही आधीच डाउनलोड केलेल्या डेटामध्ये आहेत. पासवर्ड <tt>password123</tt>? सेकंदात क्रॅक. तुम्ही <tt>sirsadccb.bank.in</tt> — एक वास्तविक सहकारी बँक — चा DNS A रेकॉर्ड त्याच्या वैध सर्व्हरवरून एका स्वस्त परदेशी होस्टवरील फिशिंग साइटवर बदलता. Let's Encrypt तुम्हाला मोफत SSL प्रमाणपत्र देते. ग्राहकाचा ब्राउझर बनावट साइटजवळ हिरवा पॅडलॉक दाखवतो. ते त्यांचे वापरकर्तानाव, पासवर्ड, OTP प्रविष्ट करतात. तुम्ही त्यांचे खाते रिकामे करता. <strong>त्यांना कळण्याचा कोणताही मार्ग नाही</strong> — प्रत्येक दिसणारा सिग्नल (<tt>.bank.in</tt> डोमेन, पॅडलॉक, परिचित मांडणी) त्यांना हे वैध असल्याचे सांगतो.",
  "scenario3": "यापैकी कोणत्याही परिस्थितीसाठी झिरो-डे, फायरवॉल बायपास किंवा एक्सप्लॉइट कोडची आवश्यकता नव्हती. फक्त ३३ खुल्या एंडपॉईंट्सवर <tt>curl</tt> पुरेसे होते. या परिस्थिती प्रत्यक्षात न येण्याचे एकमेव कारण म्हणजे CashlessConsumer ने कोणत्याही दुर्भावनापूर्ण व्यक्तीपूर्वी ही भेद्यता प्रथम शोधून जबाबदारीने कळवली.",
  "data_footnote": "डेटा <a href='https://github.com/CCAgentOrg/bank-in-domains'>bank-in-domains</a> दैनंदिन ऑडिटमध्ये फीड होतो (CT लॉग, Wayback Machine, urlscan.io ०२:३० UTC वर). PII आणि क्रेडेन्शियल हॅश कधीही प्रकाशित केले जात नाहीत — फक्त डोमेन नावे आणि मेटाडेटा जे आधीच सार्वजनिकरित्या सुलभ होते.",
  "h2_claims": "सुरक्षा दावे वि. वास्तविकता",
  "claims_intro": "IDRBT च्या प्रकाशित <a href='https://registrar.idrbt.ac.in/assets/files/privacy%20policy.pdf'>गोपनीयता आणि सुरक्षा धोरण</a> डोमेन नोंदणी पोर्टलसाठी सुरक्षा ऑडिटिंग, प्रमाणीकरण आणि डेटा संरक्षणाबाबत विशिष्ट दावे करते. आमच्या तपासणीत हे सर्व दावे खोटे असल्याचे आढळले.",
  "claims_caption": "डावीकडे: IDRBT च्या सुरक्षा धोरणाने काय दावा केला. उजवीकडे: आमच्या तपासणीत काय आढळले.",
  "h3_claim1": "❌ दावा #१: 'लाँचपूर्वी भेद्यता तपासल्या — सर्व दुरुस्त केल्या'",
  "claims_text1": "सुरक्षा धोरण दावा करते: <em>'लाँचपूर्वी वेबसाइटचे ज्ञात ऍप्लिकेशन-स्तरीय भेद्यता तपासले गेले आणि सर्व ज्ञात भेद्यता दुरुस्त करण्यात आली.'</em> आमच्या तपासणीत <strong>३३+ प्रमाणीकरण नसलेले API एंडपॉईंट्स</strong> आढळले ज्यांनी संपूर्ण वापरकर्ता डेटाबेस, बिलिंग रेकॉर्ड, सिस्टम कॉन्फिगरेशन आणि DSC प्रॉक्सी उघड केला — एक सर्वसमावेशक अपयश जे कोणत्याही सक्षम सुरक्षा ऑडिटने चुकवू शकले नसते. पोर्टलवर <strong>कोणताही भेद्यता प्रकटीकरण कार्यक्रम (security.txt) नव्हता</strong>, ज्यामुळे संशोधकांना अधिकृत मार्गांद्वारे समस्या नोंदवणे अशक्य झाले.",
  "h3_claim2": "❌ दावा #२: 'सामग्री प्रमाणित आहे'",
  "claims_text2": "धोरण सांगते: <em>'सामग्री प्रमाणित आहे आणि सामान्य माहितीसाठी प्रदान केली आहे.'</em> शोधलेल्या प्रत्येक एंडपॉईंटवर प्रवेश करण्यासाठी <strong>शून्य प्रमाणीकरण</strong> आवश्यक होते — कोणतेही लॉगिन, API की, सत्र कुकी किंवा टोकन नाही. <tt>curl</tt> असलेला कोणीही संपूर्ण वापरकर्ता डेटाबेस डाउनलोड करू शकला असता. भारताच्या बँकिंग डोमेन नोंदणीचे संरक्षण करणारी एकमेव गोष्ट म्हणजे अस्पष्टतेद्वारे सुरक्षा होती.",
  "h3_claim3": "❌ दावा #३: 'लागू कायद्यांचे पालन करणाऱ्या प्रक्रियात्मक संरक्षण उपाययोजना'",
  "claims_text3": "धोरण आश्वासन देते: <em>'आम्ही लागू कायद्यांचे पालन करणाऱ्या भौतिक, इलेक्ट्रॉनिक आणि प्रक्रियात्मक संरक्षण उपाययोजना राखून तुमची वैयक्तिक माहिती संरक्षित करतो.'</em> प्रमाणीकरणाशिवाय ५,५७६ बँक कर्मचाऱ्यांचे bcrypt पासवर्ड हॅश, फोन क्रमांक आणि डिव्हाइस फिंगरप्रिंट्स उघड करणे हे डिजिटल वैयक्तिक डेटा संरक्षण अधिनियम, २०२३ आणि RBI च्या स्वतःच्या सायबर सुरक्षा फ्रेमवर्क (RBI/2023-24/90) अंतर्गत डेटा संरक्षणाच्या प्रत्येक तत्त्वाचे उल्लंघन करते.",
  "claims_callout": "<strong>तळ ओळ:</strong> IDRBT चे प्रकाशित सुरक्षा धोरण ही एक काल्पनिक कथा आहे. ते दावा करते की साइटची भेद्यता तपासणी झाली पण ३३+ एंडपॉईंट्स मोकळे होते. ते दावा करते की सामग्री प्रमाणित आहे पण कोणत्याही एंडपॉईंटसाठी लॉगिन आवश्यक नव्हते. ते प्रक्रियात्मक संरक्षण उपाययोजनांचे आश्वासन देते पण पोर्टलने भारताच्या डेटा संरक्षण कायद्याचे आणि RBI च्या स्वतःच्या सायबर फ्रेमवर्कचे उल्लंघन केले."
},
    "te": {
  "label": "తెలుగు",
  "trans_d": "⚠️ AI-generated translation. English original is authoritative.",
  "tag": "భద్రతా పరిశోధన",
  "h1": "IDRBT .bank.in: నమ్మకపు ఆధారం నుండి డేటా లీక్ వరకు",
  "byline": "<strong>క్యాష్‌లెస్ కన్స్యూమర్</strong> · <span class=\"date\">28 జూన్ 2026</span>",
  "subtitle": "33+ అనధికారీకృత API ఎండ్‌పాయింట్లు ఒక సంవత్సరానికి పైగా 5,576 బ్యాంకు ఉద్యోగుల ఆధారాలను బహిర్గతం చేశాయి.",
  "lead": "భారతదేశపు .bank.in అనేది RBI యొక్క ప్రధాన ఫిషింగ్ నిరోధక చొరవ — పౌరులు నమ్ముకోగలిగే ఒక డొమైన్ ప్రత్యయం. బదులుగా, ఈ బ్యాంకింగ్ డొమైన్లను జారీ చేసే పోర్టల్ తన వద్ద ఉన్న ప్రతి ఆధారాన్ని లీక్ చేసింది.",
  "p1": "IDRBT డొమైన్ రిజిస్ట్రేషన్ పోర్టల్ (registrar.idrbt.ac.in) — భారతదేశపు .bank.in బ్యాంకింగ్ నేమ్‌స్పేస్కు ప్రత్యేక రిజిస్ట్రార్ — 33+ అనధికారీకృత ఎండ్‌పాయింట్ల ద్వారా తన మొత్తం REST API‌ను బహిర్గతం చేసింది. curl ఉన్న ఎవరైనా భారతదేశ బ్యాంకింగ్ డొమైన్లను నిర్వహించే 5,576 మంది బ్యాంకు ఉద్యోగులందరి bcrypt పాస్‌వర్డ్ హ్యాష్లు, మొబైల్ నంబర్లు, ఇమెయిల్ చిరునామాలు, లాగిన్ IPలు మరియు డివైస్ ఫింగర్‌ప్రింట్లను పొందగలిగారు.",
  "p2": "ఈ పోర్టల్‌ను IKCON టెక్నాలజీస్ ఎటువంటి పబ్లిక్ టెండర్ లేకుండా నిర్మించింది, ఇది IDRBT యొక్క స్వంత సేకరణ హ్యాండ్‌బుక్‌ను ఉల్లంఘించింది. IKCON ఉద్యోగులు 3 గ్లోబల్ సూపర్ అడ్మిన్ యాక్సెస్‌తో సహా 22 ఖాతాలను కలిగి ఉన్నారు.",
  "callout_text": "ఈ దుర్బలత్వం CERT-Inకు నివేదించబడింది (జూన్ 8, 05:30 UTC) మరియు జూన్ 25, 2026న IDRBT ద్వారా పరిష్కరించబడినట్లు ధృవీకరించబడింది. బహిర్గతమైన ఎండ్‌పాయింట్లు ఇకపై అందుబాటులో లేవు.",
  "eli5": ".bank.in అనేది RBI మీరు నిజమైనది అని తెలుసుకోవడానికి ప్రతి బ్యాంకు వెబ్‌సైట్‌పై ఉంచిన ఒక ప్రత్యేక తాళం వంటిది అనుకోండి. ఈ పరిశోధనలో తాళం తయారీదారు యొక్క స్వంత వ్యవస్థ అన్ని తాళపు చెవులను లీక్ చేస్తున్నట్లు కనుగొనబడింది — మరియు నివేదిక ఎలా, ఎందుకు ముఖ్యమైనది మరియు ఇంకా ఏమి సరిచేయాల్సి ఉందో వివరిస్తుంది.",
  "h2_data": "ఓపెన్ డేటా",
  "h2_links": "లింక్‌లు",
  "dl_report": "📄 పూర్తి నివేదికను డౌన్‌లోడ్ చేయండి (PDF)",
  "dl_open": "📦 ఓపెన్ డేటా & డేటాసెట్‌లు",
  "ln_code": "💻 సోర్స్ కోడ్",
  "ln_audit": "🔍 రోజువారీ ఆడిట్ ఫీడ్",
  "ln_archive": "📋 సాక్ష్యం ఆర్కైవ్",
  "about_title": "CashlessConsumer",
  "about_text": "భారతదేశంలో డిజిటల్ చెల్లింపుల పరిశ్రమను ట్రాక్ చేస్తూ, సరసమైన నగదు రహిత సమాజం వైపు అవగాహన వనరులు, సాంకేతిక విశ్లేషణ, ఓపెన్ డేటా మరియు విధాన ఇన్‌పుట్‌లను ఉత్పత్తి చేస్తున్న వినియోగదారుల సమూహం. ఈ పరిశోధన స్థిరమైన పద్దతిని అనుసరిస్తుంది: పబ్లిక్ రికార్డులు, OSINT, RTI మరియు బాధ్యతాయుతమైన బహిర్గతం — హ్యాకింగ్ లేదు, దొంగిలించబడిన డేటా లేదు, విరోధ పద్ధతులు లేవు.",
  "about_ref": "ముందస్తు పని: KillerLoanApps · BFIL కన్సెంట్ స్కామ్ · ఫిన్‌టెక్ గవర్నెన్స్ RTI ప్రోగ్రామ్",
  "about_links": "cashlessconsumer.in · GitHub",
  "footer": "బాధ్యతాయుతమైన బహిర్గత సూత్రాల ప్రకారం ప్రచురించబడింది. © జూన్ 2026. నివేదిక: Srikanth L, CashlessConsumer.",
  "timeline_intro": "It took ~18 days for a trivial auth-gate fix. A fix that should have been there from day one.",
  "h2_timeline": "Timeline",
  "ln_llms": "🤖 LLMs.txt",
  "p3": "ఈ దుర్బలత్వం జూన్ 8న CERT-Inకి నివేదించబడింది మరియు జూన్ 25న IDRBT ద్వారా పరిష్కరించబడిందని ధృవీకరించబడింది. కానీ లోతైన జవాబుదారీతనం ప్రశ్నలు మిగిలే ఉన్నాయి: ఎటువంటి ప్రక్రియ, పర్యవేక్షణ లేదా ఒక్క బాహ్య భద్రతా సమీక్ష లేకుండా నిర్మించబడిన జాతీయ భద్రతా మౌలిక సదుపాయాలకు RBI మరియు IDRBTలో ఎవరు బాధ్యులు? ఒక సంవత్సరం పైగా మొత్తం వినియోగదారు డేటాబేస్ బహిరంగంగా చదవదగిన స్థితిలో ఉన్నట్లు — IDRBT యొక్క స్వంత VAPT కాంట్రాక్టర్ కాదు, అంతర్గత బృందం కాదు — ఎవరూ ఎందుకు గమనించలేదు?",
  "h2_scenarios": "దురుద్దేశపూరిత వ్యక్తి ఏమి చేసి ఉండవచ్చు",
  "scenario1": "మీరు <tt>curl</tt> ఉన్న మోసగాడు అని ఊహించుకోండి. మీరు <strong>5,576 వినియోగదారుల రికార్డులను</strong> డౌన్లోడ్ చేస్తారు — పేర్లు, ఇమెయిల్ చిరునామాలు, మొబైల్ నంబర్లు, ప్రతి వ్యక్తి పనిచేసే బ్యాంకు వివరాలు. ఇప్పుడు మీ వద్ద స్పియర్-ఫిషింగ్ కోసం ఖచ్చితమైన లక్ష్య జాబితా ఉంది: \"ప్రియమైన SBI బ్రాంచ్ మేనేజర్, మీ .bank.in డొమైన్ రిజిస్ట్రేషన్ గడువు ముగియబోతోంది. పునరుద్ధరించడానికి ఇక్కడ క్లిక్ చేయండి.\" ఈ ఇమెయిల్లు చట్టబద్ధంగా కనిపిస్తాయి ఎందుకంటే వాటిలో నిజమైన IDRBT పోర్టల్కు మాత్రమే తెలిసిన అంతర్గత వివరాలు ఉంటాయి. <strong>ఒక రాజీపడిన క్రెడెన్షియల్</strong> — క్లిక్ చేసే ఒక ఉద్యోగి — మీకు ప్రామాణీకరించబడిన పోర్టల్ యాక్సెస్ ఇస్తుంది. మీరు ఇండియా యొక్క బ్యాంకింగ్ డొమైన్ రిజిస్ట్రీ లోపల ఉన్నారు.",
  "scenario2": "లోపల, మీరు <strong>1,072 అనాథ సూపర్ అడ్మిన్ ఖాతాలను</strong> కనుగొంటారు — ఏ సంస్థకూ అనుబంధించబడని ఖాతాలు, అంటే అవి ఏ బ్యాంకు యొక్క డొమైన్ సెట్టింగ్లనైనా మార్చగలవు. వాటి bcrypt పాస్వర్డ్ హ్యాష్లు మీరు ఇప్పటికే డౌన్లోడ్ చేసిన డేటాలో ఉన్నాయి. పాస్వర్డ్ <tt>password123</tt>? సెకన్లలో క్రాక్ అవుతుంది. మీరు <tt>sirsadccb.bank.in</tt> — నిజమైన సహకార బ్యాంకు — యొక్క DNS A రికార్డును దాని చట్టబద్ధమైన సర్వర్ నుండి చౌకైన విదేశీ హోస్ట్లోని ఫిషింగ్ సైట్కు మారుస్తారు. Let's Encrypt మీకు ఉచిత SSL సర్టిఫికెట్ ఇస్తుంది. కస్టమర్ బ్రౌజర్ నకిలీ సైట్ పక్కన ఆకుపచ్చ ప్యాడ్లాక్ చూపిస్తుంది. వారు తమ యూజర్నేమ్, పాస్వర్డ్, OTP నమోదు చేస్తారు. మీరు వారి ఖాతాను ఖాళీ చేస్తారు. <strong>వారికి తెలుసుకోవడానికి మార్గం లేదు</strong> — ప్రతి కనిపించే సిగ్నల్ (<tt>.bank.in</tt> డొమైన్, ప్యాడ్లాక్, తెలిసిన లేఅవుట్) వారికి ఇది చట్టబద్ధమైనదని చెబుతుంది.",
  "scenario3": "ఈ సందర్భాలలో ఏదీ జీరో-డే, ఫైర్వాల్ బైపాస్ లేదా ఎక్స్ప్లాయిట్ కోడ్ అవసరం లేదు. కేవలం 33 ఓపెన్ ఎండ్పాయింట్లపై <tt>curl</tt> మాత్రమే. ఇవి వాస్తవంలో జరగకపోవడానికి ఏకైక కారణం ఏమిటంటే, ఏదైనా దురుద్దేశపూరిత నటుడికి ముందు — CashlessConsumer ఈ దుర్బలత్వాన్ని కనుగొని బాధ్యతాయుతంగా నివేదించింది.",
  "data_footnote": "డేటా <a href='https://github.com/CCAgentOrg/bank-in-domains'>bank-in-domains</a> రోజువారీ ఆడిట్లోకి ఫీడ్ అవుతుంది (CT లాగ్లు, Wayback Machine, urlscan.io 02:30 UTC వద్ద). PII మరియు క్రెడెన్షియల్ హ్యాష్లు ఎప్పుడూ ప్రచురించబడవు — ఇప్పటికే బహిరంగంగా అందుబాటులో ఉన్న డొమైన్ పేర్లు మరియు మెటాడేటా మాత్రమే ప్రచురించబడతాయి.",
  "h2_claims": "భద్రతా వాదనలు vs వాస్తవం",
  "claims_intro": "IDRBT యొక్క ప్రచురించిన <a href='https://registrar.idrbt.ac.in/assets/files/privacy%20policy.pdf'>ప్రైవసీ &amp; సెక్యూరిటీ పాలసీ</a> డొమైన్ రిజిస్ట్రేషన్ పోర్టల్ కోసం భద్రతా ఆడిటింగ్, ప్రామాణీకరణ మరియు డేటా రక్షణ గురించి నిర్దిష్ట వాదనలు చేస్తుంది. మా పరిశోధన ఈ వాదనలన్నీ అబద్ధమని కనుగొంది.",
  "claims_caption": "ఎడమ: IDRBT యొక్క భద్రతా విధానం ఏమి చెప్పింది. కుడి: మా పరిశోధన ఏమి కనుగొంది.",
  "h3_claim1": "❌ క్లెయిమ్ #1: \"ప్రారంభానికి ముందు దుర్బలత్వాల కోసం ఆడిట్ చేయబడింది — అన్నీ పరిష్కరించబడ్డాయి\"",
  "claims_text1": "సెక్యూరిటీ పాలసీ పేర్కొంటుంది: <em>\"ప్రారంభానికి ముందు వెబ్సైట్ తెలిసిన అప్లికేషన్-స్థాయి దుర్బలత్వాల కోసం ఆడిట్ చేయబడింది మరియు అన్ని తెలిసిన దుర్బలత్వాలు పరిష్కరించబడ్డాయి.\"</em> మా పరిశోధన <strong>33+ ప్రామాణీకరణ లేని API ఎండ్పాయింట్లను</strong> కనుగొంది, ఇవి మొత్తం వినియోగదారు డేటాబేస్, బిల్లింగ్ రికార్డులు, సిస్టమ్ కాన్ఫిగరేషన్ మరియు DSC ప్రాక్సీని బహిర్గతం చేశాయి — ఇది సమర్థవంతమైన భద్రతా ఆడిట్ తప్పక పట్టుకోగలిగే సమగ్ర వైఫల్యం. పోర్టల్లో <strong>ఎటువంటి దుర్బలత్వ బహిర్గత కార్యక్రమం (security.txt) లేదు</strong>, దీని వలన పరిశోధకులు అధికారీక ఛానెల్ల ద్వారా సమస్యలను నివేదించడం అసాధ్యం అయింది.",
  "h3_claim2": "❌ క్లెయిమ్ #2: \"కంటెంట్ ప్రామాణీకరించబడింది\"",
  "claims_text2": "పాలసీ పేర్కొంటుంది: <em>\"కంటెంట్ ప్రామాణీకరించబడింది మరియు సాధారణ సమాచారం కోసం అందించబడింది.\"</em> కనుగొనబడిన ప్రతి ఎండ్పాయింట్ను యాక్సెస్ చేయడానికి <strong>సున్నా ప్రామాణీకరణ</strong> అవసరం — లాగిన్ లేదు, API కీ లేదు, సెషన్ కుకీ లేదు, టోకెన్ లేదు. <tt>curl</tt> ఉన్న ఎవరైనా మొత్తం వినియోగదారు డేటాబేస్ను డౌన్లోడ్ చేయగలరు. ఇండియా యొక్క బ్యాంకింగ్ డొమైన్ రిజిస్ట్రీని రక్షిస్తున్న ఏకైక విషయం అస్పష్టత ద్వారా భద్రత మాత్రమే.",
  "h3_claim3": "❌ క్లెయిమ్ #3: \"వర్తించే చట్టాలకు అనుగుణంగా ఉండే విధానపరమైన రక్షణలు\"",
  "claims_text3": "పాలసీ హామీ ఇస్తుంది: <em>\"మేము భౌతిక, ఎలక్ట్రానిక్ మరియు విధానపరమైన రక్షణలను నిర్వహించడం ద్వారా మీ వ్యక్తిగత సమాచారాన్ని రక్షిస్తాము, ఇవి వర్తించే చట్టాలకు అనుగుణంగా ఉంటాయి.\"</em> 5,576 బ్యాంకు ఉద్యోగుల bcrypt పాస్వర్డ్ హ్యాష్లు, ఫోన్ నంబర్లు మరియు పరికర ఫింగర్ప్రింట్లను ప్రామాణీకరణ లేకుండా బహిర్గతం చేయడం డిజిటల్ పర్సనల్ డేటా ప్రొటెక్షన్ యాక్ట్, 2023 మరియు RBI యొక్క స్వంత సైబర్ సెక్యూరిటీ ఫ్రేమ్వర్క్ (RBI/2023-24/90) కింద డేటా రక్షణ యొక్క ప్రతి సూత్రాన్ని ఉల్లంఘిస్తుంది.",
  "claims_callout": "<strong>సారాంశం:</strong> IDRBT యొక్క ప్రచురించిన భద్రతా విధానం ఒక కల్పిత కథ. ఇది సైట్ దుర్బలత్వాల కోసం ఆడిట్ చేయబడిందని చెప్పింది కానీ 33+ ఎండ్పాయింట్లు తెరిచి ఉన్నాయి. ఇది కంటెంట్ ప్రామాణీకరించబడిందని చెప్పింది కానీ ఏ ఎండ్పాయింట్కు లాగిన్ అవసరం లేదు. ఇది విధానపరమైన రక్షణలు ఉన్నాయని చెప్పింది కానీ పోర్టల్ ఇండియా డేటా రక్షణ చట్టం మరియు RBI యొక్క స్వంత సైబర్ ఫ్రేమ్వర్క్ను ఉల్లంఘించింది."
},
    "gu": {
  "label": "ગુજરાતી",
  "trans_d": "⚠️ AI-generated translation. English original is authoritative.",
  "tag": "સુરક્ષા તપાસ",
  "h1": "IDRBT .bank.in: ટ્રસ્ટ એન્કરથી ડેટા લીક સુધી",
  "byline": "<strong>કેશલેસ કન્ઝ્યુમર</strong> · <span class=\"date\">28 જૂન 2026</span>",
  "subtitle": "33+ અનધિકૃત API એન્ડપોઈન્ટ્સે 5,576 બેંક કર્મચારીઓના ઓળખપત્રો એક વર્ષથી વધુ સમય સુધી ખુલ્લા મૂક્યા.",
  "lead": "ભારતનું <tt>.bank.in</tt> એ RBIનું ફ્લેગશિપ એન્ટિ-ફિશિંગ પહેલ હતું — એક ડોમેન સફિક્સ જે નાગરિકો વિશ્વાસ કરી શકે તેવો ટ્રસ્ટ એન્કર બનવાનો હતો. પરંતુ, આ બેંકિંગ ડોમેન્સ જારી કરનાર પોર્ટલ જ પોતાની પાસે રહેલા દરેક ઓળખપત્રને લીક કરી રહ્યું હતું.",
  "p1": "IDRBT ડોમેન રજિસ્ટ્રેશન પોર્ટલ (registrar.idrbt.ac.in) — ભારતના <tt>.bank.in</tt> બેંકિંગ નેમસ્પેસનો એકમાત્ર રજિસ્ટ્રાર — 33+ અનધિકૃત એન્ડપોઈન્ટ્સ દ્વારા તેની સમગ્ર REST API ખુલ્લી મૂકી હતી. curl ધરાવતો કોઈપણ વ્યક્તિ ભારતના બેંકિંગ ડોમેન્સના સંચાલન માટે વિશ્વસનીય તમામ 5,576 બેંક કર્મચારીઓના bcrypt પાસવર્ડ હેશ, મોબાઈલ નંબર, ઈમેઈલ સરનામા, લોગિન IP અને ઉપકરણ ફિંગરપ્રિન્ટ્સ મેળવી શકતા હતા.",
  "p2": "આ પોર્ટલ IKCON ટેક્નોલોજીસ દ્વારા કોઈપણ જાહેર ટેન્ડર વગર, IDRBTના પોતાના પ્રોક્યોરમેન્ટ હેન્ડબુકના ઉલ્લંઘનમાં બનાવવામાં આવ્યું હતું. IKCON કર્મચારીઓ પાસે 22 એકાઉન્ટ હતા જેમાંથી 3 વૈશ્વિક સુપર એડમિન એક્સેસ ધરાવતા હતા.",
  "callout_text": "આ નબળાઈ CERT-In ને (8 જૂન, 05:30 UTC) રિપોર્ટ કરવામાં આવી હતી અને IDRBT દ્વારા 25 જૂન, 2026ના રોજ તેને ઠીક કરવામાં આવી હોવાની પુષ્ટિ કરવામાં આવી હતી. ખુલ્લા એન્ડપોઈન્ટ્સ હવે સુલભ નથી.",
  "eli5": "<tt>.bank.in</tt> ને એક ખાસ તાળા તરીકે વિચારો જે RBIએ દરેક બેંકની વેબસાઈટ પર મૂક્યું છે જેથી તમને ખબર પડે કે તે અસલી છે. આ તપાસમાં જાણવા મળ્યું કે તાળા બનાવનારની પોતાની સિસ્ટમ બધી ચાવીઓ લીક કરી રહી હતી — અને રિપોર્ટ સમજાવે છે કે કેવી રીતે, શા માટે તે મહત્વપૂર્ણ છે, અને હજુ શું તૂટેલું છે.",
  "h2_data": "ઓપન ડેટા",
  "h2_links": "લિંક્સ",
  "dl_report": "📄 સંપૂર્ણ રિપોર્ટ ડાઉનલોડ કરો (PDF)",
  "dl_open": "📦 ઓપન ડેટા અને ડેટાસેટ્સ",
  "ln_code": "💻 સોર્સ કોડ",
  "ln_audit": "🔍 દૈનિક ઓડિટ ફીડ",
  "ln_archive": "📋 પુરાવા આર્કાઇવ",
  "about_title": "CashlessConsumer",
  "about_text": "એક ગ્રાહક સમૂહ જે ભારતમાં ડિજિટલ ચુકવણી ઉદ્યોગ પર નજર રાખે છે, ન્યાયી કેશલેસ સમાજ તરફ જાગૃતિ સંસાધનો, તકનીકી વિશ્લેષણ, ઓપન ડેટા અને નીતિ ઇનપુટ્સ ઉત્પન્ન કરે છે. આ તપાસ સતત પદ્ધતિને અનુસરે છે: જાહેર રેકોર્ડ્સ, OSINT, RTI અને જવાબદાર જાહેરાત — કોઈ હેકિંગ નહીં, કોઈ ચોરાયેલો ડેટા નહીં, કોઈ પ્રતિકૂળ તકનીક નહીં.",
  "about_ref": "Prior work: KillerLoanApps · BFIL Consent Scam · Fintech Governance RTI Program",
  "about_links": "cashlessconsumer.in · GitHub",
  "footer": "જવાબદાર જાહેરાત સિદ્ધાંતો હેઠળ પ્રકાશિત. © જૂન 2026. Srikanth L, CashlessConsumer દ્વારા રિપોર્ટ.",
  "timeline_intro": "It took ~18 days for a trivial auth-gate fix. A fix that should have been there from day one.",
  "h2_timeline": "Timeline",
  "ln_llms": "🤖 LLMs.txt",
  "p3": "આ સંવેદનશીલતા (vulnerability) 8 જૂને CERT-In ને જાણ કરવામાં આવી હતી અને 25 જૂને IDRBT દ્વારા તેને સુધારી દેવામાં આવી હોવાની પુષ્ટિ કરવામાં આવી હતી. પરંતુ ઊંડા જવાબદારીના પ્રશ્નો રહે છે: RBI અને IDRBT માં કોણ જવાબદાર છે એક રાષ્ટ્રીય સુરક્ષા ઈન્ફ્રાસ્ટ્રક્ચર માટે જે કોઈ પ્રક્રિયા, દેખરેખ અથવા એક પણ બાહ્ય સુરક્ષા સમીક્ષા વિના બનાવવામાં આવ્યું હતું? શા માટે કોઈએ — IDRBT ના પોતાના VAPT કોન્ટ્રાક્ટરે નહીં, આંતરિક ટીમે નહીં — નોંધ્યું નહીં કે સમગ્ર વપરાશકર્તા ડેટાબેઝ એક વર્ષથી વધુ સમયથી જાહેરમાં વાંચી શકાય તેવો હતો?",
  "h2_scenarios": "એક દુર્ભાવનાપૂર્ણ અભિનેતા શું કરી શક્યો હોત",
  "scenario1": "કલ્પના કરો કે તમે <tt>curl</tt> સાથેનો છેતરપિંડી કરનાર છો. તમે <strong>5,576 વપરાશકર્તા રેકોર્ડ્સ</strong> ડાઉનલોડ કરો છો — નામો, ઈમેલ સરનામાં, મોબાઈલ નંબર્સ, દરેક વ્યક્તિ જે બેંકમાં કામ કરે છે તેની ચોક્કસ બેંક. તમારી પાસે હવે સ્પીઅર-ફિશિંગ માટે ચોક્કસ નિશાનીવાળી યાદી છે: &quot;પ્રિય SBI શાખા પ્રબંધક, તમારી .bank.in ડોમેન નોંધણી સમાપ્ત થઈ રહી છે. નવીકરણ માટે અહીં ક્લિક કરો.&quot; આ ઈમેલ વૈધ લાગે છે કારણ કે તેમાં એવી આંતરિક વિગતો છે જે ફક્ત વાસ્તવિક IDRBT પોર્ટલને જ ખબર હોવી જોઈએ. <strong>એક સમાધાન થયેલું ઓળખપત્ર (credential)</strong> — એક કર્મચારી જે ક્લિક કરે છે — તમને પ્રમાણિત પોર્ટલ ઍક્સેસ આપે છે. તમે ભારતના બેંકિંગ ડોમેન રજિસ્ટ્રીની અંદર છો.",
  "scenario2": "અંદર, તમને <strong>1,072 અનાથ સુપર એડમિન ખાતા</strong> મળે છે — એવા ખાતા કે જેની સાથે કોઈ સંસ્થા જોડાયેલી નથી, એટલે કે તેઓ કોઈપણ બેંકના ડોમેન સેટિંગ્સ બદલી શકે છે. તેમના bcrypt પાસવર્ડ હેશ તમે પહેલેથી ડાઉનલોડ કરેલા ડેટામાં છે. પાસવર્ડ <tt>password123</tt>? સેકંડોમાં ક્રેક થઈ જાય. તમે <tt>sirsadccb.bank.in</tt> — એક વાસ્તવિક સહકારી બેંક — માટે DNS A રેકોર્ડ તેના વૈધ સર્વરથી બદલીને સસ્તા વિદેશી હોસ્ટ પરની ફિશિંગ સાઇટ પર મૂકો છો. લેટ્સ એન્ક્રિપ્ટ તમને મફત SSL પ્રમાણપત્ર આપે છે. ગ્રાહકનું બ્રાઉઝર નકલી સાઇટની બાજુમાં લીલો પેડલૉક બતાવે છે. તેઓ તેમનું વપરાશકર્તા નામ, પાસવર્ડ, OTP દાખલ કરે છે. તમે તેમનું ખાતું ખાલી કરો છો. <strong>તેમને જાણવાનો કોઈ રસ્તો નથી</strong> — દરેક દૃશ્યમાન સંકેત (<tt>.bank.in</tt> ડોમેન, પેડલૉક, પરિચિત લેઆઉટ) તેમને કહે છે કે આ વૈધ છે.",
  "scenario3": "આમાંથી કોઈપણ દૃશ્ય માટે ઝીરો-ડે, ફાયરવોલ બાયપાસ અથવા એક્સપ્લોઇટ કોડની જરૂર નહોતી. ફક્ત 33 ખુલ્લા એન્ડપોઇન્ટ્સ સામે <tt>curl</tt>. તેઓ વાસ્તવિકતા ન બન્યા તેનું એકમાત્ર કારણ એ છે કે CashlessConsumer એ સંવેદનશીલતા પ્રથમ શોધી કાઢી અને તેની જવાબદારીપૂર્વક જાણ કરી — કોઈપણ દુર્ભાવનાપૂર્ણ અભિનેતા પહેલાં.",
  "data_footnote": "ડેટા <a href='https://github.com/CCAgentOrg/bank-in-domains'>bank-in-domains</a> દૈનિક ઓડિટ (CT લોગ્સ, Wayback Machine, urlscan.io 02:30 UTC) માં ફીડ થાય છે. PII અને ક્રેડેન્શિયલ હેશ ક્યારેય પ્રકાશિત થતા નથી — ફક્ત ડોમેન નામો અને મેટાડેટા જે પહેલેથી જાહેરમાં સુલભ હતા.",
  "h2_claims": "સુરક્ષા દાવાઓ વિરુદ્ધ વાસ્તવિકતા",
  "claims_intro": "IDRBT ની પ્રકાશિત <a href='https://registrar.idrbt.ac.in/assets/files/privacy%20policy.pdf'>ગોપનીયતા &amp; સુરક્ષા નીતિ</a> ડોમેન રજિસ્ટ્રેશન પોર્ટલ માટે સુરક્ષા ઓડિટિંગ, પ્રમાણીકરણ અને ડેટા સંરક્ષણ વિશે ચોક્કસ દાવા કરે છે. અમારી તપાસમાં જાણવા મળ્યું કે આ દરેક દાવો ખોટો છે.",
  "claims_caption": "ડાબી બાજુ: IDRBT ની સુરક્ષા નીતિએ શું દાવો કર્યો હતો. જમણી બાજુ: અમારી તપાસમાં શું જાણવા મળ્યું.",
  "h3_claim1": "❌ દાવો #1: &quot;લોન્ચ પહેલાં સંવેદનશીલતાઓ માટે ઓડિટ કરવામાં આવ્યું — બધું સંબોધવામાં આવ્યું&quot;",
  "claims_text1": "સુરક્ષા નીતિ દાવો કરે છે: <em>&quot;લોન્ચ પહેલાં વેબસાઇટનું જાણીતી એપ્લિકેશન-સ્તરની સંવેદનશીલતાઓ માટે ઓડિટ કરવામાં આવ્યું હતું, અને બધી જાણીતી સંવેદનશીલતાને સંબોધવામાં આવી હતી.&quot;</em> અમારી તપાસમાં <strong>33+ અપ્રમાણિત API એન્ડપોઇન્ટ્સ</strong> મળી આવ્યા જે સમગ્ર વપરાશકર્તા ડેટાબેઝ, બિલિંગ રેકોર્ડ્સ, સિસ્ટમ કોન્ફિગરેશન અને DSC પ્રોક્સીને ખુલ્લા પાડતા હતા — એક વ્યાપક નિષ્ફળતા જે કોઈપણ સક્ષમ સુરક્ષા ઓડિટથી છૂપી ન રહી શકી. પોર્ટલ પાસે <strong>કોઈ સંવેદનશીલતા જાહેરાત કાર્યક્રમ (security.txt)</strong> પણ નહોતો, જે સંશોધકો માટે સત્તાવાર ચેનલો દ્વારા સમસ્યાઓની જાણ કરવી અશક્ય બનાવે છે.",
  "h3_claim2": "❌ દાવો #2: &quot;સામગ્રી પ્રમાણિત છે&quot;",
  "claims_text2": "નીતિ જણાવે છે: <em>&quot;સામગ્રી પ્રમાણિત છે અને સામાન્ય માહિતી માટે પ્રદાન કરવામાં આવે છે.&quot;</em> શોધાયેલ દરેક એન્ડપોઇન્ટને ઍક્સેસ કરવા માટે <strong>શૂન્ય પ્રમાણીકરણ</strong> જરૂરી હતું — કોઈ લૉગિન નહીં, કોઈ API કી નહીં, કોઈ સત્ર કૂકી નહીં, કોઈ ટોકન નહીં. <tt>curl</tt> ધરાવતો કોઈપણ વ્યક્તિ સમગ્ર વપરાશકર્તા ડેટાબેઝ ડાઉનલોડ કરી શકતો હતો. ભારતના બેંકિંગ ડોમેન રજિસ્ટ્રીનું રક્ષણ કરતી એકમાત્ર વસ્તુ અસ્પષ્ટતા દ્વારા સુરક્ષા (security through obscurity) હતી.",
  "h3_claim3": "❌ દાવો #3: &quot;લાગુ કાયદાઓનું પાલન કરતી પ્રક્રિયાગત સુરક્ષાઓ&quot;",
  "claims_text3": "નીતિ વચન આપે છે: <em>&quot;અમે ભૌતિક, ઇલેક્ટ્રોનિક અને પ્રક્રિયાગત સુરક્ષાઓ જાળવીને તમારી વ્યક્તિગત માહિતીનું રક્ષણ કરીએ છીએ જે લાગુ કાયદાઓનું પાલન કરે છે.&quot;</em> 5,576 બેંક કર્મચારીઓના bcrypt પાસવર્ડ હેશ, ફોન નંબર્સ અને ડિવાઇસ ફિંગરપ્રિન્ટ્સને પ્રમાણીકરણ વિના ખુલ્લા પાડવા એ ડિજિટલ પર્સનલ ડેટા પ્રોટેક્શન એક્ટ, 2023 હેઠળ ડેટા સંરક્ષણના દરેક સિદ્ધાંત અને RBI ના પોતાના સાયબર સુરક્ષા માળખા (RBI/2023-24/90) નું ઉલ્લંઘન કરે છે.",
  "claims_callout": "<strong>નીચે લીટી:</strong> IDRBT ની પ્રકાશિત સુરક્ષા નીતિ એક કાલ્પનિક કૃતિ છે. તે દાવો કરે છે કે સાઇટનું સંવેદનશીલતાઓ માટે ઓડિટ કરવામાં આવ્યું હતું પરંતુ 33+ એન્ડપોઇન્ટ્સ ખુલ્લા હતા. તે દાવો કરે છે કે સામગ્રી પ્રમાણિત છે પરંતુ કોઈપણ એન્ડપોઇન્ટને લૉગિનની જરૂર નહોતી. તે દાવો કરે છે કે પ્રક્રિયાગત સુરક્ષાઓ હતી પરંતુ પોર્ટલે ભારતના ડેટા સંરક્ષણ કાયદા અને RBI ના પોતાના સાયબર માળખાનું ઉલ્લંઘન કર્યું."
},
    "ur": {
  "label": "اردو",
  "trans_d": "⚠️ AI-generated translation. English original is authoritative.",
  "tag": "سیکیورٹی تفتیش",
  "h1": "IDRBT .bank.in: بھروسے کے مرکز سے ڈیٹا لیک تک",
  "byline": "<strong>کیش لیس کنزیومر</strong> · <span class=\"date\">28 جون 2026</span>",
  "subtitle": "33+ غیر مصدقہ API اینڈ پوائنٹس نے 5,576 بینک ملازمین کی اسناد ایک سال سے زائد عرصے تک ظاہر کیں۔",
  "lead": "ہندوستان کا .bank.in RBI کا پرچم بردار اینٹی فشنگ اقدام تھا — ایک ڈومین سفیٹکس جو شہریوں کے بھروسے کا مرکز بننا تھا۔ اس کے برعکس، ان بینکنگ ڈومینز جاری کرنے والا پورٹل ہی اپنے پاس موجود ہر اسناد کو لیک کر بیٹھا۔",
  "p1": "IDRBT ڈومین رجسٹریشن پورٹل (registrar.idrbt.ac.in) — ہندوستان کے .bank.in بینکنگ نام کی جگہ کا واحد رجسٹرار — نے اپنی پوری REST API کو 33+ غیر مصدقہ اینڈ پوائنٹس کے ذریعے ظاہر کر دیا۔ curl والا کوئی بھی شخص ان تمام 5,576 بینک ملازمین کے bcrypt پاس ورڈ ہیشز، موبائل نمبرز، ای میل پتے، لاگین IPs، اور ڈیوائس فنگر پرنٹس حاصل کر سکتا تھا جنہیں ہندوستان کے بینکنگ ڈومینز کے انتظام کے لیے قابل اعتماد سمجھا جاتا تھا۔",
  "p2": "یہ پورٹل IKCON ٹیکنالوجیز نے بغیر کسی عوامی ٹینڈر کے بنایا تھا، جو IDRBT کی اپنی خریداری ہینڈ بک کی خلاف ورزی ہے۔ IKCON کے ملازمین کے 22 اکاؤنٹس تھے جن میں 3 عالمی سپر ایڈمن رسائی والے تھے۔",
  "callout_text": "یہ کمزوری CERT-In کو (8 جون، 05:30 UTC) کو رپورٹ کی گئی تھی اور IDRBT نے 25 جون 2026 کو اسے ٹھیک کرنے کی تصدیق کی۔ ظاہر شدہ اینڈ پوائنٹس اب قابل رسائی نہیں ہیں۔",
  "eli5": "تصور کریں کہ .bank.in ایک خاص تالا ہے جو RBI نے ہر بینک کی ویب سائٹ پر لگایا تاکہ آپ جان سکیں کہ یہ اصلی ہے۔ اس تفتیش میں پتا چلا کہ تالا بنانے والے کا اپنا نظام تمام چابیاں لیک کر رہا تھا — اور رپورٹ بتاتی ہے کہ کیسے، کیوں یہ اہم ہے، اور ابھی کیا ٹوٹا ہوا ہے۔",
  "h2_data": "اوپن ڈیٹا",
  "h2_links": "لنکس",
  "dl_report": "📄 مکمل رپورٹ ڈاؤن لوڈ کریں (PDF)",
  "dl_open": "📦 اوپن ڈیٹا اور ڈیٹاسیٹس",
  "ln_code": "💻 سورس کوڈ",
  "ln_audit": "🔍 روزانہ آڈٹ فیڈ",
  "ln_archive": "📋 ثبوت آرکائیو",
  "about_title": "کیش لیس کنزیومر",
  "about_text": "ایک صارفین کا اجتماع جو ہندوستان میں ڈیجیٹل ادائیگیوں کی صنعت پر نظر رکھتا ہے، ایک منصفانہ کیش لیس معاشرے کے لیے آگاہی وسائل، تکنیکی تجزیہ، اوپن ڈیٹا اور پالیسی ان پٹ تیار کرتا ہے۔ یہ تفتیش ایک مستقل طریقہ کار پر عمل کرتی ہے: عوامی ریکارڈ، OSINT، RTI، اور ذمہ دارانہ انکشاف — کوئی ہیکنگ، کوئی چوری شدہ ڈیٹا، کوئی مخالفانہ تکنیک نہیں۔",
  "about_ref": "پچھلا کام: KillerLoanApps · BFIL Consent Scam · Fintech Governance RTI Program",
  "about_links": "cashlessconsumer.in · GitHub",
  "footer": "ذمہ دارانہ انکشاف کے اصولوں کے تحت شائع کیا گیا۔ © جون 2026۔ رپورٹ بہ از Srikanth L، CashlessConsumer۔",
  "timeline_intro": "It took ~18 days for a trivial auth-gate fix. A fix that should have been there from day one.",
  "h2_timeline": "Timeline",
  "ln_llms": "🤖 LLMs.txt",
  "p3": "یہ خطرہ 8 جون کو CERT-In کو رپورٹ کیا گیا اور 25 جون کو IDRBT نے اسے ٹھیک کرنے کی تصدیق کی۔ لیکن احتساب کے گہرے سوالات باقی ہیں: RBI اور IDRBT میں کون ذمہ دار ہے اس قومی سلامتی کے بنیادی ڈھانچے کے لیے جو بغیر کسی عمل، نگرانی، یا کسی ایک بیرونی سیکیورٹی جائزے کے بنایا گیا؟ کسی نے کیوں نہیں — نہ IDRBT کے اپنے VAPT ٹھیکیدار نے، نہ اندرونی ٹیم نے — دیکھا کہ پورا یوزر ڈیٹا بیس ایک سال سے عوامی طور پر پڑھنے کے قابل تھا؟",
  "h2_scenarios": "ایک بدنیت اداکار کیا کر سکتا تھا",
  "scenario1": "تصور کریں کہ آپ <tt>curl</tt> والے دھوکہ باز ہیں۔ آپ <strong>5,576 یوزر ریکارڈ</strong> ڈاؤن لوڈ کرتے ہیں — نام، ای میل پتے، موبائل نمبر، وہ بینک جہاں ہر شخص کام کرتا ہے۔ اب آپ کے پاس اسپیئر فشنگ کے لیے ایک عین ہدف بند فہرست ہے: \"محترم SBI برانچ مینیجر، آپ کی .bank.in ڈومین رجسٹریشن ختم ہو رہی ہے۔ تجدید کے لیے یہاں کلک کریں۔\" یہ ای میلز جائز لگتی ہیں کیونکہ ان میں وہ اندرونی تفصیلات ہوتی ہیں جو صرف اصلی IDRBT پورٹل کو معلوم ہونی چاہئیں۔ <strong>ایک سمجھوتہ شدہ اسناد</strong> — ایک ملازم جو کلک کرتا ہے — آپ کو تصدیق شدہ پورٹل تک رسائی دیتی ہیں۔ آپ ہندوستان کے بینکنگ ڈومین رجسٹری میں داخل ہو چکے ہیں۔",
  "scenario2": "اندر، آپ کو <strong>1,072 یتیم سپر ایڈمن اکاؤنٹس</strong> ملتے ہیں — ایسے اکاؤنٹس جن کے ساتھ کوئی تنظیم منسلک نہیں، یعنی وہ کسی بھی بینک کی ڈومین سیٹنگز تبدیل کر سکتے ہیں۔ ان کے bcrypt پاس ورڈ ہیشز اس ڈیٹا میں موجود ہیں جو آپ پہلے ہی ڈاؤن لوڈ کر چکے ہیں۔ پاس ورڈ <tt>password123</tt>؟ سیکنڈوں میں کریک۔ آپ <tt>sirsadccb.bank.in</tt> — ایک حقیقی کوآپریٹو بینک — کا DNS A ریکارڈ اس کے جائز سرور سے ایک سستے بیرونی ہوسٹ پر واقع فشنگ سائٹ پر تبدیل کر دیتے ہیں۔ Let's Encrypt آپ کو مفت SSL سرٹیفکیٹ دیتا ہے۔ صارف کا براؤزر جعلی سائٹ کے ساتھ سبز پیڈ لاک دکھاتا ہے۔ وہ اپنا یوزر نام، پاس ورڈ، OTP درج کرتے ہیں۔ آپ ان کا اکاؤنٹ خالی کر دیتے ہیں۔ <strong>انہیں پتہ چلنے کا کوئی طریقہ نہیں</strong> — ہر ظاہری اشارہ (<tt>.bank.in</tt> ڈومین، پیڈ لاک، مانوس ڈیزائن) انہیں بتاتا ہے کہ یہ جائز ہے۔",
  "scenario3": "ان میں سے کسی بھی منظر نامے کے لیے زیرو ڈے، فائر وال بائی پاس، یا ایکسپلائٹ کوڈ کی ضرورت نہیں تھی۔ صرف 33 کھلے اینڈ پوائنٹس کے خلاف <tt>curl</tt>۔ ان کے وقوع پذیر نہ ہونے کی واحد وجہ یہ ہے کہ CashlessConsumer نے پہلے خطرے کو دریافت کیا اور اسے ذمہ داری سے رپورٹ کیا — کسی بھی بدنیت اداکار سے پہلے۔",
  "data_footnote": "ڈیٹا <a href='https://github.com/CCAgentOrg/bank-in-domains'>bank-in-domains</a> روزانہ آڈٹ میں فیڈ ہوتا ہے (CT لاگز، Wayback Machine، urlscan.io 02:30 UTC پر)۔ PII اور اسناد کے ہیشز کبھی شائع نہیں کیے جاتے — صرف ڈومین نام اور میٹا ڈیٹا جو پہلے ہی عوامی طور پر قابل رسائی تھے۔",
  "h2_claims": "سیکیورٹی کے دعوے بمقابلہ حقیقت",
  "claims_intro": "IDRBT کی شائع کردہ <a href='https://registrar.idrbt.ac.in/assets/files/privacy%20policy.pdf'>Privacy &amp; Security Policy</a> ڈومین رجسٹریشن پورٹل کے لیے سیکیورٹی آڈٹ، تصدیق، اور ڈیٹا کے تحفظ کے بارے میں مخصوص دعوے کرتی ہے۔ ہماری تحقیقات نے پایا کہ یہ ہر ایک دعوہ جھوٹا ہے۔",
  "claims_caption": "بائیں: IDRBT کی سیکیورٹی پالیسی نے کیا دعویٰ کیا۔ دائیں: ہماری تحقیقات نے کیا پایا۔",
  "h3_claim1": "❌ دعویٰ #1: \"لانچ سے پہلے خطرات کے لیے آڈٹ کیا گیا — سب حل کر لیے گئے\"",
  "claims_text1": "سیکیورٹی پالیسی دعویٰ کرتی ہے: <em>\"ویب سائٹ کو لانچ سے پہلے معلوم ایپلیکیشن-سطح کے خطرات کے لیے آڈٹ کیا گیا تھا، اور تمام معلوم خطرات کو حل کر لیا گیا تھا۔\"</em> ہماری تحقیقات نے <strong>33+ غیر تصدیق شدہ API اینڈ پوائنٹس</strong> پائے جو پورا یوزر ڈیٹا بیس، بلنگ ریکارڈز، سسٹم کنفیگریشن، اور DSC پراکسی کو بے نقاب کر رہے تھے — ایک جامع ناکامی جسے کوئی بھی قابل سیکیورٹی آڈٹ نظر انداز نہیں کر سکتا تھا۔ پورٹل پر <strong>کوئی وُلنریبلٹی ڈسکلوژر پروگرام (security.txt) بھی نہیں تھا</strong>، جس سے محققین کے لیے سرکاری چینلز کے ذریعے مسائل کی رپورٹ کرنا ناممکن ہو گیا تھا۔",
  "h3_claim2": "❌ دعویٰ #2: \"مواد تصدیق شدہ ہے\"",
  "claims_text2": "پالیسی کہتی ہے: <em>\"مواد تصدیق شدہ ہے اور عام معلومات کے لیے فراہم کیا گیا ہے۔\"</em> دریافت شدہ ہر اینڈ پوائنٹ تک رسائی کے لیے <strong>صفر تصدیق</strong> درکار تھی — کوئی لاگ ان، کوئی API کلید، کوئی سیشن کوکی، کوئی ٹوکن نہیں۔ <tt>curl</tt> رکھنے والا کوئی بھی شخص پورا یوزر ڈیٹا بیس ڈاؤن لوڈ کر سکتا تھا۔ ہندوستان کے بینکنگ ڈومین رجسٹری کی حفاظت کرنے والی واحد چیز ابہام کے ذریعے سیکیورٹی تھی۔",
  "h3_claim3": "❌ دعویٰ #3: \"قابل اطلاق قوانین کی تعمیل کرنے والے طریقہ کار کے تحفظات\"",
  "claims_text3": "پالیسی وعدہ کرتی ہے: <em>\"ہم آپ کی ذاتی معلومات کو جسمانی، الیکٹرانک، اور طریقہ کار کے تحفظات برقرار رکھ کر محفوظ رکھتے ہیں جو قابل اطلاق قوانین کی تعمیل کرتے ہیں۔\"</em> 5,576 بینک ملازمین کے bcrypt پاس ورڈ ہیشز، فون نمبرز، اور ڈیوائس فنگر پرنٹس کو بغیر تصدیق کے بے نقاب کرنا ڈیجیٹل پرسنل ڈیٹا پروٹیکشن ایکٹ، 2023، اور RBI کے اپنے سائبرسیکیورٹی فریم ورک (RBI/2023-24/90) کے تحت ڈیٹا کے تحفظ کے ہر اصول کی خلاف ورزی ہے۔",
  "claims_callout": "<strong>نتیجہ:</strong> IDRBT کی شائع کردہ سیکیورٹی پالیسی ایک افسانوی تحریر ہے۔ یہ دعویٰ کرتی ہے کہ سائٹ کا خطرات کے لیے آڈٹ کیا گیا لیکن 33+ اینڈ پوائنٹس کھلے تھے۔ یہ دعویٰ کرتی ہے کہ مواد تصدیق شدہ ہے لیکن کسی بھی اینڈ پوائنٹ کو لاگ ان کی ضرورت نہیں تھی۔ یہ دعویٰ کرتی ہے کہ طریقہ کار کے تحفظات ہیں لیکن پورٹل نے ہندوستان کے ڈیٹا کے تحفظ کے قانون اور RBI کے اپنے سائبر فریم ورک کی خلاف ورزی کی۔"
},
    "kn": {
  "label": "ಕನ್ನಡ",
  "trans_d": "⚠️ AI-generated translation. English original is authoritative.",
  "tag": "ಭದ್ರತಾ ತನಿಖೆ",
  "h1": "IDRBT .bank.in: ನಂಬಿಕೆಯ ಆಧಾರಸ್ತಂಭದಿಂದ ಡೇಟಾ ಸೋರಿಕೆಯವರೆಗೆ",
  "byline": "<strong>ಕ್ಯಾಷ್ಲೆಸ್ ಕನ್ಸ್ಯೂಮರ್</strong> · <span class=\"date\">28 ಜೂನ್ 2026</span>",
  "subtitle": "33+ ಅನಧಿಕೃತ API ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳು ಒಂದು ವರ್ಷಕ್ಕೂ ಹೆಚ್ಚು ಕಾಲ 5,576 ಬ್ಯಾಂಕ್ ಉದ್ಯೋಗಿಗಳ ರುಜುವಾತುಗಳನ್ನು ಸೋರಿಕೆ ಮಾಡಿದವು.",
  "lead": "ಭಾರತದ .bank.in RBIನ ಪ್ರಮುಖ ಆಂಟಿ-ಫಿಶಿಂಗ್ ಉಪಕ್ರಮವಾಗಿತ್ತು — ನಾಗರಿಕರು ನಂಬಬಹುದಾದ ಭದ್ರತಾ ಆಧಾರಸ್ತಂಭವಾಗಬೇಕಿದ್ದ ಡೊಮೈನ್ ಸಫಿಕ್ಸ್. ಬದಲಿಗೆ, ಈ ಬ್ಯಾಂಕಿಂಗ್ ಡೊಮೈನ್‌ಗಳನ್ನು ನೀಡುವ ಪೋರ್ಟಲ್‌ನಲ್ಲಿಯೇ ತನ್ನ ಬಳಿಯಿದ್ದ ಪ್ರತಿಯೊಂದು ರುಜುವಾತನ್ನೂ ಸೋರಿಕೆ ಮಾಡಿತು.",
  "p1": "IDRBT ಡೊಮೈನ್ ನೋಂದಣಿ ಪೋರ್ಟಲ್ (registrar.idrbt.ac.in) — ಭಾರತದ .bank.in ಬ್ಯಾಂಕಿಂಗ್ ನೇಮ್‌ಸ್ಪೇಸ್‌ನ ಏಕೈಕ ನೋಂದಾಧಿಕಾರಿ — 33+ ಅನಧಿಕೃತ ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳ ಮೂಲಕ ತನ್ನ ಸಂಪೂರ್ಣ REST API ಅನ್ನು ಬಹಿರಂಗಪಡಿಸಿತು. curl ಹೊಂದಿರುವ ಯಾರಾದರೂ ಭಾರತದ ಬ್ಯಾಂಕಿಂಗ್ ಡೊಮೈನ್‌ಗಳನ್ನು ನಿರ್ವಹಿಸುವ ಜವಾಬ್ದಾರಿ ಹೊಂದಿರುವ ಎಲ್ಲಾ 5,576 ಬ್ಯಾಂಕ್ ಉದ್ಯೋಗಿಗಳ bcrypt ಪಾಸ್‌ವರ್ಡ್ ಹ್ಯಾಶ್‌ಗಳು, ಮೊಬೈಲ್ ಸಂಖ್ಯೆಗಳು, ಇಮೇಲ್ ವಿಳಾಸಗಳು, ಲಾಗಿನ್ IP ವಿಳಾಸಗಳು ಮತ್ತು ಸಾಧನದ ಫಿಂಗರ್‌ಪ್ರಿಂಟ್‌ಗಳನ್ನು ಪಡೆಯಬಹುದಿತ್ತು.",
  "p2": "ಪೋರ್ಟಲ್ ಅನ್ನು ಯಾವುದೇ ಸಾರ್ವಜನಿಕ ಟೆಂಡರ್ ಇಲ್ಲದೆ IKCON ಟೆಕ್ನಾಲಜೀಸ್ ನಿರ್ಮಿಸಿತ್ತು — IDRBTನ ಸ್ವಂತ ಸಂಗ್ರಹಣಾ ಕೈಪಿಡಿಯ ಉಲ್ಲಂಘನೆಯಲ್ಲಿ. IKCON ಉದ್ಯೋಗಿಗಳು 22 ಖಾತೆಗಳನ್ನು ಹೊಂದಿದ್ದರು, ಅವುಗಳಲ್ಲಿ 3 ಜಾಗತಿಕ ಸೂಪರ್ ಅಡ್ಮಿನ್ ಪ್ರವೇಶವನ್ನು ಹೊಂದಿದ್ದವು.",
  "callout_text": "ಈ ದುರ್ಬಲತೆಯನ್ನು CERT-In ಗೆ (ಜೂನ್ 8, 05:30 UTC) ವರದಿ ಮಾಡಲಾಯಿತು ಮತ್ತು IDRBT ಜೂನ್ 25, 2026 ರಂದು ಅದನ್ನು ಸರಿಪಡಿಸಿರುವುದಾಗಿ ದೃಢಪಡಿಸಿತು. ಬಹಿರಂಗಗೊಂಡ ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳು ಇನ್ನು ಪ್ರವೇಶಿಸಲು ಸಾಧ್ಯವಿಲ್ಲ.",
  "eli5": ".bank.in ಅನ್ನು RBI ಪ್ರತಿಯೊಂದು ಬ್ಯಾಂಕ್ ವೆಬ್‌ಸೈಟ್‌ಗೆ ಹಾಕಿರುವ ವಿಶೇಷ ಬೀಗ ಎಂದು ಭಾವಿಸಿ — ಅದು ನಿಜವಾದ ವೆಬ್‌ಸೈಟ್ ಎಂದು ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಲು. ಈ ತನಿಖೆಯು ಆ ಬೀಗ ತಯಾರಕನ ಸ್ವಂತ ವ್ಯವಸ್ಥೆಯು ಎಲ್ಲಾ ಬೀಗದ ಕೀಗಳನ್ನು ಸೋರಿಕೆ ಮಾಡುತ್ತಿತ್ತು ಎಂದು ಕಂಡುಹಿಡಿದಿದೆ — ಮತ್ತು ವರದಿಯು ಹೇಗೆ, ಏಕೆ ಮುಖ್ಯ, ಮತ್ತು ಇನ್ನೂ ಏನು ಸರಿಪಡಿಸಬೇಕಿದೆ ಎಂಬುದನ್ನು ವಿವರಿಸುತ್ತದೆ.",
  "h2_data": "ಮುಕ್ತ ಡೇಟಾ",
  "h2_links": "ಕೊಂಡಿಗಳು",
  "dl_report": "📄 ಸಂಪೂರ್ಣ ವರದಿಯನ್ನು ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ (PDF)",
  "dl_open": "📦 ಮುಕ್ತ ಡೇಟಾ ಮತ್ತು ಡೇಟಾಸೆಟ್‌ಗಳು",
  "ln_code": "💻 ಮೂಲ ಕೋಡ್",
  "ln_audit": "🔍 ದೈನಂದಿನ ಲೆಕ್ಕಪರಿಶೋಧಕ ಫೀಡ್",
  "ln_archive": "📋 ಸಾಕ್ಷ್ಯ ಸಂಗ್ರಹ",
  "about_title": "ಕ್ಯಾಷ್ಲೆಸ್ ಕನ್ಸ್ಯೂಮರ್",
  "about_text": "ಡಿಜಿಟಲ್ ಪಾವತಿ ಉದ್ಯಮವನ್ನು ಟ್ರ್ಯಾಕ್ ಮಾಡುವ ಗ್ರಾಹಕ ಸಮೂಹ — ನ್ಯಾಯಯುತ ಕ್ಯಾಷ್ಲೆಸ್ ಸಮಾಜದತ್ತ ಜಾಗೃತಿ ಸಂಪನ್ಮೂಲಗಳು, ತಾಂತ್ರಿಕ ವಿಶ್ಲೇಷಣೆ, ಮುಕ್ತ ಡೇಟಾ ಮತ್ತು ನೀತಿ ಇನ್‌ಪುಟ್‌ಗಳನ್ನು ಉತ್ಪಾದಿಸುತ್ತದೆ. ಈ ತನಿಖೆಯು ಸ್ಥಿರವಾದ ಕಾರ್ಯವಿಧಾನವನ್ನು ಅನುಸರಿಸುತ್ತದೆ: ಸಾರ್ವಜನಿಕ ದಾಖಲೆಗಳು, OSINT, RTI ಮತ್ತು ಜವಾಬ್ದಾರಿಯುತ ಬಹಿರಂಗಪಡಿಸುವಿಕೆ — ಯಾವುದೇ ಹ್ಯಾಕಿಂಗ್, ಕದ್ದ ಡೇಟಾ, ಅಥವಾ ಪ್ರತಿಕೂಲ ತಂತ್ರಗಳಿಲ್ಲ.",
  "about_ref": "ಹಿಂದಿನ ಕೆಲಸ: KillerLoanApps · BFIL ಒಪ್ಪಿಗೆ ಹಗರಣ · ಫಿನ್ಟೆಕ್ ಆಡಳಿತ RTI ಕಾರ್ಯಕ್ರಮ",
  "about_links": "cashlessconsumer.in · GitHub",
  "footer": "ಜವಾಬ್ದಾರಿಯುತ ಬಹಿರಂಗಪಡಿಸುವಿಕೆ ತತ್ತ್ವಗಳ ಅಡಿಯಲ್ಲಿ ಪ್ರಕಟಿಸಲಾಗಿದೆ. © ಜೂನ್ 2026. ವರದಿ: ಶ್ರೀಕಾಂತ್ ಎಲ್, ಕ್ಯಾಷ್ಲೆಸ್ ಕನ್ಸ್ಯೂಮರ್.",
  "timeline_intro": "It took ~18 days for a trivial auth-gate fix. A fix that should have been there from day one.",
  "h2_timeline": "Timeline",
  "ln_llms": "🤖 LLMs.txt",
  "p3": "ಈ ದುರ್ಬಲತೆಯನ್ನು ಜೂನ್ 8 ರಂದು CERT-In ಗೆ ವರದಿ ಮಾಡಲಾಗಿತ್ತು ಮತ್ತು IDRBT ಜೂನ್ 25 ರಂದು ಅದನ್ನು ಸರಿಪಡಿಸಲಾಗಿದೆ ಎಂದು ದೃಢಪಡಿಸಿದೆ. ಆದರೆ ಆಳವಾದ ಹೊಣೆಗಾರಿಕೆಯ ಪ್ರಶ್ನೆಗಳು ಉಳಿದುಕೊಂಡಿವೆ: ಯಾವುದೇ ಪ್ರಕ್ರಿಯೆ, ಮೇಲ್ವಿಚಾರಣೆ ಅಥವಾ ಒಂದೇ ಒಂದು ಬಾಹ್ಯ ಭದ್ರತಾ ಪರಿಶೀಲನೆ ಇಲ್ಲದೆ ನಿರ್ಮಿಸಲಾದ ರಾಷ್ಟ್ರೀಯ ಭದ್ರತಾ ಮೂಲಸೌಕರ್ಯಕ್ಕೆ RBI ಮತ್ತು IDRBT ನಲ್ಲಿ ಯಾರು ಜವಾಬ್ದಾರರು? IDRBT ನ ಸ್ವಂತ VAPT ಗುತ್ತಿಗೆದಾರರಲ್ಲೂ, ಆಂತರಿಕ ತಂಡದಲ್ಲೂ — ಒಂದು ವರ್ಷಕ್ಕೂ ಹೆಚ್ಚು ಕಾಲ ಸಂಪೂರ್ಣ ಬಳಕೆದಾರ ಡೇಟಾಬೇಸ್ ಸಾರ್ವಜನಿಕವಾಗಿ ಓದಲು ಲಭ್ಯವಿತ್ತು ಎಂಬುದನ್ನು ಯಾರೂ ಏಕೆ ಗಮನಿಸಲಿಲ್ಲ?",
  "h2_scenarios": "ದುರುದ್ದೇಶಪೂರಿತ ವ್ಯಕ್ತಿಯು ಏನು ಮಾಡಬಹುದಿತ್ತು",
  "scenario1": "ನೀವು <tt>curl</tt> ಹೊಂದಿರುವ ವಂಚಕರೆಂದು ಊಹಿಸಿಕೊಳ್ಳಿ. ನೀವು <strong>5,576 ಬಳಕೆದಾರರ ದಾಖಲೆಗಳನ್ನು</strong> ಡೌನ್ಲೋಡ್ ಮಾಡುತ್ತೀರಿ — ಹೆಸರುಗಳು, ಇಮೇಲ್ ವಿಳಾಸಗಳು, ಮೊಬೈಲ್ ಸಂಖ್ಯೆಗಳು, ಪ್ರತಿಯೊಬ್ಬ ವ್ಯಕ್ತಿಯು ಕೆಲಸ ಮಾಡುವ ನಿಖರವಾದ ಬ್ಯಾಂಕ್. ಈಗ ನಿಮ್ಮ ಬಳಿ ಸ್ಪಿಯರ್-ಫಿಶಿಂಗ್ಗಾಗಿ ನಿಖರ-ಗುರಿಯ ಪಟ್ಟಿ ಇದೆ: \"ಪ್ರಿಯ SBI ಶಾಖಾ ವ್ಯವಸ್ಥಾಪಕರೇ, ನಿಮ್ಮ .bank.in ಡೊಮೇನ್ ನೋಂದಣಿ ಅವಧಿ ಮುಗಿಯುತ್ತಿದೆ. ನವೀಕರಿಸಲು ಇಲ್ಲಿ ಕ್ಲಿಕ್ ಮಾಡಿ.\" ಈ ಇಮೇಲ್ಗಳು ನಿಜವಾದ IDRBT ಪೋರ್ಟಲ್ಗೆ ಮಾತ್ರ ತಿಳಿದಿರಬೇಕಾದ ಆಂತರಿಕ ವಿವರಗಳನ್ನು ಒಳಗೊಂಡಿರುವುದರಿಂದ ಅವು ಕಾನೂನುಬದ್ಧವಾಗಿ ಕಾಣುತ್ತವೆ. <strong>ಒಂದು ರಾಜಿ ಮಾಡಿಕೊಂಡ ರುಜುಪತೆ</strong> — ಕ್ಲಿಕ್ ಮಾಡುವ ಒಬ್ಬ ಉದ್ಯೋಗಿ — ನಿಮಗೆ ದೃಢೀಕೃತ ಪೋರ್ಟಲ್ ಪ್ರವೇಶವನ್ನು ನೀಡುತ್ತದೆ. ನೀವು ಭಾರತದ ಬ್ಯಾಂಕಿಂಗ್ ಡೊಮೇನ್ ನೋಂದಾವಣೆಯೊಳಗೆ ಇದ್ದೀರಿ.",
  "scenario2": "ಒಳಗೆ, ನೀವು <strong>1,072 ಅನಾಥ ಸೂಪರ್ ಅಡ್ಮಿನ್ ಖಾತೆಗಳನ್ನು</strong> ಕಾಣುತ್ತೀರಿ — ಯಾವುದೇ ಸಂಸ್ಥೆಗೆ ಲಿಂಕ್ ಮಾಡದ ಖಾತೆಗಳು, ಅಂದರೆ ಅವು ಯಾವುದೇ ಬ್ಯಾಂಕ್ನ ಡೊಮೇನ್ ಸೆಟ್ಟಿಂಗ್ಗಳನ್ನು ಮಾರ್ಪಡಿಸಬಹುದು. ಅವುಗಳ bcrypt ಪಾಸ್ವರ್ಡ್ ಹ್ಯಾಶ್ಗಳು ನೀವು ಈಗಾಗಲೇ ಡೌನ್ಲೋಡ್ ಮಾಡಿದ ಡೇಟಾದಲ್ಲಿವೆ. ಪಾಸ್ವರ್ಡ್ <tt>password123</tt>? ಸೆಕೆಂಡುಗಳಲ್ಲಿ ಬಿರುಕು. ನೀವು <tt>sirsadccb.bank.in</tt> ಗಾಗಿ DNS A ದಾಖಲೆಯನ್ನು ಬದಲಾಯಿಸುತ್ತೀರಿ — ನಿಜವಾದ ಸಹಕಾರಿ ಬ್ಯಾಂಕ್ — ಅದರ ಕಾನೂನುಬದ್ಧ ಸರ್ವರ್ನಿಂದ ಅಗ್ಗದ ವಿದೇಶಿ ಹೋಸ್ಟ್ನಲ್ಲಿರುವ ಫಿಶಿಂಗ್ ಸೈಟ್ಗೆ. ಲೆಟ್ಸ್ ಎನ್ಕ್ರಿಪ್ಟ್ ನಿಮಗೆ ಉಚಿತ SSL ಪ್ರಮಾಣಪತ್ರವನ್ನು ನೀಡುತ್ತದೆ. ಗ್ರಾಹಕನ ಬ್ರೌಸರ್ ನಕಲಿ ಸೈಟ್ನ ಪಕ್ಕದಲ್ಲಿ ಹಸಿರು ಪ್ಯಾಡ್ಲಾಕ್ ಅನ್ನು ತೋರಿಸುತ್ತದೆ. ಅವರು ತಮ್ಮ ಬಳಕೆದಾರಹೆಸರು, ಪಾಸ್ವರ್ಡ್, OTP ಅನ್ನು ನಮೂದಿಸುತ್ತಾರೆ. ನೀವು ಅವರ ಖಾತೆಯನ್ನು ಖಾಲಿ ಮಾಡುತ್ತೀರಿ. <strong>ಅವರಿಗೆ ತಿಳಿಯಲು ಯಾವುದೇ ಮಾರ್ಗವಿಲ್ಲ</strong> — ಪ್ರತಿಯೊಂದು ಗೋಚರ ಸಂಕೇತವೂ (<tt>.bank.in</tt> ಡೊಮೇನ್, ಪ್ಯಾಡ್ಲಾಕ್, ಪರಿಚಿತ ವಿನ್ಯಾಸ) ಇದು ಕಾನೂನುಬದ್ಧವಾಗಿದೆ ಎಂದು ಅವರಿಗೆ ತಿಳಿಸುತ್ತದೆ.",
  "scenario3": "ಈ ಯಾವುದೇ ಸನ್ನಿವೇಶಗಳಿಗೆ ಶೂನ್ಯ-ದಿನ, ಫೈರ್ವಾಲ್ ಬೈಪಾಸ್ ಅಥವಾ ಎಕ್ಸ್ಪ್ಲೋಯಿಟ್ ಕೋಡ್ ಅಗತ್ಯವಿರಲಿಲ್ಲ. 33 ತೆರೆದ ಎಂಡ್ಪಾಯಿಂಟ್ಗಳ ವಿರುದ್ಧ ಕೇವಲ <tt>curl</tt> ಮಾತ್ರ. ಇವು ವಾಸ್ತವವಾಗಿ ಸಂಭವಿಸದಿರುವ ಏಕೈಕ ಕಾರಣವೆಂದರೆ — ಯಾವುದೇ ದುರುದ್ದೇಶಪೂರಿತ ನಟನಿಗಿಂತ ಮೊದಲು — CashlessConsumer ಈ ದುರ್ಬಲತೆಯನ್ನು ಕಂಡುಹಿಡಿದು ಜವಾಬ್ದಾರಿಯುತವಾಗಿ ವರದಿ ಮಾಡಿದ್ದು.",
  "data_footnote": "ಡೇಟಾವು <a href='https://github.com/CCAgentOrg/bank-in-domains'>bank-in-domains</a> ದೈನಂದಿನ ಆಡಿಟ್ಗೆ (CT ಲಾಗ್ಗಳು, ವೇಬ್ಯಾಕ್ ಮೆಷೀನ್, urlscan.io 02:30 UTC ಯಲ್ಲಿ) ಆಹಾರವನ್ನು ನೀಡುತ್ತದೆ. PII ಮತ್ತು ರುಜುಪತೆ ಹ್ಯಾಶ್ಗಳನ್ನು ಎಂದಿಗೂ ಪ್ರಕಟಿಸಲಾಗುವುದಿಲ್ಲ — ಈಗಾಗಲೇ ಸಾರ್ವಜನಿಕವಾಗಿ ಪ್ರವೇಶಿಸಬಹುದಾದ ಡೊಮೇನ್ ಹೆಸರುಗಳು ಮತ್ತು ಮೆಟಾಡೇಟಾವನ್ನು ಮಾತ್ರ ಪ್ರಕಟಿಸಲಾಗುತ್ತದೆ.",
  "h2_claims": "ಭದ್ರತಾ ಹಕ್ಕುಗಳು ವಿರುದ್ಧ ವಾಸ್ತವ",
  "claims_intro": "IDRBT ನ ಪ್ರಕಟಿತ <a href='https://registrar.idrbt.ac.in/assets/files/privacy%20policy.pdf'>ಗೌಪ್ಯತೆ &amp; ಭದ್ರತಾ ನೀತಿ</a> ಡೊಮೇನ್ ನೋಂದಣಿ ಪೋರ್ಟಲ್ಗಾಗಿ ಭದ್ರತಾ ಆಡಿಟಿಂಗ್, ದೃಢೀಕರಣ ಮತ್ತು ಡೇಟಾ ರಕ್ಷಣೆಯ ಬಗ್ಗೆ ನಿರ್ದಿಷ್ಟ ಹಕ್ಕುಗಳನ್ನು ಮಾಡುತ್ತದೆ. ನಮ್ಮ ತನಿಖೆಯು ಈ ಪ್ರತಿಯೊಂದು ಹಕ್ಕು ಸುಳ್ಳು ಎಂದು ಕಂಡುಹಿಡಿದಿದೆ.",
  "claims_caption": "ಎಡಭಾಗ: IDRBT ನ ಭದ್ರತಾ ನೀತಿಯು ಏನು ಹೇಳಿಕೊಂಡಿದೆ. ಬಲಭಾಗ: ನಮ್ಮ ತನಿಖೆಯು ಏನು ಕಂಡುಹಿಡಿದಿದೆ.",
  "h3_claim1": "❌ ಹಕ್ಕು #1: \"ಪ್ರಾರಂಭದ ಮೊದಲು ದುರ್ಬಲತೆಗಳಿಗಾಗಿ ಆಡಿಟ್ ಮಾಡಲಾಗಿದೆ — ಎಲ್ಲವನ್ನೂ ಪರಿಹರಿಸಲಾಗಿದೆ\"",
  "claims_text1": "ಭದ್ರತಾ ನೀತಿಯು ಹೇಳುತ್ತದೆ: <em>\"ವೆಬ್ಸೈಟ್ ಅನ್ನು ಪ್ರಾರಂಭಿಸುವ ಮೊದಲು ತಿಳಿದಿರುವ ಅಪ್ಲಿಕೇಶನ್-ಮಟ್ಟದ ದುರ್ಬಲತೆಗಳಿಗಾಗಿ ಆಡಿಟ್ ಮಾಡಲಾಗಿತ್ತು, ಮತ್ತು ಎಲ್ಲಾ ತಿಳಿದಿರುವ ದುರ್ಬಲತೆಗಳನ್ನು ಪರಿಹರಿಸಲಾಗಿದೆ.\"</em> ನಮ್ಮ ತನಿಖೆಯು <strong>33+ ದೃಢೀಕರಿಸದ API ಎಂಡ್ಪಾಯಿಂಟ್ಗಳನ್ನು</strong> ಕಂಡುಹಿಡಿದಿದೆ, ಅವು ಸಂಪೂರ್ಣ ಬಳಕೆದಾರ ಡೇಟಾಬೇಸ್, ಬಿಲ್ಲಿಂಗ್ ದಾಖಲೆಗಳು, ಸಿಸ್ಟಮ್ ಕಾನ್ಫಿಗರೇಶನ್ ಮತ್ತು DSC ಪ್ರಾಕ್ಸಿಯನ್ನು ಬಹಿರಂಗಪಡಿಸಿದ್ದವು — ಯಾವುದೇ ಸಮರ್ಥ ಭದ್ರತಾ ಆಡಿಟ್ ತಪ್ಪಿಸಿಕೊಳ್ಳಲಾಗದ ಸಮಗ್ರ ವೈಫಲ್ಯ. ಪೋರ್ಟಲ್ ಯಾವುದೇ ದುರ್ಬಲತೆ ಬಹಿರಂಗಪಡಿಸುವ ಕಾರ್ಯಕ್ರಮವನ್ನು (security.txt) ಹೊಂದಿರಲಿಲ್ಲ, ಇದರಿಂದಾಗಿ ಸಂಶೋಧಕರು ಅಧಿಕೃತ ಮಾರ್ಗಗಳ ಮೂಲಕ ಸಮಸ್ಯೆಗಳನ್ನು ವರದಿ ಮಾಡುವುದು ಅಸಾಧ್ಯವಾಗಿತ್ತು.",
  "h3_claim2": "❌ ಹಕ್ಕು #2: \"ವಿಷಯವು ದೃಢೀಕರಿಸಲ್ಪಟ್ಟಿದೆ\"",
  "claims_text2": "ನೀತಿಯು ಹೇಳುತ್ತದೆ: <em>\"ವಿಷಯವು ದೃಢೀಕರಿಸಲ್ಪಟ್ಟಿದೆ ಮತ್ತು ಸಾಮಾನ್ಯ ಮಾಹಿತಿಗಾಗಿ ಒದಗಿಸಲಾಗಿದೆ.\"</em> ಪತ್ತೆಯಾದ ಪ್ರತಿಯೊಂದು ಎಂಡ್ಪಾಯಿಂಟ್ ಅನ್ನು ಪ್ರವೇಶಿಸಲು <strong>ಶೂನ್ಯ ದೃಢೀಕರಣ</strong> ಅಗತ್ಯವಿತ್ತು — ಯಾವುದೇ ಲಾಗಿನ್ ಇಲ್ಲ, API ಕೀ ಇಲ್ಲ, ಸೆಷನ್ ಕುಕೀ ಇಲ್ಲ, ಟೋಕನ್ ಇಲ್ಲ. <tt>curl</tt> ಹೊಂದಿರುವ ಯಾರಾದರೂ ಸಂಪೂರ್ಣ ಬಳಕೆದಾರ ಡೇಟಾಬೇಸ್ ಅನ್ನು ಡೌನ್ಲೋಡ್ ಮಾಡಬಹುದಿತ್ತು. ಭಾರತದ ಬ್ಯಾಂಕಿಂಗ್ ಡೊಮೇನ್ ನೋಂದಾವಣೆಯನ್ನು ರಕ್ಷಿಸುತ್ತಿದ್ದ ಏಕೈಕ ವಿಷಯವೆಂದರೆ ಅಸ್ಪಷ್ಟತೆಯ ಮೂಲಕ ಭದ್ರತೆ.",
  "h3_claim3": "❌ ಹಕ್ಕು #3: \"ಅನ್ವಯವಾಗುವ ಕಾನೂನುಗಳನ್ನು ಅನುಸರಿಸುವ ಕಾರ್ಯವಿಧಾನದ ರಕ್ಷಣೆಗಳು\"",
  "claims_text3": "ನೀತಿಯು ಭರವಸೆ ನೀಡುತ್ತದೆ: <em>\"ಅನ್ವಯವಾಗುವ ಕಾನೂನುಗಳನ್ನು ಅನುಸರಿಸುವ ಭೌತಿಕ, ಎಲೆಕ್ಟ್ರಾನಿಕ್ ಮತ್ತು ಕಾರ್ಯವಿಧಾನದ ರಕ್ಷಣೆಗಳನ್ನು ನಿರ್ವಹಿಸುವ ಮೂಲಕ ನಿಮ್ಮ ವೈಯಕ್ತಿಕ ಮಾಹಿತಿಯನ್ನು ನಾವು ರಕ್ಷಿಸುತ್ತೇವೆ.\"</em> 5,576 ಬ್ಯಾಂಕ್ ಉದ್ಯೋಗಿಗಳ bcrypt ಪಾಸ್ವರ್ಡ್ ಹ್ಯಾಶ್ಗಳು, ಫೋನ್ ಸಂಖ್ಯೆಗಳು ಮತ್ತು ಸಾಧನದ ಫಿಂಗರ್ಪ್ರಿಂಟ್ಗಳನ್ನು ದೃಢೀಕರಣವಿಲ್ಲದೆ ಬಹಿರಂಗಪಡಿಸುವುದು ಡಿಜಿಟಲ್ ವೈಯಕ್ತಿಕ ಡೇಟಾ ಸಂರಕ್ಷಣಾ ಕಾಯ್ದೆ, 2023 ಮತ್ತು RBI ಯ ಸ್ವಂತ ಸೈಬರ್‌ಸೆಕ್ಯುರಿಟಿ ಚೌಕಟ್ಟಿನ (RBI/2023-24/90) ಅಡಿಯಲ್ಲಿ ಡೇಟಾ ರಕ್ಷಣೆಯ ಪ್ರತಿಯೊಂದು ತತ್ತ್ವವನ್ನೂ ಉಲ್ಲಂಘಿಸುತ್ತದೆ.",
  "claims_callout": "<strong>ತಳಹದಿಯ ಸಾಲು:</strong> IDRBT ನ ಪ್ರಕಟಿತ ಭದ್ರತಾ ನೀತಿಯು ಕಾಲ್ಪನಿಕ ಕಥೆಯಾಗಿದೆ. ಇದು ಸೈಟ್ ಅನ್ನು ದುರ್ಬಲತೆಗಳಿಗಾಗಿ ಆಡಿಟ್ ಮಾಡಲಾಗಿದೆ ಎಂದು ಹೇಳಿಕೊಳ್ಳುತ್ತದೆ ಆದರೆ 33+ ಎಂಡ್ಪಾಯಿಂಟ್ಗಳು ತೆರೆದಿದ್ದವು. ಇದು ವಿಷಯವು ದೃಢೀಕರಿಸಲ್ಪಟ್ಟಿದೆ ಎಂದು ಹೇಳಿಕೊಳ್ಳುತ್ತದೆ ಆದರೆ ಯಾವುದೇ ಎಂಡ್ಪಾಯಿಂಟ್ಗೆ ಲಾಗಿನ್ ಅಗತ್ಯವಿರಲಿಲ್ಲ. ಇದು ಕಾರ್ಯವಿಧಾನದ ರಕ್ಷಣೆಗಳನ್ನು ಹೇಳಿಕೊಳ್ಳುತ್ತದೆ ಆದರೆ ಪೋರ್ಟಲ್ ಭಾರತದ ಡೇಟಾ ಸಂರಕ್ಷಣಾ ಕಾನೂನು ಮತ್ತು RBI ಯ ಸ್ವಂತ ಸೈಬರ್ ಚೌಕಟ್ಟನ್ನು ಉಲ್ಲಂಘಿಸಿದೆ."
},
    "bn": {
  "label": "বাংলা",
  "trans_d": "⚠️ AI-generated translation. English original is authoritative.",
  "tag": "নিরাপত্তা তদন্ত",
  "h1": "IDRBT .bank.in: Trust Anchor থেকে Data Leak",
  "byline": "<strong>CashlessConsumer</strong> · <span class=\"date\">২৮ জুন ২০২৬</span>",
  "subtitle": "33+ অননুমোদিত API এন্ডপয়েন্ট ৫,৫৭৬ ব্যাংক কর্মচারীর ক্রেডেনশিয়াল এক বছরেরও বেশি সময় ধরে প্রকাশ করেছে।",
  "lead": "ভারতের .bank.in ছিল RBI-এর ফ্ল্যাগশিপ অ্যান্টি-ফিশিং উদ্যোগ — একটি ডোমেন সাফিক্স যা নাগরিকরা বিশ্বাস করতে পারে এমন একটি ট্রাস্ট অ্যাঙ্কর হওয়ার কথা ছিল। পরিবর্তে, এই ব্যাংকিং ডোমেনগুলি ইস্যু করা পোর্টালই তার কাছে থাকা প্রতিটি ক্রেডেনশিয়াল লিক করেছে।",
  "p1": "IDRBT ডোমেন রেজিস্ট্রেশন পোর্টাল (registrar.idrbt.ac.in) — ভারতের .bank.in ব্যাংকিং নেমস্পেসের একমাত্র রেজিস্ট্রার — 33+ অননুমোদিত এন্ডপয়েন্টের মাধ্যমে তার সম্পূর্ণ REST API প্রকাশ করেছে। curl থাকা যে কেউ ভারতের ব্যাংকিং ডোমেনগুলি পরিচালনার জন্য দায়ী ৫,৫৭৬ ব্যাংক কর্মচারীর bcrypt পাসওয়ার্ড হ্যাশ, মোবাইল নম্বর, ইমেল ঠিকানা, লগিন আইপি এবং ডিভাইস ফিঙ্গারপ্রিন্ট সংগ্রহ করতে পারত।",
  "p2": "পোর্টালটি IKCON টেকনোলজিস দ্বারা কোনো পাবলিক টেন্ডার ছাড়াই তৈরি করা হয়েছিল, যা IDRBT-এর নিজস্ব সংগ্রহ নির্দেশিকার লঙ্ঘন। IKCON কর্মচারীদের 22টি অ্যাকাউন্ট ছিল, যার মধ্যে 3টি গ্লোবাল সুপার অ্যাডমিন অ্যাক্সেস ছিল।",
  "callout_text": "এই দুর্বলতা CERT-In-কে (৮ জুন, ০৫:৩০ UTC) রিপোর্ট করা হয়েছিল এবং IDRBT ২৫ জুন ২০২৬-এ এটি ঠিক করার বিষয়টি নিশ্চিত করেছে। উন্মুক্ত এন্ডপয়েন্টগুলি আর অ্যাক্সেসযোগ্য নয়।",
  "eli5": ".bank.in-কে RBI প্রতিটি ব্যাংক ওয়েবসাইটে দেওয়া একটি বিশেষ তালা হিসেবে ভাবুন — যাতে আপনি জানতে পারেন এটি আসল। এই তদন্তে দেখা গেছে যে তালা প্রস্তুতকারকের নিজস্ব সিস্টেম সমস্ত চাবি লিক করছিল — এবং রিপোর্টটি ব্যাখ্যা করে কিভাবে, কেন এটি গুরুত্বপূর্ণ, এবং এখনও কী ভাঙা আছে।",
  "h2_data": "ওপেন ডেটা",
  "h2_links": "লিংক",
  "dl_report": "📄 সম্পূর্ণ রিপোর্ট ডাউনলোড করুন (PDF)",
  "dl_open": "📦 ওপেন ডেটা ও ডেটাসেট",
  "ln_code": "💻 সোর্স কোড",
  "ln_audit": "🔍 দৈনিক অডিট ফিড",
  "ln_archive": "📋 প্রমাণ সংরক্ষণাগার",
  "about_title": "CashlessConsumer",
  "about_text": "একটি ভোক্তা সমষ্টি যা ভারতে ডিজিটাল পেমেন্ট শিল্প ট্র্যাক করে, সচেতনতা সংস্থান, প্রযুক্তিগত বিশ্লেষণ, ওপেন ডেটা এবং নীতি ইনপুট তৈরি করে। এই তদন্ত একটি ধারাবাহিক পদ্ধতি অনুসরণ করে: পাবলিক রেকর্ড, OSINT, RTI এবং দায়িত্বশীল প্রকাশ — কোন হ্যাকিং, কোন চুরি করা ডেটা নয়।",
  "about_ref": "পূর্ববর্তী কাজ: KillerLoanApps · BFIL Consent Scam · Fintech Governance RTI Program",
  "about_links": "cashlessconsumer.in · GitHub",
  "footer": "দায়িত্বশীল প্রকাশ নীতির অধীনে প্রকাশিত। © জুন ২০২৬। Srikanth L, CashlessConsumer দ্বারা রিপোর্ট।",
  "timeline_intro": "It took ~18 days for a trivial auth-gate fix. A fix that should have been there from day one.",
  "h2_timeline": "Timeline",
  "ln_llms": "🤖 LLMs.txt",
  "p3": "এই দুর্বলতা ৮ জুন CERT-In-এ রিপোর্ট করা হয়েছিল এবং ২৫ জুন IDRBT দ্বারা সমাধান নিশ্চিত করা হয়েছে। কিন্তু গভীর জবাবদিহিতার প্রশ্নগুলি রয়ে গেছে: RBI এবং IDRBT-তে কে দায়ী এমন একটি জাতীয় নিরাপত্তা পরিকাঠামোর জন্য যা কোনো প্রক্রিয়া, তত্ত্বাবধান বা একটি বাহ্যিক নিরাপত্তা পর্যালোচনা ছাড়া তৈরি করা হয়েছে? কেন কেউ — IDRBT-এর নিজস্ব VAPT ঠিকাদার নয়, অভ্যন্তরীণ দলও নয় — লক্ষ্য করেনি যে সম্পূর্ণ ব্যবহারকারী ডেটাবেস এক বছরেরও বেশি সময় ধরে সর্বসাধারণের জন্য পড়ার যোগ্য ছিল?",
  "h2_scenarios": "একজন খারাপ অভিনেতা কী করতে পারত",
  "scenario1": "ধরুন আপনি <tt>curl</tt> সহ একজন জালিয়াতি। আপনি <strong>৫,৫৭৬টি ব্যবহারকারী রেকর্ড</strong> ডাউনলোড করেন — নাম, ইমেল ঠিকানা, মোবাইল নম্বর, প্রতিটি ব্যক্তি যে ব্যাঙ্কে কাজ করে তার সঠিক নাম। আপনার কাছে এখন স্পিয়ার-ফিশিংয়ের জন্য একটি নির্ভুল লক্ষ্য তালিকা রয়েছে: \"প্রিয় SBI শাখা ব্যবস্থাপক,您的.bank.in ডোমেন নিবন্ধনের মেয়াদ শেষ হচ্ছে। পুনর্নবীকরণ করতে এখানে ক্লিক করুন।\" এই ইমেলগুলি বৈধ মনে হয় কারণ এগুলিতে কেবল আসল IDRBT পোর্টালের জানা উচিত এমন অভ্যন্তরীণ বিবরণ রয়েছে। <strong>একটি আপোসকৃত শংসাপত্র</strong> — একজন কর্মচারী যে ক্লিক করে — আপনাকে প্রমাণীকৃত পোর্টাল অ্যাক্সেস দেয়। আপনি ভারতের ব্যাঙ্কিং ডোমেন রেজিস্ট্রির ভিতরে।",
  "scenario2": "ভিতরে, আপনি <strong>১,০৭২টি এতিম সুপার অ্যাডমিন অ্যাকাউন্ট</strong> খুঁজে পান — কোনো প্রতিষ্ঠানের সাথে সংযুক্ত নয় এমন অ্যাকাউন্ট, যার অর্থ তারা যেকোনো ব্যাঙ্কের ডোমেন সেটিংস পরিবর্তন করতে পারে। তাদের bcrypt পাসওয়ার্ড হ্যাশগুলি আপনি ইতিমধ্যে ডাউনলোড করা ডেটাতেই রয়েছে। পাসওয়ার্ড <tt>password123</tt>? সেকেন্ডের মধ্যে ক্র্যাক। আপনি <tt>sirsadccb.bank.in</tt>-এর জন্য DNS A রেকর্ড পরিবর্তন করেন — একটি বাস্তব সমবায় ব্যাঙ্ক — তার বৈধ সার্ভার থেকে একটি সস্তা বিদেশী হোস্টে ফিশিং সাইটে। Let's Encrypt আপনাকে একটি বিনামূল্যের SSL শংসাপত্র দেয়। গ্রাহকের ব্রাউজার জাল সাইটের পাশে একটি সবুজ প্যাডলক দেখায়। তারা তাদের ব্যবহারকারীর নাম, পাসওয়ার্ড, OTP প্রবেশ করায়। আপনি তাদের অ্যাকাউন্ট খালি করেন। <strong>তাদের জানার কোনো উপায় নেই</strong> — প্রতিটি দৃশ্যমান সংকেত (<tt>.bank.in</tt> ডোমেন, প্যাডলক, পরিচিত বিন্যাস) তাদের বলে এটি বৈধ।",
  "scenario3": "এই দৃশ্যগুলির কোনোোটির জন্য জিরো-ডে, ফায়ারওয়াল বাইপাস বা এক্সপ্লয়েট কোডের প্রয়োজন ছিল না। শুধুমাত্র ৩৩টি উন্মুক্ত এন্ডপয়েন্টের বিরুদ্ধে <tt>curl</tt>। এগুলি বাস্তবে রূপ না নেওয়ার একমাত্র কারণ হলো CashlessConsumer প্রথমে দুর্বলতা খুঁজে পেয়েছে এবং দায়িত্বের সাথে রিপোর্ট করেছে — কোনো দূষিত অভিনেতার আগে।",
  "data_footnote": "ডেটা <a href='https://github.com/CCAgentOrg/bank-in-domains'>bank-in-domains</a> দৈনিক অডিটে যায় (CT লগ, Wayback Machine, urlscan.io ০২:৩০ UTC-তে)। PII এবং ক্রেডেনশিয়াল হ্যাশ কখনো প্রকাশিত হয় না — শুধুমাত্র ডোমেন নাম এবং মেটাডেটা যা ইতিমধ্যে সর্বসাধারণের জন্য অ্যাক্সেসযোগ্য ছিল।",
  "h2_claims": "নিরাপত্তা দাবি বনাম বাস্তবতা",
  "claims_intro": "IDRBT-এর প্রকাশিত <a href='https://registrar.idrbt.ac.in/assets/files/privacy%20policy.pdf'>Privacy &amp; Security Policy</a> ডোমেন নিবন্ধন পোর্টালের জন্য নিরাপত্তা অডিটিং, প্রমাণীকরণ এবং ডেটা সুরক্ষা সম্পর্কে নির্দিষ্ট দাবি করে। আমাদের তদন্তে দেখা গেছে এই দাবিগুলির প্রতিটিই মিথ্যা।",
  "claims_caption": "বাম: IDRBT-এর নিরাপত্তা নীতি যা দাবি করেছিল। ডান: আমাদের তদন্ত যা খুঁজে পেয়েছে।",
  "h3_claim1": "❌ দাবি #১: \"লঞ্চের আগে দুর্বলতার জন্য অডিট করা হয়েছে — সব সমাধান করা হয়েছে\"",
  "claims_text1": "নিরাপত্তা নীতি দাবি করে: <em>\"লঞ্চের আগে ওয়েবসাইটটি পরিচিত অ্যাপ্লিকেশন-স্তরের দুর্বলতার জন্য অডিট করা হয়েছিল, এবং সমস্ত পরিচিত দুর্বলতা সমাধান করা হয়েছিল।\"</em> আমাদের তদন্তে <strong>৩৩+টি অননুমোদিত API এন্ডপয়েন্ট</strong> পাওয়া গেছে যা সম্পূর্ণ ব্যবহারকারী ডেটাবেস, বিলিং রেকর্ড, সিস্টেম কনফিগারেশন এবং DSC প্রক্সি উন্মুক্ত করেছিল — একটি ব্যাপক ব্যর্থতা যা কোনো দক্ষ নিরাপত্তা অডিট মিস করতে পারত না। পোর্টালে <strong>কোনো দুর্বলতা প্রকাশ কর্মসূচি (security.txt) ছিল না</strong>, যা গবেষকদের জন্য অফিসিয়াল চ্যানেলের মাধ্যমে সমস্যা রিপোর্ট করা অসম্ভব করে তুলেছিল।",
  "h3_claim2": "❌ দাবি #২: \"বিষয়বস্তু প্রমাণীকৃত\"",
  "claims_text2": "নীতিটি বলে: <em>\"বিষয়বস্তু প্রমাণীকৃত এবং সাধারণ তথ্যের জন্য প্রদান করা হয়।\"</em> আবিষ্কৃত প্রতিটি এন্ডপয়েন্ট অ্যাক্সেস করতে <strong>শূন্য প্রমাণীকরণ</strong> প্রয়োজন ছিল — কোনো লগইন নেই, কোনো API কী নেই, কোনো সেশন কুকী নেই, কোনো টোকেন নেই। <tt>curl</tt> সহ যে কেউ সম্পূর্ণ ব্যবহারকারী ডেটাবেস ডাউনলোড করতে পারত। ভারতের ব্যাঙ্কিং ডোমেন রেজিস্ট্রিকে রক্ষা করার একমাত্র জিনিস ছিল অস্পষ্টতার মাধ্যমে নিরাপত্তা।",
  "h3_claim3": "❌ দাবি #৩: \"প্রযোজ্য আইন মেনে চলা পদ্ধতিগত সুরক্ষা\"",
  "claims_text3": "নীতিটি অঙ্গীকার করে: <em>\"আমরা আপনার ব্যক্তিগত তথ্য শারীরিক, ইলেকট্রনিক এবং পদ্ধতিগত সুরক্ষা বজায় রেখে সুরক্ষিত করি যা প্রযোজ্য আইন মেনে চলে।\"</em> ৫,৫৭৬ ব্যাঙ্ক কর্মচারীর bcrypt পাসওয়ার্ড হ্যাশ, ফোন নম্বর এবং ডিভাইস ফিঙ্গারপ্রিন্ট প্রমাণীকরণ ছাড়া উন্মুক্ত করা ডিজিটাল পার্সোনাল ডেটা প্রোটেকশন অ্যাক্ট, ২০২৩ এবং RBI-এর নিজস্ব সাইবারসিকিউরিটি ফ্রেমওয়ার্ক (RBI/2023-24/90) অনুযায়ী ডেটা সুরক্ষার প্রতিটি নীতি লঙ্ঘন করে।",
  "claims_callout": "<strong>নিচের লাইন:</strong> IDRBT-এর প্রকাশিত নিরাপত্তা নীতি একটি কাল্পনিক রচনা। এটি দাবি করে সাইটটি দুর্বলতার জন্য অডিট করা হয়েছিল কিন্তু ৩৩+ এন্ডপয়েন্ট খোলা ছিল। এটি দাবি করে বিষয়বস্তু প্রমাণীকৃত কিন্তু কোনো এন্ডপয়েন্টে লগইনের প্রয়োজন ছিল না। এটি পদ্ধতিগত সুরক্ষা দাবি করে কিন্তু পোর্টাল ভারতের ডেটা সুরক্ষা আইন এবং RBI-এর নিজস্ব সাইবার ফ্রেমওয়ার্ক লঙ্ঘন করেছে।"
},
    "ml": {
  "label": "മലയാളം",
  "trans_d": "⚠️ AI-generated translation. English original is authoritative.",
  "tag": "സുരക്ഷാ അന്വേഷണം",
  "h1": "RBIയുടെ .bank.in പരാജയം: Trust Mandate മുതൽ Security Vulnerability വരെ",
  "byline": "<strong>CashlessConsumer</strong> &nbsp;·&nbsp; <span class=\"date\">ജൂൺ 28, 2026</span>",
  "subtitle": "33+ അൺഓതന്റിക്കേറ്റഡ് API എൻഡ്‌പോയിന്റുകൾ 5,576 ബാങ്ക് ജീവനക്കാരുടെ ക്രെഡൻഷ്യലുകൾ ഒരു വർഷത്തിലേറെയായി തുറന്നുകാട്ടി.",
  "lead": "RBI <tt>.bank.in</tt> ഒരു വിശ്വാസ ആങ്കറായി സൃഷ്ടിച്ചു — പൗരന്മാരോട്, \"ഈ വെബ്സൈറ്റ് യഥാർത്ഥത്തിൽ നിങ്ങളുടെ ബാങ്കാണ്\" എന്ന് പറയുന്ന ഒരു ഡൊമെയ്ൻ സഫിക്സ്. എന്നാൽ ഈ ബാങ്കിംഗ് ഡൊമെയ്നുകൾ നൽകുന്ന പോർട്ടൽ ഒരു പബ്ലിക് ടെൻഡറും കൂടാതെ, പ്രസിദ്ധീകരിച്ച സുരക്ഷാ ബേസ്‌ലൈനും കൂടാതെ, ഒരു വൾനറബിലിറ്റി ഡിസ്‌ക്ലോഷർ പ്രോഗ്രാമും കൂടാതെ നിർമ്മിച്ചു. ഒരു വർഷത്തിലേറെയായി, അത് കൈവശമുള്ള എല്ലാ ക്രെഡൻഷ്യലുകളും ചോർത്തി.",
  "p1": "IDRBT ഡൊമെയ്ൻ രജിസ്ട്രേഷൻ പോർട്ടൽ (<tt>registrar.idrbt.ac.in</tt>) — ഇന്ത്യയുടെ <tt>.bank.in</tt> നെയിംസ്‌പേസിന്റെ ഏക രജിസ്ട്രാർ — <strong>33+ അൺഓതന്റിക്കേറ്റഡ് എൻഡ്‌പോയിന്റുകൾ</strong> വഴി അതിന്റെ മുഴുവൻ REST API തുറന്നുകാട്ടി. <tt>curl</tt> ഉള്ള ആർക്കും ഇന്ത്യയുടെ ബാങ്കിംഗ് ഡൊമെയ്നുകൾ കൈകാര്യം ചെയ്യുന്ന <strong>5,576 ബാങ്ക് ജീവനക്കാരുടെയും</strong> bcrypt പാസ്‌വേഡ് ഹാഷുകൾ, മൊബൈൽ നമ്പറുകൾ, ഇമെയിൽ വിലാസങ്ങൾ, ലോഗിൻ IPകൾ, ഉപകരണ ഫിംഗർപ്രിന്റുകൾ എന്നിവ വീണ്ടെടുക്കാമായിരുന്നു. ബാങ്കിംഗ് സുരക്ഷിതമാക്കാൻ ഉദ്ദേശിച്ച സിസ്റ്റം തന്നെ ഏറ്റവും ദുർബലമായ കണ്ണിയായിരുന്നു.",
  "p2": "പോർട്ടൽ <strong>IKCON ടെക്നോളജീസ്</strong> ഒരു സിംഗിൾ-സോഴ്സ് അവാർഡിൽ നിർമ്മിച്ചതാണ് — ടെൻഡറില്ല, RFP ഇല്ല, മത്സര പ്രക്രിയയില്ല — ഇത് <strong>IDRBT-യുടെ സ്വന്തം പ്രൊക്യുർമെന്റ് ഹാൻഡ്‌ബുക്കിന്റെ</strong> നേരിട്ടുള്ള ലംഘനമാണ്. IKCON-ന് 22 ജീവനക്കാരുടെ അക്കൗണ്ടുകൾ ഉണ്ടായിരുന്നു, അതിൽ 3 എണ്ണത്തിന് ഗ്ലോബൽ സൂപ്പർ അഡ്മിൻ ആക്‌സസ് ഉണ്ടായിരുന്നു. ഈ സിസ്റ്റം ലൈവ് ആകുന്നതിന് മുമ്പ് ഒരു സുരക്ഷാ ഗവേഷകനും ഇത് അവലോകനം ചെയ്തില്ല. ഒരു സ്വതന്ത്ര ഓഡിറ്ററും ഇത് പരീക്ഷിച്ചില്ല. RBI സർക്കുലർ നിർബന്ധമാക്കി — എന്നാൽ സുരക്ഷ ഐച്ഛികമാക്കി.",
  "p3": "ഈ കേടുപാട് ജൂൺ 8-ന് CERT-In-ന് റിപ്പോർട്ട് ചെയ്യുകയും ജൂൺ 25-ന് IDRBT പരിഹരിച്ചതായി സ്ഥിരീകരിക്കുകയും ചെയ്തു. എന്നാൽ ആഴത്തിലുള്ള ഉത്തരവാദിത്ത ചോദ്യങ്ങൾ അവശേഷിക്കുന്നു: പ്രക്രിയ, മേൽനോട്ടം അല്ലെങ്കിൽ ഒരു ബാഹ്യ സുരക്ഷാ അവലോകനം പോലുമില്ലാതെ നിർമ്മിച്ച ഒരു ദേശീയ സുരക്ഷാ അടിസ്ഥാന സൗകര്യത്തിന് RBI, IDRBT എന്നിവിടങ്ങളിൽ ആരാണ് ഉത്തരവാദി? ഒരു വർഷത്തിലേറെയായി മുഴുവൻ ഉപയോക്തൃ ഡാറ്റാബേസും പൊതുവായി വായിക്കാവുന്നതായിരുന്നത് എന്തുകൊണ്ട് ആരും — IDRBT-യുടെ സ്വന്തം VAPT കോൺട്രാക്ടറോ അകത്തെ ടീമോ പോലും — ശ്രദ്ധിച്ചില്ല?",
  "callout_text": "5,576 ബാങ്ക് ജീവനക്കാരുടെ ക്രെഡൻഷ്യലുകൾ തുറന്നുകാട്ടപ്പെട്ടു · 1,072 അനാഥ സൂപ്പർ അഡ്മിൻ അക്കൗണ്ടുകൾ · 33+ അൺഓതന്റിക്കേറ്റഡ് എൻഡ്‌പോയിന്റുകൾ · പൂജ്യം പബ്ലിക് ടെൻഡർ · 13 മാസത്തിലേറെയായി ലൈവ് · CERT-In-ന് ജൂൺ 8-ന് റിപ്പോർട്ട് ചെയ്തു · ജൂൺ 25-ന് പരിഹരിച്ചു",
  "eli5": "<tt>.bank.in</tt>-നെ ഒരു പ്രത്യേക പാഡ്‌ലോക്കായി കരുതുക, RBI ഓരോ ബാങ്ക് വെബ്‌സൈറ്റിലും ഇട്ടിരിക്കുന്നത് അത് യഥാർത്ഥമാണെന്ന് നിങ്ങൾക്കറിയാൻ. ഈ അന്വേഷണം കണ്ടെത്തിയത് പാഡ്‌ലോക്ക് നിർമ്മാതാവിന്റെ സ്വന്തം സിസ്റ്റം എല്ലാ താക്കോലുകളും ചോർത്തുകയായിരുന്നു എന്നാണ് — എങ്ങനെ, എന്തുകൊണ്ട് ഇത് പ്രധാനമാണ്, ഇപ്പോഴും എന്താണ് തകർന്നിരിക്കുന്നത് എന്ന് റിപ്പോർട്ട് വിശദീകരിക്കുന്നു.",
  "h2_data": "തുറന്നുകാട്ടപ്പെട്ട ഡാറ്റ",
  "h2_timeline": "സമയരേഖ",
  "timeline_intro": "ഒരു നിസ്സാരമായ auth-gate പരിഹാരത്തിന് ~18 ദിവസമെടുത്തു. ആദ്യ ദിവസം തന്നെ ഉണ്ടായിരിക്കേണ്ടിയിരുന്ന ഒരു പരിഹാരം.",
  "h2_scenarios": "ഒരു ദുരുദ്ദേശ്യ നടൻ എന്ത് ചെയ്യാമായിരുന്നു",
  "scenario1": "നിങ്ങൾ <tt>curl</tt> ഉള്ള ഒരു തട്ടിപ്പുകാരനാണെന്ന് സങ്കൽപ്പിക്കുക. നിങ്ങൾ <strong>5,576 ഉപയോക്തൃ രേഖകൾ</strong> ഡൗൺലോഡ് ചെയ്യുന്നു — പേരുകൾ, ഇമെയിൽ വിലാസങ്ങൾ, മൊബൈൽ നമ്പറുകൾ, ഓരോ വ്യക്തിയും ജോലി ചെയ്യുന്ന കൃത്യമായ ബാങ്ക്. നിങ്ങൾക്ക് ഇപ്പോൾ കൃത്യമായ ടാർഗെറ്റുചെയ്‌ത ഫിഷിംഗ് പട്ടികയുണ്ട്: \"പ്രിയ SBI ബ്രാഞ്ച് മാനേജർ, നിങ്ങളുടെ .bank.in ഡൊമെയ്ൻ രജിസ്ട്രേഷൻ കാലഹരണപ്പെടുന്നു. പുതുക്കാൻ ഇവിടെ ക്ലിക്ക് ചെയ്യുക.\" ഈ ഇമെയിലുകൾ നിയമാനുസൃതമായി കാണപ്പെടുന്നു, കാരണം യഥാർത്ഥ IDRBT പോർട്ടലിന് മാത്രം അറിയാവുന്ന ആന്തരിക വിശദാംശങ്ങൾ അവയിൽ അടങ്ങിയിരിക്കുന്നു. <strong>ഒരു വിട്ടുവീഴ്ച ചെയ്യപ്പെട്ട ക്രെഡൻഷ്യൽ</strong> — ക്ലിക്ക് ചെയ്യുന്ന ഒരു ജീവനക്കാരൻ — നിങ്ങൾക്ക് ആധികാരിക പോർട്ടൽ ആക്‌സസ് നൽകുന്നു. നിങ്ങൾ ഇന്ത്യയുടെ ബാങ്കിംഗ് ഡൊമെയ്ൻ രജിസ്ട്രിയിലാണ്.",
  "scenario2": "അകത്ത്, നിങ്ങൾ <strong>1,072 അനാഥ സൂപ്പർ അഡ്മിൻ അക്കൗണ്ടുകൾ</strong> കണ്ടെത്തുന്നു — ഒരു ഓർഗനൈസേഷനുമായും ബന്ധിപ്പിച്ചിട്ടില്ലാത്ത അക്കൗണ്ടുകൾ, അതായത് അവയ്ക്ക് ഏത് ബാങ്കിന്റെ ഡൊമെയ്ൻ ക്രമീകരണങ്ങളും പരിഷ്കരിക്കാൻ കഴിയും. അവയുടെ bcrypt പാസ്‌വേഡ് ഹാഷുകൾ നിങ്ങൾ ഇതിനകം ഡൗൺലോഡ് ചെയ്ത ഡാറ്റയിലുണ്ട്. പാസ്‌വേഡ് <tt>password123</tt>? നിമിഷങ്ങൾക്കുള്ളിൽ ക്രാക്ക് ചെയ്യപ്പെടും. നിങ്ങൾ <tt>sirsadccb.bank.in</tt> — ഒരു യഥാർത്ഥ സഹകരണ ബാങ്ക് — ന്റെ DNS A റെക്കോർഡ് അതിന്റെ നിയമാനുസൃത സെർവറിൽ നിന്ന് വിലകുറഞ്ഞ വിദേശ ഹോസ്റ്റിലുള്ള ഒരു ഫിഷിംഗ് സൈറ്റിലേക്ക് മാറ്റുന്നു. Let's Encrypt നിങ്ങൾക്ക് ഒരു സൗജന്യ SSL സർട്ടിഫിക്കറ്റ് നൽകുന്നു. ഉപഭോക്താവിന്റെ ബ്രൗസർ വ്യാജ സൈറ്റിന് അടുത്തായി ഒരു പച്ച പാഡ്‌ലോക്ക് കാണിക്കുന്നു. അവർ അവരുടെ ഉപയോക്തൃനാമം, പാസ്‌വേഡ്, OTP എന്നിവ നൽകുന്നു. നിങ്ങൾ അവരുടെ അക്കൗണ്ട് കാലിയാക്കുന്നു. <strong>അവർക്ക് അറിയാൻ ഒരു മാർഗവുമില്ല</strong> — എല്ലാ ദൃശ്യ സിഗ്നലുകളും (<tt>.bank.in</tt> ഡൊമെയ്ൻ, പാഡ്‌ലോക്ക്, പരിചിതമായ ലേഔട്ട്) ഇത് നിയമാനുസൃതമാണെന്ന് അവരോട് പറയുന്നു.",
  "scenario3": "ഈ സാഹചര്യങ്ങളൊന്നും ഒരു zero-day, ഫയർവാൾ ബൈപാസ് അല്ലെങ്കിൽ എക്സ്പ്ലോയിറ്റ് കോഡ് ആവശ്യപ്പെട്ടില്ല. 33 തുറന്ന എൻഡ്‌പോയിന്റുകൾക്കെതിരെ <tt>curl</tt> മാത്രം. ഇവ യാഥാർത്ഥ്യമാകാതിരുന്നതിന്റെ ഏക കാരണം, CashlessConsumer ആദ്യം കേടുപാട് കണ്ടെത്തി, ഏതൊരു ദുരുദ്ദേശ്യ നടനും മുമ്പ് ഉത്തരവാദിത്തത്തോടെ റിപ്പോർട്ട് ചെയ്തു എന്നതാണ്.",
  "h2_links": "ലിങ്കുകൾ",
  "dl_report": "📄 പൂർണ്ണ റിപ്പോർട്ട് ഡൗൺലോഡ് ചെയ്യുക (PDF)",
  "dl_open": "📦 തുറന്ന ഡാറ്റയും ഡാറ്റാസെറ്റുകളും",
  "ln_code": "💻 സോഴ്സ് കോഡ്",
  "ln_audit": "🔍 ദൈനംദിന ഓഡിറ്റ് ഫീഡ്",
  "ln_archive": "📋 തെളിവ് ആർക്കൈവ്",
  "ln_llms": "🤖 LLMs.txt",
  "about_title": "CashlessConsumer",
  "about_text": "ഇന്ത്യയിലെ ഡിജിറ്റൽ പേയ്‌മെന്റ് വ്യവസായത്തെ ട്രാക്ക് ചെയ്യുന്ന ഒരു ഉപഭോക്തൃ കൂട്ടായ്മ, ന്യായമായ കാഷ്‌ലെസ് സമൂഹത്തിലേക്ക് അവബോധ വിഭവങ്ങൾ, സാങ്കേതിക വിശകലനം, തുറന്ന ഡാറ്റ, നയ ഇൻപുട്ടുകൾ എന്നിവ നിർമ്മിക്കുന്നു. ഈ അന്വേഷണം സ്ഥിരമായ ഒരു രീതിശാസ്ത്രം പിന്തുടരുന്നു: പബ്ലിക് റെക്കോർഡുകൾ, OSINT, RTI, ഉത്തരവാദിത്ത വെളിപ്പെടുത്തൽ — ഹാക്കിംഗ് ഇല്ല, മോഷ്ടിച്ച ഡാറ്റ ഇല്ല, പ്രതികൂല സാങ്കേതിക വിദ്യകളില്ല.",
  "about_ref": "മുൻകാല പ്രവർത്തനങ്ങൾ: KillerLoanApps · BFIL സമ്മത തട്ടിപ്പ് · ഫിൻടെക് ഗവേണൻസ് RTI പ്രോഗ്രാം",
  "about_links": "cashlessconsumer.in · GitHub",
  "footer": "ഉത്തരവാദിത്ത വെളിപ്പെടുത്തൽ തത്വങ്ങൾക്ക് കീഴിൽ പ്രസിദ്ധീകരിച്ചത്. © ജൂൺ 2026. Srikanth L, CashlessConsumer റിപ്പോർട്ട്.",
  "data_footnote": "ഡാറ്റ <a href='https://github.com/CCAgentOrg/bank-in-domains'>bank-in-domains</a> ദൈനംദിന ഓഡിറ്റിലേക്ക് (CT ലോഗുകൾ, Wayback Machine, urlscan.io 02:30 UTC-ൽ) ഫീഡ് ചെയ്യുന്നു. PII, ക്രെഡൻഷ്യൽ ഹാഷുകൾ ഒരിക്കലും പ്രസിദ്ധീകരിക്കില്ല — ഇതിനകം പൊതുവായി ആക്‌സസ് ചെയ്യാവുന്ന ഡൊമെയ്ൻ നാമങ്ങളും മെറ്റാഡേറ്റയും മാത്രമേ പ്രസിദ്ധീകരിക്കൂ.",
  "h2_claims": "സുരക്ഷാ അവകാശവാദങ്ങൾ vs യാഥാർത്ഥ്യം",
  "claims_intro": "IDRBT-യുടെ പ്രസിദ്ധീകരിച്ച <a href='https://registrar.idrbt.ac.in/assets/files/privacy%20policy.pdf'>Privacy &amp; Security Policy</a> ഡൊമെയ്ൻ രജിസ്ട്രേഷൻ പോർട്ടലിനായി സുരക്ഷാ ഓഡിറ്റിംഗ്, ആധികാരികത, ഡാറ്റ പരിരക്ഷ എന്നിവയെക്കുറിച്ച് നിർദ്ദിഷ്ട അവകാശവാദങ്ങൾ ഉന്നയിക്കുന്നു. ഞങ്ങളുടെ അന്വേഷണം ഈ അവകാശവാദങ്ങളെല്ലാം തെറ്റാണെന്ന് കണ്ടെത്തി.",
  "claims_caption": "ഇടത്: IDRBT-യുടെ സുരക്ഷാ നയം അവകാശപ്പെട്ടത്. വലത്: ഞങ്ങളുടെ അന്വേഷണം കണ്ടെത്തിയത്.",
  "h3_claim1": "❌ അവകാശവാദം #1: \"ലോഞ്ചിന് മുമ്പ് കേടുപാടുകൾക്കായി ഓഡിറ്റ് ചെയ്തു — എല്ലാം പരിഹരിച്ചു\"",
  "claims_text1": "സുരക്ഷാ നയം പ്രസ്താവിക്കുന്നു: <em>\"ലോഞ്ചിന് മുമ്പ് വെബ്‌സൈറ്റ് അറിയപ്പെടുന്ന ആപ്ലിക്കേഷൻ-തല കേടുപാടുകൾക്കായി ഓഡിറ്റ് ചെയ്തു, എല്ലാ അറിയപ്പെടുന്ന കേടുപാടുകളും പരിഹരിച്ചു.\"</em> ഞങ്ങളുടെ അന്വേഷണം മുഴുവൻ ഉപയോക്തൃ ഡാറ്റാബേസും, ബില്ലിംഗ് രേഖകളും, സിസ്റ്റം കോൺഫിഗറേഷനും, DSC പ്രോക്സിയും തുറന്നുകാട്ടിയ <strong>33+ അൺഓതന്റിക്കേറ്റഡ് API എൻഡ്‌പോയിന്റുകൾ</strong> കണ്ടെത്തി — ഒരു സമർത്ഥമായ സുരക്ഷാ ഓഡിറ്റിന് നഷ്ടമാകാത്ത ഒരു സമഗ്ര പരാജയം. പോർട്ടലിൽ <strong>കേടുപാട് വെളിപ്പെടുത്തൽ പ്രോഗ്രാം (security.txt) ഇല്ലായിരുന്നു</strong>, ഇത് ഗവേഷകർക്ക് ഔദ്യോഗിക ചാനലുകളിലൂടെ പ്രശ്നങ്ങൾ റിപ്പോർട്ട് ചെയ്യുന്നത് അസാധ്യമാക്കി.",
  "h3_claim2": "❌ അവകാശവാദം #2: \"ഉള്ളടക്കം ആധികാരികമാണ്\"",
  "claims_text2": "നയം പ്രസ്താവിക്കുന്നു: <em>\"ഉള്ളടക്കം ആധികാരികമാണ്, പൊതു വിവരങ്ങൾക്കായി നൽകിയിരിക്കുന്നു.\"</em> കണ്ടെത്തിയ ഓരോ എൻഡ്‌പോയിന്റും ആക്‌സസ് ചെയ്യുന്നതിന് <strong>പൂജ്യം ആധികാരികത</strong> ആവശ്യമായിരുന്നു — ലോഗിൻ ഇല്ല, API കീ ഇല്ല, സെഷൻ കുക്കി ഇല്ല, ടോക്കൺ ഇല്ല. <tt>curl</tt> ഉള്ള ആർക്കും മുഴുവൻ ഉപയോക്തൃ ഡാറ്റാബേസും ഡൗൺലോഡ് ചെയ്യാമായിരുന്നു. ഇന്ത്യയുടെ ബാങ്കിംഗ് ഡൊമെയ്ൻ രജിസ്ട്രിയെ സംരക്ഷിച്ച ഏക കാര്യം അവ്യക്തതയിലൂടെയുള്ള സുരക്ഷ (security through obscurity) മാത്രമായിരുന്നു.",
  "h3_claim3": "❌ അവകാശവാദം #3: \"ബാധകമായ നിയമങ്ങൾ പാലിക്കുന്ന നടപടിക്രമ സംരക്ഷണങ്ങൾ\"",
  "claims_text3": "നയം വാഗ്ദാനം ചെയ്യുന്നു: <em>\"ബാധകമായ നിയമങ്ങൾ പാലിക്കുന്ന ശാരീരിക, ഇലക്ട്രോണിക്, നടപടിക്രമ സംരക്ഷണങ്ങൾ നിലനിർത്തിക്കൊണ്ട് ഞങ്ങൾ നിങ്ങളുടെ സ്വകാര്യ വിവരങ്ങൾ സംരക്ഷിക്കുന്നു.\"</em> 5,576 ബാങ്ക് ജീവനക്കാരുടെ bcrypt പാസ്‌വേഡ് ഹാഷുകൾ, ഫോൺ നമ്പറുകൾ, ഉപകരണ ഫിംഗർപ്രിന്റുകൾ എന്നിവ ആധികാരികതയില്ലാതെ തുറന്നുകാട്ടുന്നത് ഡിജിറ്റൽ പേഴ്‌സണൽ ഡാറ്റ പ്രൊട്ടക്ഷൻ ആക്റ്റ്, 2023, RBI-യുടെ സ്വന്തം സൈബർ സുരക്ഷാ ചട്ടക്കൂട് (RBI/2023-24/90) എന്നിവയ്ക്ക് കീഴിലുള്ള എല്ലാ ഡാറ്റാ പരിരക്ഷാ തത്വങ്ങളും ലംഘിക്കുന്നു.",
  "claims_callout": "<strong>ചുരുക്കം:</strong> IDRBT-യുടെ പ്രസിദ്ധീകരിച്ച സുരക്ഷാ നയം ഒരു സാങ്കൽപ്പിക കഥയാണ്. സൈറ്റ് കേടുപാടുകൾക്കായി ഓഡിറ്റ് ചെയ്തതായി അവകാശപ്പെടുന്നു, എന്നാൽ 33+ എൻഡ്‌പോയിന്റുകൾ തുറന്നിരുന്നു. ഉള്ളടക്കം ആധികാരികമാണെന്ന് അവകാശപ്പെടുന്നു, എന്നാൽ ഒരു എൻഡ്‌പോയിനും ലോഗിൻ ആവശ്യമില്ലായിരുന്നു. നടപടിക്രമ സംരക്ഷണങ്ങൾ അവകാശപ്പെടുന്നു, എന്നാൽ പോർട്ടൽ ഇന്ത്യയുടെ ഡാറ്റാ പരിരക്ഷാ നിയമവും RBI-യുടെ സ്വന്തം സൈബർ ചട്ടക്കൂടും ലംഘിച്ചു."
}
}


for code in ["bn", "mr", "te", "gu", "ur", "kn", "ml"]:
    ALL_LANGS[code]["trans_d"] = "⚠️ AI-generated translation. English original is authoritative."
# Fill missing keys in non-English languages
MISSING = ["h2_timeline", "timeline_intro", "ln_llms"]
for code in ["hi", "ta", "bn", "mr", "te", "gu", "ur", "kn", "ml"]:
    for key in MISSING:
        if key not in ALL_LANGS[code]:
            ALL_LANGS[code][key] = "\u2026"


LANG_BUTTONS = "".join(
    f'<button class="lang-btn{" lang-active" if c=="en" else ""}" id="lang-{c}" onclick="setLang(\'{c}\')">{ALL_LANGS[c]["label"]}</button>'
    for c in ["en", "hi", "ta", "bn", "mr", "te", "gu", "ur", "kn", "ml"]
)

TR_JS = "const TR = " + json.dumps(ALL_LANGS, ensure_ascii=False) + ";"

DATA_TABLE = """\
<table class="data-table">
<tr><th>Dataset</th><th>Records</th></tr>
<tr><td>Registered .bank.in domains</td><td>1,497</td></tr>
<tr><td>Domains with active NS</td><td>1,402</td></tr>
<tr><td>Domains without NS (unpublished to NIXI)</td><td>95</td></tr>
<tr><td>Billing records (anonymized)</td><td>1,535</td></tr>
<tr><td>Certificate Transparency log entries</td><td>3,797</td></tr>
<tr><td>User records (original leak — contains PII/hashes — not published)</td><td>5,461</td></tr>
<tr><td>Orphan Super Admin records (contains PII/hashes — not published)</td><td>1,072</td></tr>
</table>"""

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>RBI's .bank.in Security Failure — CashlessConsumer</title>
<meta name="description" content="33+ unauthenticated API endpoints on the IDRBT Domain Registration Portal exposed bcrypt password hashes for 5,576 bank employees. No public tender, no security baseline." />
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>🔐</text></svg>" />
<link rel="alternate" type="text/markdown" href="/llms.txt" title="LLM.txt - AI-friendly content">
<style>
/* ── Reset & Base ── */
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:#fafafa;color:#222;line-height:1.6;font-size:16px}
a{color:#b00;text-decoration:none}
a:hover{text-decoration:underline}
tt,code,pre{font-family:Menlo,Consolas,monospace;font-size:.85em}

/* ── Language bar ── */
.lang-bar{background:#fff;border-bottom:1px solid #e0e0e0;padding:8px 0;text-align:center;position:sticky;top:0;z-index:10}
.lang-bar .inner{max-width:720px;margin:0 auto;padding:0 16px}
.lang-bar strong{font-size:.75rem;color:#888;margin-right:6px}
.lang-btn{font-size:.74rem;border:1px solid #ddd;background:#fff;color:#666;padding:2px 8px;border-radius:3px;cursor:pointer;margin:2px}
.lang-btn:hover{border-color:#b00;color:#b00}
.lang-active{background:#b00;color:#fff;border-color:#b00;font-weight:600}
.trans-banner{background:#fff3cd;border-bottom:1px solid #ffc107;text-align:center;font-size:.75rem;padding:4px 16px;color:#856404;display:none}

/* ── Layout ── */
.container{max-width:680px;margin:0 auto;padding:0 20px}

/* ── Hero ── */
.hero{padding:48px 0 24px;text-align:center}
.hero .tag{display:inline-block;background:#b00;color:#fff;font-size:.7rem;font-weight:600;padding:3px 10px;border-radius:3px;text-transform:uppercase;letter-spacing:.04em;margin-bottom:16px}
.hero h1{font-size:1.5rem;font-weight:700;line-height:1.3;margin-bottom:10px;letter-spacing:-.01em}
.hero .byline{color:#888;font-size:.82rem}

/* ── Body ── */
section{padding:24px 0}
section p{color:#444;margin-bottom:16px;font-size:.95rem}
section p strong{color:#b00}

/* ── Callout ── */
.callout{background:#fafafa;border-left:3px solid #b00;padding:16px 20px;margin:20px 0;border-radius:0 6px 6px 0;font-size:.92rem;color:#444}

/* ── Data table ── */
.data-table{width:100%;border-collapse:collapse;font-size:.84rem;margin:12px 0}
.data-table th,.data-table td{text-align:left;padding:6px 8px;border-bottom:1px solid #eee}
.data-table th{color:#888;font-weight:500;font-size:.74rem;text-transform:uppercase;letter-spacing:.03em}
.data-table td{color:#444}
.data-table .yes{color:#080}
.data-table .no{color:#b00}

/* ── Comparison image ── */
.compare-img{width:100%;max-width:680px;height:auto;border-radius:6px;border:1px solid #e0e0e0;margin:12px 0}
.compare-caption{font-size:.78rem;color:#888;text-align:center;margin-top:4px;margin-bottom:16px}

/* ── Download / Links ── */
.dl-strip{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;padding:16px 0}
.dl-strip a{font-size:.9rem;background:#fff;border:1px solid #ddd;border-radius:5px;padding:10px 18px;color:#333;display:inline-flex;align-items:center;gap:6px;transition:all .15s}
.dl-strip a:hover{border-color:#b00;text-decoration:none}
.dl-primary{background:#b00!important;color:#fff!important;border-color:#b00!important;font-weight:600}

/* ── Small links row ── */
.links-row{display:flex;flex-wrap:wrap;gap:14px;justify-content:center;padding:8px 0 20px;font-size:.85rem}
.links-row a{color:#666}
.links-row a:hover{color:#b00;text-decoration:none}

/* ── About ── */
.about-box{background:#fff;border:1px solid #eee;border-radius:6px;padding:20px;margin:20px 0;font-size:.88rem}
.about-box h3{font-size:.95rem;font-weight:600;margin-bottom:4px}
.about-box p{color:#666;margin-bottom:6px;font-size:.88rem}
.about-box .ref{color:#999;font-size:.8rem}

/* ── Footer ── */
footer{padding:32px 0;text-align:center;color:#bbb;font-size:.75rem}

@media(max-width:520px){
  .hero h1{font-size:1.25rem}
  .dl-strip a{width:100%;justify-content:center}
}
</style>
</head>
<body>

<!-- Language bar -->
<div class="lang-bar"><div class="inner"><strong>Language:</strong> """ + LANG_BUTTONS + r"""</div></div>
<div class="trans-banner" id="trans-banner">⚠️ AI-generated translation. English original is authoritative.</div>

<!-- Hero -->
<div class="container hero">
<div class="tag" data-i18n="tag">Security Investigation</div>
<h1 data-i18n="h1">RBI's .bank.in Failure: From Trust Mandate to Security Vulnerability</h1>
<div class="byline" data-i18n="byline"><strong>CashlessConsumer</strong> &nbsp;·&nbsp; <span class="date">June 28, 2026</span></div>
</div>

<div class="container">

<!-- Summary -->
<section>
<p data-i18n="lead">RBI created <tt>.bank.in</tt> as a trust anchor — a domain suffix that tells citizens, "this website is genuinely your bank." But the portal that issues these banking domains was built without a public tender, without a published security baseline, and without any vulnerability disclosure program. And for over a year, it leaked every credential it held.</p>
<p data-i18n="p1">The IDRBT Domain Registration Portal (<tt>registrar.idrbt.ac.in</tt>) — the exclusive registrar for India&rsquo;s <tt>.bank.in</tt> namespace — exposed its entire REST API via <strong>33+ unauthenticated endpoints</strong>. Anyone with <tt>curl</tt> could retrieve the bcrypt password hashes, mobile numbers, email addresses, login IPs, and device fingerprints of all <strong>5,576 bank employees</strong> trusted with managing India&rsquo;s banking domains. The very system meant to secure banking was itself the weakest link.</p>
<p data-i18n="p2">The portal was built by <strong>IKCON Technologies</strong> in a single-source award — no tender, no RFP, no competitive process — in direct violation of <strong>IDRBT&rsquo;s own procurement handbook</strong>. IKCON held 22 employee accounts including 3 with global Super Admin access. No security researcher reviewed this system before it went live. No independent auditor tested it. The RBI circular made adoption mandatory — but made security optional.</p>

<p data-i18n="eli5">Think of <tt>.bank.in</tt> as a special padlock RBI put on every bank website so you know it's real. This investigation found that the padlock maker's own system was leaking all the keys — and the report explains how, why it matters, and what's still broken.</p>

<div class="callout" data-i18n="callout_text">5,576 bank employee credentials exposed · 1,072 orphan Super Admin accounts · 33+ unauthenticated endpoints · Zero public tender · Live for over 13 months · Reported to CERT-In Jun 8 · Fixed Jun 25</div>
</section>

<!-- Download -->
<div class="dl-strip">
<a href="report.pdf" class="dl-primary" data-i18n="dl_report">📄 Download Full Report (PDF)</a>
</div>

<!-- Security Claims vs Reality -->
<section>
<h2 data-i18n="h2_claims">Security Claims vs Reality</h2>
<p data-i18n="claims_intro">IDRBT's published <a href='https://registrar.idrbt.ac.in/assets/files/privacy%20policy.pdf'>Privacy &amp; Security Policy</a> makes specific claims about security auditing, authentication, and data protection for the Domain Registration Portal. Our investigation found every one of these claims to be false.</p>
<img src='idrbt-lied-comparison.jpg' alt='IDRBT security policy claims vs reality comparison' class="compare-img" data-i18n='claims_img' />
<div class="compare-caption" data-i18n='claims_caption'>Left: What IDRBT's Security Policy claimed. Right: What our investigation found.</div>

<h3 data-i18n='h3_claim1' style='font-size:.9rem;margin:20px 0 6px;color:#b00;font-weight:600'>❌ Claim #1: "Audited for vulnerabilities before launch — all addressed"</h3>
<p data-i18n='claims_text1'>The Security Policy claims: <em>"The website was audited for known application-level vulnerabilities before the launch, and all the known vulnerability was addressed."</em> Our investigation found <strong>33+ unauthenticated API endpoints</strong> that exposed the entire user database, billing records, system configuration, and DSC proxy — a comprehensive failure that no competent security audit could have missed. The portal also had <strong>no vulnerability disclosure program (security.txt)</strong>, making it impossible for researchers to report issues through official channels.</p>

<h3 data-i18n='h3_claim2' style='font-size:.9rem;margin:20px 0 6px;color:#b00;font-weight:600'>❌ Claim #2: "Content is authenticated"</h3>
<p data-i18n='claims_text2'>The policy states: <em>"Content is authenticated and is provided for general information."</em> Accessing every discovered endpoint required <strong>zero authentication</strong> — no login, no API key, no session cookie, no token. Anyone with <tt>curl</tt> could download the entire user database. The only thing protecting India's banking domain registry was security through obscurity.</p>

<h3 data-i18n='h3_claim3' style='font-size:.9rem;margin:20px 0 6px;color:#b00;font-weight:600'>❌ Claim #3: "Procedural safeguards that comply with applicable laws"</h3>
<p data-i18n='claims_text3'>The policy pledges: <em>"We protect your personal information by maintaining physical, electronic, and procedural safeguards that comply with applicable laws."</em> Exposing bcrypt password hashes, phone numbers, and device fingerprints of 5,576 bank employees without authentication violates every principle of data protection under the Digital Personal Data Protection Act, 2023, and RBI's own cybersecurity framework (RBI/2023-24/90).</p>

<div class="callout" data-i18n='claims_callout'><strong>Bottom line:</strong> IDRBT's published security policy is a work of fiction. It claims the site was audited for vulnerabilities but 33+ endpoints were wide open. It claims content is authenticated but no endpoint required a login. It claims procedural safeguards but the portal violated India's data protection law and RBI's own cyber framework.</div>
</section>

<!-- Data table -->
<section>
<h2 data-i18n="h2_data">Exposed Data</h2>
""" + DATA_TABLE + r"""
<p style="font-size:.82rem;color:#888;margin-top:4px">Data feeds into the <a href="https://github.com/CCAgentOrg/bank-in-domains">bank-in-domains</a> daily audit (CT logs, Wayback Machine, urlscan.io at 02:30 UTC).</p>
</section>

<!-- Timeline -->
<section>
<h2 data-i18n="h2_timeline">Timeline</h2>
<table class="data-table">
<tr><th>Event</th><th>Date</th></tr>
<tr><td>Discovery</td><td>Jun 8 05:07 UTC</td></tr>
<tr><td>Reported to CERT-In</td><td>Jun 8 05:30 UTC</td></tr>
<tr><td>Extended enumeration</td><td>Jun 8 07:30 UTC</td></tr>
<tr><td>CERT-In acknowledges</td><td>Jun 8</td></tr>
<tr><td>IDRBT deploys fix</td><td>Jun 25</td></tr>
<tr><td>CERT-In confirms fixed</td><td>Jun 26</td></tr>
</table>
<p data-i18n="timeline_intro">It took ~18 days for a trivial auth-gate fix.</p>
</section>

<!-- Links -->
<div class="links-row" data-i18n="h2_links">
<a href="https://github.com/CCAgentOrg/idrbt-bankin-investigation" data-i18n="ln_code">💻 Source Code</a>
<a href="https://github.com/CCAgentOrg/bank-in-domains" data-i18n="ln_audit">🔍 Daily Audit Feed</a>
<a href="https://zo.pub/cashlessconsumer/idrbt-bankin-security" data-i18n="ln_archive">📋 Evidence</a>
<a href="/llms.txt" data-i18n="ln_llms">🤖 LLMs.txt</a>
<a href="/shutdown-critique.html">🔴 Shutdown Critique</a>
<a href="/cookie-tracking.html">🍪 Cookie Tracking Analysis</a>
</div>

<!-- About -->
<div class="about-box">
<h3 data-i18n="about_title">CashlessConsumer</h3>
<p data-i18n="about_text">A consumer collective that tracks the digital payments industry in India, producing awareness resources, technical analysis, open data, and policy inputs toward a fair cashless society.</p>
<div class="ref">
<span data-i18n="about_ref">Prior work: KillerLoanApps · BFIL Consent Scam · Fintech Governance RTI Program</span><br/>
<a href="https://cashlessconsumer.in" data-i18n="about_links">cashlessconsumer.in · GitHub</a>
</div>
</div>

</div>

<footer class="container">
<p data-i18n="footer">Published under responsible disclosure principles. © June 2026. Report by Srikanth L, CashlessConsumer.</p>
<p style="margin-top:8px;font-size:.78rem;color:#888;">Cookieless analytics: GoatCounter (self-hosted by CashlessConsumer) counts aggregate page visits only — no cookies, IP addresses, user agents or individual pageviews. No advertising or cross-site trackers.</p>
</footer>

<script>
""" + TR_JS + r"""
let currentLang = 'en';
const banner = document.getElementById('trans-banner');
function setLang(code) {
  currentLang = code;
  const t = TR[code];
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.getAttribute('data-i18n');
    if (t[key] && t[key] !== '…') el.innerHTML = t[key];
  });
  document.querySelectorAll('.lang-btn').forEach(b => b.classList.remove('lang-active'));
  document.getElementById('lang-' + code).classList.add('lang-active');
  document.documentElement.lang = code;
  if (code === 'en') {
    banner.style.display = 'none';
  } else {
    banner.style.display = 'block';
  }
}
</script>
<script data-goatcounter="https://stats.cashlessconsumer.in/bankinreport/count" async src="https://stats.cashlessconsumer.in/bankinreport/count.js"></script>
</body>
</html>"""

# ── Post-process: strip backslash-before-quote artifacts ──
# Raw strings in the template produce literal \" which browsers interpret wrong
# HTML = HTML.replace('\\"', '"')  # REMOVED: corrupted JSON in TR script

# ── Write ──────────────────────────────────────────────────────
with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
    f.write(HTML)

# ── Write llms.txt ─────────────────────────────────────────────
LLMS = """# RBI's .bank.in Security Failure: From Trust Mandate to Security Vulnerability

> CashlessConsumer's security investigation into the IDRBT Domain Registration Portal — the exclusive registry for India's .bank.in banking namespace under RBI purview. 33+ unauthenticated API endpoints exposed credentials of 5,576 bank employees for over a year. Built without public tender, without published security baseline, without VDP.

## Key Facts

- **33+ unauthenticated API endpoints** on registrar.idrbt.ac.in
- **5,576 bank employees** with exposed bcrypt password hashes, mobile numbers, emails, login IPs, device fingerprints
- **1,072 orphan Super Admin accounts** with top-level access to modify any bank's domain settings
- **1,497 registered .bank.in domains** — only 6.9% verifiable against RBI IFSC and DICGC records
- **Zero public tender** — Portal built by IKCON Technologies in single-source award, violating IDRBT's own procurement handbook
- **IKCON held 22 accounts** including 3 with global Super Admin access
- **80% of cooperative banks lack DNSSEC**, 40% have no DMARC, 47% no HSTS
- **Vulnerable for over 13 months** (May 2025 – June 2026)
- **Disclosure**: Discovered Jun 8, 2026 → Reported to CERT-In → Fixed Jun 25, 2026

## Essential Links

- [Full Report (PDF)](https://bankin-report.cashlessconsumer.in/report.pdf)
- [Exposed Data & Datasets](https://bankin-report.cashlessconsumer.in/open-data/)
- [Source Code](https://github.com/CCAgentOrg/idrbt-bankin-investigation)
- [Daily Audit Feed](https://github.com/CCAgentOrg/bank-in-domains)
- [Evidence Archive](https://zo.pub/cashlessconsumer/idrbt-bankin-security)

## About

Three governance failures: (1) No public tender — single-source award to IKCON violating IDRBT's own handbook. (2) No security baseline — unlike global .bank TLD, .bank.in enforces zero mandatory security controls. (3) No oversight — VAPT failed to detect 33+ open endpoints; no security researcher ever reviewed the system.

## Attack Scenario

Download 5,576 user records → spear-phish bank employees → crack weak bcrypt hashes → use orphan Super Admin accounts to hijack .bank.in domains → redirect to phishing sites with valid SSL + .bank.in suffix → steal customer credentials. No zero-days needed — only curl.

## Open Data

1,497 domains · 1,402 with NS · 95 unpublished · 1,535 billing records · 3,797 CT log entries. User records and orphan account data NOT published (contain PII/hashes)."""

with open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8") as f:
    f.write(LLMS)
print(f"Wrote llms.txt ({len(LLMS)} chars)")
print(f"Site generated: {os.path.join(OUT, 'index.html')} ({os.path.getsize(os.path.join(OUT, 'index.html'))} bytes)")