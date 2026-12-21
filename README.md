Interaktīvs tests:
-----------------
https://avjgit.github.io/mi-pd/datubazu-tests.html

Automatizēta ss.lv lasīšana:
----------------------------
Atver Task Scheduler (meklē Start izvēlnē) un spied Create Task (nevis "Basic Task").

General: nosaukums, piemēram, ss.lv auto.
Triggers → New: "Daily", laiks, piemēram, 18:00.
Actions → New: "Start a program", ar Browse izvēlies palaist.bat.
Conditions: portatīvajam datoram noņem ķeksi "Start the task only if the computer is on AC power".
Settings: ieliec ķeksi "Run task as soon as possible after a scheduled start is missed".

Spied OK.