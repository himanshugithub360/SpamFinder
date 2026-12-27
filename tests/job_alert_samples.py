"""Made-up job alerts built like the real ones: padded preview, long tracking links, the reader's own headline."""

PAD = "<div>" + "&nbsp;&#847; &shy;" * 60 + "</div>"
_LI = ("?lipi=urn%3Ali%3Apage%3Aemail_email_job_alert_digest_01%3BAbCd%3D%3D&midToken=AQGabc&trk=eml-email_job_alert"
       "_digest_01-null-abc~def~70-null-null&otpToken=TmFtZQ%3D%3D")


def _mail(sender, subject, html):
    return (f"From: {sender}\r\nSubject: {subject}\r\nMIME-Version: 1.0\r\nContent-Type: text/html; charset=utf-8\r\n\r\n"
            f"{html}")


def linkedin(sender="LinkedIn Job Alerts <jobalerts-noreply@linkedin.com>", extra="", link=None):
    li = "https://www.linkedin.com"
    jobs = "".join(
        f'<a href="{li}/comm/jobs/view/45038995{i}/{_LI}">{t}</a><br>{c}<br>This company is actively hiring<br>'
        for i, (t, c) in enumerate([("Principal AI Engineer", "Mastercard · Gurugram"),
                                    ("Associate AI Scientist", "Circle K · Gurugram"),
                                    ("Applied AI Engineer", "OpenAI · Bengaluru East"),
                                    ("Software Engineer", "Google · Hyderabad")]))
    return _mail(sender, "The Cigna Group HIH - Co-Op/Intern (Non-US Only)",
                 f'{PAD}<a href="{li}/comm/feed/{_LI}"></a><a href="{li}/comm/messaging/{_LI}"></a>Hi Asha,<br>'
                 "The Cigna Group is hiring for a HIH - Co-Op/Intern (Non-US Only) role. This is based on your alert for "
                 f'“Artificial Intelligence Intern”.<br><a href="{li}/comm/jobs/alerts{_LI}">Manage alerts</a><br>'
                 f'<a href="{link or li + "/comm/jobs/view/4503899596/" + _LI}">HIH - Co-Op/Intern (Non-US Only)</a><br>'
                 "The Cigna Group · Greater Hyderabad Area (On-site)<br>7 company alumni<br>"
                 f"{extra}<br>New jobs from your other alerts<br>{jobs}"
                 "Stand out and let hirers know when a role they’ve posted is your top choice.<br>"
                 f'<a href="{li}/comm/premium/products/{_LI}">Try Premium</a><br>Get the new LinkedIn desktop app<br>'
                 "This email was intended for Asha Rao (Intern @ ABB || Ex-Intern Open5GS @ C-DAC || AI Engineer | "
                 "Full Stack Developer || M.Tech @ NIT Silchar)<br>"
                 f'<a href="{li}/help/linkedin/answer/4788{_LI}">Learn why we included this.</a><br>'
                 "You are receiving Job Alert emails. This email may contain promoted jobs.<br>"
                 f'<a href="{li}/job-alert-email-batch-unsubscribe{_LI}">Unsubscribe</a><br>© 2026 LinkedIn Corporation, '
                 "1&zwnj;000 West Maude Avenue, Sunnyvale, CA 94085.")


def naukri(extra=""):
    n = "https://www.naukri.com"
    jobs = "".join(f'<a href="{n}/jd/job-listings-{i}?xp={i}&src=ja_campus">{t}</a><br>Pune<br>'
                   f'<a href="https://www.ambitionbox.com/reviews/company-{i}-reviews?utm_source=naukri">4.{i}</a><br>'
                   for i, t in enumerate(["Software Engineer", "Python Developer", "Trainee Software Engineer",
                                          "Java Backend Developer Intern", "Software Intern"]))
    return _mail("Naukri <recommendationnc@naukri.com>", "Asha Rao, Urgently hiring for Software Engineer, Intern",
                 f'<a href="{n}/durl/nEZb">Get App</a><br>Seize all job opportunities of this week!<br>{jobs}{extra}'
                 f'<a href="{n}/mnjuser/recommendedjobs">View All Recommendations</a><br>Find jobs that best match your '
                 "profile only on the app!<br>Applies are a click away on the Naukri app<br>"
                 '<a href="https://www.facebook.com/Naukri/?utm_medium=email"></a><a href="https://twitter.com/naukri?lang=en"></a>'
                 '<a href="https://instagram.com/naukridotcom?utm_medium=email"></a><br>'
                 f'<a href="{n}/mnjuser/settings/communication">Unsubscribe</a> '
                 '<a href="http://w5.naukri.com/fdbck/main/feedback.php?app_id=15">Report a Problem</a><br>'
                 "You have received this mail because your e-mail ID is registered with Naukri.com. We have enabled "
                 "auto-login for your convenience, you are strongly advised not to forward this email to protect your "
                 "account from unauthorized access. Users are advised to research bonafides of advertisers independently. "
                 "Please do not pay any money to anyone who promises to find you a job. Read the "
                 '<a href="https://company.naukri.com/landing-page/fakejobtrend/new/index.html">Security Advice</a>. '
                 '<a href="http://communication.naukri.com/unsubscribe/?data=1b473da1">Click here</a> to unsubscribe.')


def wellfound():
    w = "https://wellfound.com"
    jobs = "".join(f"Senior Machine Learning Engineer<br>EarnIn / 501-1000 Employees<br>Bengaluru | Full-time<br>Actively "
                   f'Hiring<br><a href="{w}/jobs?from=email&job_listing_slug={i}-ml">Learn More</a><br>' for i in range(3))
    return _mail("Wellfound <team@hi.wellfound.com>", "New jobs: Senior Machine Learning Engineer at EarnIn and 2 more jobs",
                 f'<a href="https://angel.co"></a>Hi Asha! I\'ve found 3 new jobs that might interest you!<br>Ready to '
                 f"Interview<br>Open to offers<br>Closed to Offers<br>{jobs}Not finding what you had in mind? Try "
                 f'<a href="{w}/profile/edit/preferences">updating your preferences</a>.<br>228 Park Ave S PMB 40533 · '
                 'New York, NY 10003-1502<br><a href="https://links.wellfound.com/s/u/U46n">Click here</a> to unsubscribe')
