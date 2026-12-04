#!/bin/sh
# Шақыртуларды сайтқа шығарады: күнтізбе файлдарын (.ics) жасап, GitHub-қа жібереді.
# Қолдану:  sh publish.sh "Жаңа шақырту: Дәулет & Мөлдір"
set -e
cd "$(dirname "$0")"
python3 make_ics.py
git add -A
if git diff --cached --quiet; then
  echo "Өзгеріс жоқ — шығаратын ештеңе жоқ."
  exit 0
fi
git commit -q -m "${1:-Жаңа шақырту}"
git push -q
echo "Жіберілді ✅ 1–2 минуттан кейін сайтта шығады: https://bekbolkalau.github.io/shaqyru/"
