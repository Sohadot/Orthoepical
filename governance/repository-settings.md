# Repository settings — to apply manually

Status 2026-12-01: **not applied.** The automation proxy refused repository-settings writes (HTTP 403), so these values must be set by the owner under GitHub → Settings → General (description, website) and the repository home page ⚙ (topics).

- Description: `A global reference for pronunciation integrity in Voice AI, introducing OE-001 and cross-linguistic pronunciation evidence.`
- Website: `https://orthoepical.com/`
- Topics: `voice-ai`, `pronunciation`, `text-to-speech`, `tts`, `speech-synthesis`, `phonetics`, `ipa`, `ssml`, `pls`, `linguistics`, `multilingual`, `speech-quality`, `orthoepy`, `pronunciation-integrity`

CLI equivalent (owner token):
```
gh api -X PATCH repos/Sohadot/Orthoepical -f description='A global reference for pronunciation integrity in Voice AI, introducing OE-001 and cross-linguistic pronunciation evidence.' -f homepage='https://orthoepical.com/'
gh api -X PUT repos/Sohadot/Orthoepical/topics -f 'names[]=voice-ai' -f 'names[]=pronunciation' -f 'names[]=text-to-speech' -f 'names[]=tts' -f 'names[]=speech-synthesis' -f 'names[]=phonetics' -f 'names[]=ipa' -f 'names[]=ssml' -f 'names[]=pls' -f 'names[]=linguistics' -f 'names[]=multilingual' -f 'names[]=speech-quality' -f 'names[]=orthoepy' -f 'names[]=pronunciation-integrity'
```
Verify with `gh api repos/Sohadot/Orthoepical --jq '{description,homepage,topics}'`.
