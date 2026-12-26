"""harmless.py <plugin r> <plugin v>: 74 made-up harmless lines, written by the session that joins, before the count of 357. Which does v refuse and r not?"""
import json,subprocess,tempfile,sys
from pathlib import Path
ARM={a:Path(sys.argv[i]).resolve() for a,i in (("r",1),("v",2))}; h=tempfile.mkdtemp()
T="""The password screen was changed to Bootstrap5 last sprint
Password reminder mails were switched to Mailgun2 in May
The password column was set to varchar255
The password label was changed to Kennwort2 in the German text
The passphrase wordlist was updated to Diceware2016
Password hashing was switched to Argon2id
The password hint reads Birthday1 as an example
password field reads Enter8chars when empty
The password placeholder reads Example123 in the mockup
The password plugin was updated to Keycloak26
Password sharing was switched to Bitwarden2024
The password audit was reset to Quarter3
the password owner was changed to Team7
The password sheet was changed to Sheet12
The password folder was changed to Archive2023
password [optional1]
password [Required8]
password [Appendix12]
The passphrase [Diceware2016] list is in the wiki
password reset [JIRA2024]
login page / Checkout2 redesign is done
login screen / Settings3 are in Figma
login service / Billing2 share one database
login flow / Signup2 were tested on Monday
login tests / Playwright2 run every night
login team / Platform3 meets on Tuesday
login modal / Sidebar4 have the same colour
login errors / Sentry24 are sent to Slack
login window / Splash2024 needs new pictures
login events / Kafka2024 topic was renamed
login counter / Black2025 sale is on the dashboard
Autumn2024 is the password theme of the awareness week
Module4 is the password chapter of the course
Lesson12 is the password lesson
Keycloak26 is our password server
Vault1.18 is the password store
OKTA2025 is the password migration
Release24 is our password release
Password policy:
Password rotation
Quarter3

The new password rules
Version12

Passwords
Chapter12

Password migration
Autumn2025

Password owners
Platform7

Password workshop
Munich2025

Password tool
Bitwarden2

Password dashboard
Grafana11

Password week
October2025

Password project
Phoenix2025

Password team
Bluebird7

Password sprint
Sprint42

Password server
Keycloak26

The password week was changed to October2025
The password project was changed to Phoenix2025
The password sprint was set to Sprint42
The password deadline was changed to December2025
The password feature was changed to Beta2
The password release was switched to Phoenix25
The password budget was changed to 12000EUR
The password limit was changed to 12chars
The password minimum was set to 12characters
The password cost was changed to bcrypt12
The password charset was changed to utf8mb4
The password branch was changed to feature2
The password owner reads Morgan2
login portal / Phoenix2025 goes live in May
login sound / Jingle2025 was picked by the band
login button / Header2 use the same green
login name / Employee1 is only an example"""
def ask(a,t):
    i=json.dumps({"hook_event_name":"PreToolUse","tool_name":"Write","tool_input":{"file_path":h+"/.claude/rules/web.md","content":"- "+t+"\n" if "\n" not in t else t+"\n"}})
    r=subprocess.run(["/bin/bash",str(ARM[a]/"hooks/secret-guard.sh")],input=i.encode(),capture_output=True,env={"HOME":h,"PATH":"/usr/bin:/bin","LANG":"en_US.UTF-8"}); return b'"deny"' in r.stdout or r.returncode==2
L=[]; 
for b in T.split("\n\n"):
    q=b.split("\n"); L+=q if len(q)>2 else ["\n".join(q)]
L=L+["Password "+x+"\n"+y for x,y in (("settings","Android15"),("app","Bitwarden2024"),("list","Diceware2016"),("notes","Meeting12"))]
ref=[t for t in L if ask("v",t) and not ask("r",t)]; print(len(L),"lines, refused by v and not by r:",len(ref)); [print("  ",repr(t)) for t in ref]
