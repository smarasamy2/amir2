#!/usr/bin/env python3
"""
BrightPrintsNY - Notion Templates Catalog PDF Generator
Builds an attractive PDF catalog from a list of Notion template URLs.
Pure Python, no external dependencies (writes raw PDF 1.4).
"""
import re
from pathlib import Path

# ---------------------------------------------------------------------------
# 1.  INPUT DATA: all template URLs (in the order provided by the user)
# ---------------------------------------------------------------------------
RAW_URLS = """
https://gentle-sail-296.notion.site/Remaining-Task-Reminder-11a864d3f334803a9779ce0f4115fa81?pvs=4
https://gentle-sail-296.notion.site/Meal-Planner-119864d3f334802aab50c6a0cd01595d?pvs=4
https://gentle-sail-296.notion.site/Knowledge-Hub-119864d3f3348098b824e60f79d7df65?pvs=4
https://gentle-sail-296.notion.site/Life-OS-2024-119864d3f334807786d1d2dcd4415cb2?pvs=4
https://gentle-sail-296.notion.site/Finance-Tracker-119864d3f33480adbf34d6f243a1b8e5?pvs=4
https://gentle-sail-296.notion.site/Gratitude-Journal-119864d3f33480e4b7f9f96f98204ecf?pvs=4
https://gentle-sail-296.notion.site/Goal-Tracker-Dashboard-119864d3f334808e9748e69fe80f1e50?pvs=4
https://gentle-sail-296.notion.site/Finance-with-Notion-119864d3f33480ca99ffcf4b95210432?pvs=4
https://gentle-sail-296.notion.site/Ultimate-Travel-Planner-119864d3f3348048bf0edf87bf0d384f?pvs=4
https://gentle-sail-296.notion.site/The-Journal-119864d3f33480bab5b7cd097674b7dc?pvs=4
https://gentle-sail-296.notion.site/Quick-Notes-Y-119864d3f33480c09896d0c41f4ef249?pvs=4
https://gentle-sail-296.notion.site/Habit-Tracker-119864d3f3348035b532ec624bfa28f7?pvs=4
https://gentle-sail-296.notion.site/Project-Tracker-119864d3f334808bbdeefe5230550ebc?pvs=4
https://gentle-sail-296.notion.site/Content-Creator-Hub-119864d3f33480b4bf7bfbb0fc01fec5?pvs=4
https://gentle-sail-296.notion.site/119864d3f3348045a193cb5ed8994d97?v=119864d3f3348142ac06000cdda547dc&pvs=4
https://webeia.notion.site/Student-Hub-db1f00abf18242969ad7d003bcbfaf18?pvs=4
https://gentle-sail-296.notion.site/Project-Tracker-119864d3f334807da13ed5d227fbc88f?pvs=4
https://gentle-sail-296.notion.site/Social-Media-Planner-119864d3f334807d9f63e80b78cc6f76?pvs=4
https://gentle-sail-296.notion.site/119864d3f33480798620d830f40ef655?v=119864d3f334812ebd7d000c2a3a7ba5&pvs=4
https://gentle-sail-296.notion.site/Notebook-119864d3f334800e9a93f9319ce79a92?pvs=4
https://gentle-sail-296.notion.site/Goal-Manager-119864d3f334802f93fbd44476b3161c?pvs=4
https://gentle-sail-296.notion.site/119864d3f3348092b8bef3219dd3fb2f?v=119864d3f33481d39a21000c5e308812&pvs=4
https://gentle-sail-296.notion.site/Objective-Dairy-119864d3f3348008818ec7def2ac7c59?pvs=4
https://gentle-sail-296.notion.site/Daily-Habit-Tracker-119864d3f33480709f96cff6cc10b830?pvs=4
https://gentle-sail-296.notion.site/Calendar-Storyline-119864d3f33480f3b0dbef451350e4a6?pvs=4
https://gentle-sail-296.notion.site/Lead-List-Template-119864d3f33480868d31d2e70b841bd2?pvs=4
https://gentle-sail-296.notion.site/50-States-Simple-Quest-119864d3f33480a98a65fa66c64d0b71?pvs=4
https://gentle-sail-296.notion.site/Easy-Daily-Routine-Tracker-119864d3f3348041aa6ffb6e2402e253?pvs=4
https://gentle-sail-296.notion.site/119864d3f334805c8fb3dec7b330aa13?v=119864d3f334814d83e6000cd6f918ea&pvs=4
https://gentle-sail-296.notion.site/119864d3f334807ea484e2c005068b7d?v=119864d3f334813a977b000c28975baf&pvs=4
https://gentle-sail-296.notion.site/119864d3f33480b68a97f6c6897eb2d6?v=119864d3f33481329300000cbf62a91b&pvs=4
https://gentle-sail-296.notion.site/Business-Metrics-Log-119864d3f3348050bc92f504f0f8d223?pvs=4
https://gentle-sail-296.notion.site/119864d3f3348095a642fc5a272272b5?v=119864d3f33481489be5000c5c3612ff&pvs=4
https://gentle-sail-296.notion.site/Unravel-GPT-4-A-Concise-Course-119864d3f33480558f86c2f9000fcb7c?pvs=4
https://gentle-sail-296.notion.site/Notion-Quick-Keyboard-Guide-119864d3f33480f2bbe0e1d79f49c35b?pvs=4
https://gentle-sail-296.notion.site/Notion-Helper-Bot-119864d3f3348012b248d857b437cd39?pvs=4
https://gentle-sail-296.notion.site/Focus-Finish-Project-Tracker-Notion-Template-119864d3f33480d3a25afa506f9a97e9?pvs=4
https://gentle-sail-296.notion.site/90-Fill-In-The-Blank-Hooks-For-Twitter-119864d3f33480e79f05ff4d7187c4c9?pvs=4
https://gentle-sail-296.notion.site/Social-Media-Manager-119864d3f334807eb691fa824da2a267?pvs=4
https://gentle-sail-296.notion.site/Goal-Manager-119864d3f33480778a45c994dcdfe7e4?pvs=4
https://gentle-sail-296.notion.site/Quicky-Journal-119864d3f334805388f1e4bfac8c4a06?pvs=4
https://gentle-sail-296.notion.site/Manage-Project-119864d3f3348018a227ff7969b3e902?pvs=4
https://gentle-sail-296.notion.site/Notebook-119864d3f33480eaa3d5c91866fd2601?pvs=4
https://gentle-sail-296.notion.site/Quick-Flash-Note-119864d3f33480c18b40d48304ae88df?pvs=4
https://gentle-sail-296.notion.site/119864d3f334800c8f58db06cd0049ff?v=119864d3f3348187b029000ca25bac2c&pvs=4
https://gentle-sail-296.notion.site/Subscription-Manager-119864d3f33480a0a42ff9ce124de0ff?pvs=4
https://gentle-sail-296.notion.site/Daily-Routine-Dashboard-119864d3f3348072a67de56a021f590e?pvs=4
https://gentle-sail-296.notion.site/Dating-Manager-119864d3f3348010a03ecaebe2a51732?pvs=4
https://gentle-sail-296.notion.site/Project-Research-Freelance-Projects-119864d3f3348060b4dbe922d31f459a?pvs=4
https://gentle-sail-296.notion.site/Easy-Subscription-Manager-119864d3f3348018870ada54528b6e5b?pvs=4
https://gentle-sail-296.notion.site/Plan-Meals-119864d3f334804a993df26cbbd40d29?pvs=4
https://gentle-sail-296.notion.site/My-Daily-Planner-119864d3f33480fd8000e46ec22626a3?pvs=4
https://gentle-sail-296.notion.site/Discover-Product-119864d3f3348068a4cce1085031bdba?pvs=4
https://gentle-sail-296.notion.site/Subscription-Manager-119864d3f3348092ad0bee574e507433?pvs=4
https://gentle-sail-296.notion.site/Ultimate-Goal-Tracker-119864d3f33480148461f1eb19d513c5?pvs=4
https://gentle-sail-296.notion.site/AI-Prompt-119864d3f33480e6a3e0c37ea04cecda?pvs=4
https://gentle-sail-296.notion.site/Daily-Habit-Logger-119864d3f33480e9a462d5cc47df5f08?pvs=4
https://gentle-sail-296.notion.site/Virtual-office-Meeting-Agenda-119864d3f3348027a7bdffcea2d0466b?pvs=4
https://gentle-sail-296.notion.site/Percentage-Calendar-tracker-119864d3f33480faa740def954133e66?pvs=4
https://gentle-sail-296.notion.site/Smart-Bookshelf-Logs-119864d3f3348032a6cfd1072983d78e?pvs=4
https://gentle-sail-296.notion.site/Teachers-Video-Library-119864d3f33480e7aee5d3d3007022a0?pvs=4
https://gentle-sail-296.notion.site/Task-Table-Manager-119864d3f334807a9ea0d37dd82a5ea3?pvs=4
https://gentle-sail-296.notion.site/Your-Annual-Goals-119864d3f3348033a06fd81f01769810?pvs=4
https://gentle-sail-296.notion.site/CV-Template-119864d3f3348006a5a8f8d77528717f?pvs=4
https://gentle-sail-296.notion.site/Your-SWOT-Analysis-119864d3f334808392dee372a20e8068?pvs=4
https://gentle-sail-296.notion.site/OS-Course-Schedule-119864d3f33480d1a686cb01b9d6d2a1?pvs=4
https://gentle-sail-296.notion.site/Manage-Password-119864d3f33480cdbac8fe03876dcb01?pvs=4
https://gentle-sail-296.notion.site/OS-For-Software-Developer-119864d3f3348086a6d9eec8b19b44fd?pvs=4
https://gentle-sail-296.notion.site/The-Daily-Life-Goal-Pulse-119864d3f334808385a7c4723a8df832?pvs=4
https://gentle-sail-296.notion.site/Study-Bundle-119864d3f33480ef91edd8761456f325?pvs=4
https://gentle-sail-296.notion.site/Simple-Projects-Best-for-Productivity-119864d3f33480f0a5abc9ebed90ab87?pvs=4
https://gentle-sail-296.notion.site/Easy-Notes-Board-119864d3f33480c99186ce192b12cd82?pvs=4
https://gentle-sail-296.notion.site/Finance-Tracking-119864d3f33480eea23dd6545d595a88?pvs=4
https://gentle-sail-296.notion.site/Personal-Assistant-119864d3f334800a9bc6d0fc282282dc?pvs=4
https://gentle-sail-296.notion.site/home-119864d3f3348099b544ed2ed44ec202?pvs=4
https://gentle-sail-296.notion.site/Task-Box-Pro-For-Notion-119864d3f334804693e4da783f709dbd?pvs=4
https://gentle-sail-296.notion.site/Resources-Book-Tracker-119864d3f33480a9be30c37562fde442?pvs=4
https://gentle-sail-296.notion.site/Centre-Of-Gamification-Template-119864d3f33480baac9aec820ffea16f?pvs=4
https://gentle-sail-296.notion.site/Beautiful-Moments-Mood-Check-In-Basic-119864d3f3348024bb50ccfd6575bcd3?pvs=4
https://gentle-sail-296.notion.site/Student-Log-119864d3f334803c8f39f82bc12dec2a?pvs=4
https://gentle-sail-296.notion.site/Student-Logger-119864d3f3348004a21ec32d7cadd375?pvs=4
https://gentle-sail-296.notion.site/Pet-Care-Genius-119864d3f3348057925ad829ecb3a5fc?pvs=4
https://gentle-sail-296.notion.site/Personal-Goal-Tracker-119864d3f33480759892d29f44b5981f?pvs=4
https://gentle-sail-296.notion.site/Smart-Education-Schedule-for-everyone-119864d3f33480368cd0e84edcde4113?pvs=4
https://gentle-sail-296.notion.site/ChatGPT-Sandbox-Play-and-Experiment-119864d3f334808dacf0fac532d0c0cd?pvs=4
https://gentle-sail-296.notion.site/119864d3f334802f86b1f1b1c7988e58?v=119864d3f33481d29be3000c76b85612&pvs=4
https://gentle-sail-296.notion.site/John-Doe-CV-Template-119864d3f33480549922c0ba87d4252d?pvs=4
https://gentle-sail-296.notion.site/Productivity-System-Of-Benjamin-Franklin-s-119864d3f33480ba8038ddb6a077cc95?pvs=4
https://gentle-sail-296.notion.site/Audience-Growth-Tool-for-ChatGPT-With-Resources-119864d3f334803b9a0ec30564b6eb8c?pvs=4
https://gentle-sail-296.notion.site/Daily-Routine-119864d3f33480e2ad16dc9a1da4326f?pvs=4
https://gentle-sail-296.notion.site/Shop-Manager-3-0-119864d3f3348027afdaebfe72540904?pvs=4
https://gentle-sail-296.notion.site/Games-for-Everyone-119864d3f33480a682ffe5a82e8ac6e8?pvs=4
https://gentle-sail-296.notion.site/Disease-Management-119864d3f334804bab73e06ec46ace4a?pvs=4
https://gentle-sail-296.notion.site/Simple-Media-Manager-119864d3f33480ab8588f94b0d17b1bc?pvs=4
https://gentle-sail-296.notion.site/Investment-Summary-Tracker-119864d3f334802e8e50ec65257f94d4?pvs=4
https://gentle-sail-296.notion.site/Finance-Managment-Dashboard-119864d3f33480e89e5fe11ce00283e2?pvs=4
https://gentle-sail-296.notion.site/Delicious-Delights-A-Recipe-Hub-119864d3f334804ba662d0a4be9da8f6?pvs=4
https://gentle-sail-296.notion.site/Effortlessly-Track-Your-Daily-Habits-119864d3f334804c866dc7eeff330f7c?pvs=4
https://gentle-sail-296.notion.site/Daily-Goals-119864d3f33480be851bee163751d78a?pvs=4
https://gentle-sail-296.notion.site/Health-and-Daily-Tasks-YE-119864d3f334809e8cedcd42d36ad565?pvs=4
https://gentle-sail-296.notion.site/Social-Media-Task-Management-Planner-119864d3f33480f58ed7df0bf0261223?pvs=4
https://gentle-sail-296.notion.site/Freelancer-s-Project-Managment-119864d3f3348057b29af2b158bf431b?pvs=4
https://gentle-sail-296.notion.site/Quick-Notes-App-119864d3f3348099bac9eb2613873a89?pvs=4
https://gentle-sail-296.notion.site/Weekly-Plan-Manager-119864d3f3348050889adecf4f301d05?pvs=4
https://gentle-sail-296.notion.site/Easy-Calendar-Tutorial-119864d3f33480aab11af139abea87fb?pvs=4
https://gentle-sail-296.notion.site/Simple-Master-Calender-B-119864d3f3348044b7fdc0f7a5443580?pvs=4
https://gentle-sail-296.notion.site/Task-For-Life-Planner-Tracker-119864d3f334807aa590fd81a61d0675?pvs=4
https://gentle-sail-296.notion.site/Log-of-Dream-119864d3f334805f922dcd45594cae87?pvs=4
https://gentle-sail-296.notion.site/Tech-Code-Stack-118864d3f334800e9428e5349926fd5c?pvs=4
https://gentle-sail-296.notion.site/118864d3f334800e9428e5349926fd5c?v=118864d3f33481648358000cd9af8068&pvs=4
https://gentle-sail-296.notion.site/Women-Health-118864d3f33480b68352cb0b7c00ecf2?pvs=4
https://gentle-sail-296.notion.site/To-Do-Checklist-118864d3f33480f8ab91c3ab2d3ea8c1?pvs=4
https://gentle-sail-296.notion.site/Daily-Journal-Plan-118864d3f334803aba1ffaa6bef4b3da?pvs=4
https://gentle-sail-296.notion.site/Action-Plan-Blueprint-118864d3f33480c19480daee444267e8?pvs=4
https://gentle-sail-296.notion.site/General-Life-Tracker-118864d3f334808cb874fd8cc104c3e3?pvs=4
https://gentle-sail-296.notion.site/Global-Tags-drag-and-drop-118864d3f33480ee8185e782c1a34996?pvs=4
https://gentle-sail-296.notion.site/Task-managment-119864d3f33480fdbe94e7b315ff0a76?pvs=4
https://gentle-sail-296.notion.site/Daily-Routine-Tasks-Journal-119864d3f33480019a74d8a11258d68e?pvs=4
https://gentle-sail-296.notion.site/Task-list-Checker-118864d3f3348016b775c3c0ee43a0bf?pvs=4
https://gentle-sail-296.notion.site/118864d3f3348074a8c9e02e7a6e0ed5?v=118864d3f334810093fe000c1f64fc7b&pvs=4
https://gentle-sail-296.notion.site/Calendar-Habit-Tracker-118864d3f33480a9bae6d479d0f6a01f?pvs=4
https://gentle-sail-296.notion.site/118864d3f3348082a083fb8012bd4a9a?v=118864d3f334815381e8000c7c9fbf6c&pvs=4
https://gentle-sail-296.notion.site/Notion-Design-Rating-System-118864d3f334803d928fc693f16aa6fc?pvs=4
https://gentle-sail-296.notion.site/Simple-Flashcards-118864d3f33480d38bade4071a99ac91?pvs=4
https://gentle-sail-296.notion.site/Daily-Detailed-Habits-Tracker-118864d3f33480ef8ed9d037edb9d75b?pvs=4
https://gentle-sail-296.notion.site/Simple-Quick-Mark-Web-118864d3f33480d08a9dcee977183cd7?pvs=4
https://gentle-sail-296.notion.site/Simple-Quad-Alert-Matrix-tutorial-118864d3f33480d7bca4e48fa13ad0a2?pvs=4
https://gentle-sail-296.notion.site/Template-For-University-119864d3f33480f98b77ca5559c3d34a?pvs=4
https://gentle-sail-296.notion.site/Cafe-Tracker-118864d3f33480b0aa20e9f69ec04ff0?pvs=4
https://gentle-sail-296.notion.site/118864d3f334806e84ccf1842faa8cef?v=118864d3f334810cadbe000cb2e6aba3&pvs=4
https://gentle-sail-296.notion.site/Project-Tracker-Invoice-118864d3f334801d8b78dcf63de38194?pvs=4
https://gentle-sail-296.notion.site/Financial-Planner-B-118864d3f33480039c4aca5eda295904?pvs=4
https://gentle-sail-296.notion.site/Food-Dashboard-118864d3f334805691d6fb2fdcf743bb?pvs=4
https://gentle-sail-296.notion.site/Simple-Journal-118864d3f334809a8eefd9a40ebfe1b8?pvs=4
https://gentle-sail-296.notion.site/118864d3f33480e892cfd6e8572125a6?v=118864d3f33481518dac000c85f7c2fe&pvs=4
https://gentle-sail-296.notion.site/118864d3f33480868391e20f18ad901b?v=118864d3f334814ba0b4000cb12dd049&pvs=4
https://gentle-sail-296.notion.site/Home-Personal-Growth-Guide-118864d3f334803ca37ddc2269b16d92?pvs=4
https://gentle-sail-296.notion.site/Amsterdam-Local-Living-Guide-118864d3f33480b4b58eefcaa75c6653?pvs=4
https://gentle-sail-296.notion.site/Quick-Feedback-Design-118864d3f334807f9b04d1ceb61ca70c?pvs=4
https://gentle-sail-296.notion.site/118864d3f33480afbfc1c5ab868e4ad3?v=118864d3f3348144aff0000c9bb2be90&pvs=4
https://gentle-sail-296.notion.site/Company-Hub-118864d3f334807490e0f760d8cf2ffe?pvs=4
https://gentle-sail-296.notion.site/Planned-Trip-118864d3f33480ad82cdd6bdd61f70f7?pvs=4
https://gentle-sail-296.notion.site/118864d3f3348020bb18c924302c44c1?v=118864d3f33481afb4ae000c6c4b8801&pvs=4
https://gentle-sail-296.notion.site/Investment-Monitor-118864d3f3348033849fd7003166f82b?pvs=4
https://gentle-sail-296.notion.site/118864d3f33480fba96dfa1968d0a0a8?v=118864d3f33481c6b62c000ce28b2265&pvs=4
https://gentle-sail-296.notion.site/Home-template-118864d3f33480c2be08c6cc01d15542?pvs=4
https://gentle-sail-296.notion.site/Digital-Library-118864d3f334805fa362c0f6486b0f0c?pvs=4
https://gentle-sail-296.notion.site/Life-Planner-118864d3f33480b199c3f5bdeb965b93?pvs=4
https://gentle-sail-296.notion.site/OKR-EN-118864d3f3348081aa83f19d2c6c5325?pvs=4
https://gentle-sail-296.notion.site/Brain-2-0-118864d3f33480d99e5cde9d41773ada?pvs=4
https://gentle-sail-296.notion.site/Recharge-118864d3f33480ea8020fca2f74fb48e?pvs=4
https://gentle-sail-296.notion.site/BASIC-CRM-118864d3f334804c92c0f3059b854d35?pvs=4
https://gentle-sail-296.notion.site/Urban-fantasy-118864d3f3348075914af4118d2ffead?pvs=4
https://gentle-sail-296.notion.site/Dream-workshop-TEMPLATE-118864d3f334806c8865cd72b77eb625?pvs=4
https://gentle-sail-296.notion.site/Ultimate-Notionpedia-118864d3f33480b78bf5c2bb66b56cc1?pvs=4
https://gentle-sail-296.notion.site/Dashboard-in-the-rain-118864d3f33480959967edb7bfbc6b8c?pvs=4
https://gentle-sail-296.notion.site/spiderverse-dashboard-118864d3f33480bfaaabf8105fb46a14?pvs=4
https://gentle-sail-296.notion.site/Academic-Hub-Homepage-118864d3f3348022b743e6ce5211134e?pvs=4
https://gentle-sail-296.notion.site/Content-Creator-118864d3f334800da11ed7f4c0b44636?pvs=4
https://gentle-sail-296.notion.site/Hunter-118864d3f334801fa220e0e8b39e517c?pvs=4
https://gentle-sail-296.notion.site/Atomic-Dashboard-118864d3f33480bda5dadd4c929d75d4?pvs=4
https://gentle-sail-296.notion.site/118864d3f33480b99d00c069fecb660c?v=118864d3f33481a3aeae000c7433c7b5&pvs=4
https://gentle-sail-296.notion.site/Life-Planner-118864d3f33480c5ae6bc05df5640b19?pvs=4
https://gentle-sail-296.notion.site/Smart-Folder-Organizer-118864d3f33480a2958cdb5e162ab4a0?pvs=4
https://gentle-sail-296.notion.site/Simple-file-Management-118864d3f3348023be8ee5dfad58ca02?pvs=4
https://gentle-sail-296.notion.site/Pomodoro-Time-and-Plan-Tracker-118864d3f3348016bb6bdaf5f9b52302?pvs=4
https://gentle-sail-296.notion.site/Notion-Smart-Reading-Log-118864d3f3348064b1efee8e6d222eab?pvs=4
https://gentle-sail-296.notion.site/Habit-Tracker-118864d3f3348086bdd5c0a16b43ec7a?pvs=4
https://gentle-sail-296.notion.site/CV-Template-118864d3f334802a95f2dcc013646025?pvs=4
https://gentle-sail-296.notion.site/Home-Sweet-Home-118864d3f33480dda3a7cb6a91fa20da?pvs=4
https://gentle-sail-296.notion.site/eCommerce-Task-Log-118864d3f334808fa406f08184cebc4d?pvs=4
https://gentle-sail-296.notion.site/OverDrive-Template-turn-on-dark-mode-118864d3f334809087f6f64dd41a140f?pvs=4
https://gentle-sail-296.notion.site/Brand-manual-118864d3f334801d96ead2c2bb759cc5?pvs=4
https://gentle-sail-296.notion.site/Ultimate-Notion-Hub-118864d3f334801190cce76b43b2faf6?pvs=4
https://gentle-sail-296.notion.site/Grad-school-Manager-118864d3f33480f6b25de320621e9765?pvs=4
https://gentle-sail-296.notion.site/118864d3f33480c4bb63f28404fff658?v=118864d3f334813193a1000c3127e226&pvs=4
https://gentle-sail-296.notion.site/Personal-Health-Tracker-118864d3f334804f8f26e3072d91b224?pvs=4
https://gentle-sail-296.notion.site/Climbing-plans-log-Basic-118864d3f33480c69557f61f6093ca2b?pvs=4
https://gentle-sail-296.notion.site/118864d3f33480caac66d94b1b01e641?v=118864d3f334814da066000c204d8b74&pvs=4
https://gentle-sail-296.notion.site/Trip-Scheduler-118864d3f3348021bfccfa1ee771581f?pvs=4
https://gentle-sail-296.notion.site/Food-Preparation-118864d3f3348079b1a1d94a37deaf52?pvs=4
https://gentle-sail-296.notion.site/118864d3f3348089a319f55fbfac6d4d?v=118864d3f33481a1a6fe000c44f52ca3&pvs=4
https://gentle-sail-296.notion.site/Decade-Assessment-118864d3f334803c8327ca3d7255ba85?pvs=4
https://gentle-sail-296.notion.site/My-Productivity-Hub-118864d3f334801fa50af9b2badb8a2e?pvs=4
https://gentle-sail-296.notion.site/Yearly-Accomplishments-Report-118864d3f33480fabe7df327d8820304?pvs=4
https://plrdigitalclub.notion.site/Preparation-Plan-for-Earthquake-1ae4a64578d74c0fb1177fd975001941?pvs=4
https://gentle-sail-296.notion.site/THAT-GIRL-119864d3f334802cafc7c8c5666a2c4d?pvs=4
https://gentle-sail-296.notion.site/118864d3f334803ba6a7cc4ace71d4ab?v=118864d3f334810bb4c8000c1c5e67dd&pvs=4
https://gentle-sail-296.notion.site/Target-Tracker-118864d3f3348063bf7fee784c72cca4?pvs=4
https://gentle-sail-296.notion.site/Notion-Tweet-log-118864d3f334801d89dadcd1bf83cead?pvs=4
https://gentle-sail-296.notion.site/Finances-on-Point-118864d3f334805ab4cceb18c05510a8?pvs=4
https://www.canva.com/design/DAGSz4vQA7U/FHd33CUseohMvNuNe7DtFQ/view?utm_content=DAGSz4vQA7U&utm_campaign=designshare&utm_medium=link&utm_source=publishsharelink&mode=preview
"""

# ---------------------------------------------------------------------------
# 2.  Parse URLs into (title, url) pairs
# ---------------------------------------------------------------------------
def parse_title(url: str) -> str:
    """Extract a human-readable title from a Notion URL path."""
    m = re.search(r"://[^/]+/([^?]+)", url)
    if not m:
        return ""
    path = m.group(1)
    # Strip trailing 32-hex ID (with optional leading dash)
    path = re.sub(r"-?[0-9a-f]{32}$", "", path)
    if not path or re.fullmatch(r"[0-9a-f]{32}", path):
        return ""
    return re.sub(r"\s+", " ", path.replace("-", " ").strip())


def clean_title(t: str) -> str:
    # "3 0" -> "3.0", "2 0" -> "2.0"  (version-number pattern)
    t = re.sub(r"(\d+)\s+(\d+)(\s|$)", r"\1.\2\3", t)
    # Fix common typos / abbreviations for nicer display
    fixups = {
        "Objective Dairy": "Objective Diary",
        "Task managment": "Task Management",
        "Finance Managment Dashboard": "Finance Management Dashboard",
        "Freelancer s Project Managment": "Freelancer's Project Management",
        "Productivity System Of Benjamin Franklin s":
            "Productivity System of Benjamin Franklin",
        "90 Fill In The Blank Hooks For Twitter":
            "90 Fill-in-the-Blank Hooks for Twitter",
        "OKR EN": "OKR (English)",
        "home": "Home Dashboard",
        "Home template": "Home Template",
        "spiderverse dashboard": "Spider-Verse Dashboard",
        "OverDrive Template turn on dark mode":
            "OverDrive Template (Dark Mode)",
        "Simple Master Calender B": "Simple Master Calendar",
        "Unravel GPT 4 A Concise Course": "Unravel GPT-4: A Concise Course",
        "Delicious Delights A Recipe Hub": "Delicious Delights: Recipe Hub",
        "50 States Simple Quest": "50 States Simple Quest",
        "THAT GIRL": "That Girl",
        "Global Tags drag and drop": "Global Tags (Drag & Drop)",
        "Beautiful Moments Mood Check In Basic":
            "Beautiful Moments Mood Check-In",
        "Health and Daily Tasks YE": "Health & Daily Tasks",
        "Quick Notes Y": "Quick Notes",
        "Simple Quick Mark Web": "Simple Quick-Mark Web",
        "Simple Quad Alert Matrix tutorial": "Quad Alert Matrix Tutorial",
        "Focus Finish Project Tracker Notion Template":
            "Focus & Finish Project Tracker",
        "Audience Growth Tool for ChatGPT With Resources":
            "Audience Growth Tool for ChatGPT",
    }
    t = fixups.get(t, t)
    return t.strip()


def build_template_list():
    urls = [u.strip() for u in RAW_URLS.strip().splitlines() if u.strip()]
    items = []
    untitled_ctr = 0
    for u in urls:
        if "canva.com" in u:
            items.append(("Design Preview (Canva)", u, True))
            continue
        raw = parse_title(u)
        if not raw:
            untitled_ctr += 1
            title = f"Notion Dashboard #{untitled_ctr}"
        else:
            title = clean_title(raw)
        items.append((title, u, False))
    return items


# ---------------------------------------------------------------------------
# 3.  Description generator (keyword-based)
# ---------------------------------------------------------------------------
DESC_RULES = [
    (("canva", "design"),
        "Bonus design preview - see the catalog cover and promotional artwork."),
    (("track", "tracker", "log", "logger", "monitor"),
        "Track your daily progress, habits, and metrics in one elegant place."),
    (("plan", "planner", "schedule", "calendar", "weekly", "daily"),
        "Plan your days, weeks, and long-term goals with calm clarity."),
    (("journal", "diary", "dream", "gratitude", "mood", "reflection"),
        "Reflect, write, and capture your journey in a beautiful space."),
    (("finance", "money", "invest", "budget", "subscription", "payment"),
        "Manage budgets, expenses, and investments with total clarity."),
    (("project", "task", "freelance", "invoice"),
        "Organize projects, tasks, and deadlines for smooth delivery."),
    (("meal", "recipe", "food", "delight"),
        "Plan meals, build recipes, and stay on top of your kitchen."),
    (("travel", "trip", "journey", "local", "states", "amsterdam"),
        "Plan trips, build itineraries, and save memories in one hub."),
    (("goal", "okr", "objective", "target", "annual", "decade"),
        "Set, track, and achieve meaningful goals with structure."),
    (("social", "content creator", "twitter", "hook", "audience", "tweet"),
        "Plan, schedule, and grow your social media presence."),
    (("cv", "resume", "doe"),
        "Craft a polished resume that stands out to recruiters."),
    (("note", "notes", "notebook", "knowledge", "flash", "notionpedia",
      "bookshelf", "book", "library", "reading"),
        "Capture ideas, notes, and knowledge in an organized hub."),
    (("student", "school", "course", "study", "university", "academic",
      "flashcard", "grad"),
        "Stay on top of classes, assignments, and study goals."),
    (("health", "pet", "disease", "women", "climb", "recharge", "routine"),
        "Nurture wellness, habits, and care routines with confidence."),
    (("brand", "business", "shop", "crm", "lead", "company", "ecommerce",
      "metric", "discover product"),
        "Run your business, brand, and customers like a pro."),
    (("password", "folder", "file", "organizer"),
        "Keep information safe, organized, and easy to access."),
    (("ai", "gpt", "chatgpt", "prompt", "helper bot"),
        "Supercharge your AI workflow with curated prompts and tools."),
    (("hub", "dashboard", "os", "life", "personal", "productivity",
      "atomic", "brain", "ultimate", "home"),
        "A central dashboard to bring every area of your life together."),
    (("habit",),
        "Build strong habits with an easy, consistent tracking system."),
    (("meeting", "agenda", "virtual"),
        "Run effective meetings with structured agendas and follow-ups."),
    (("game", "gamification", "dating", "urban", "that girl", "spider"),
        "A fun, creative template to mix play into your workflow."),
    (("quick", "fast", "easy", "simple"),
        "A lightweight, no-fuss template that's ready to use in minutes."),
    (("keyboard", "tutorial", "rating", "tech", "code", "developer"),
        "A helpful learning companion with tips, refs, and quick guides."),
    (("pomodoro", "focus"),
        "Stay focused with timed work sessions and clean tracking."),
    (("template", "university"),
        "A polished Notion template ready to plug into your workspace."),
    (("manage", "manager", "manual"),
        "Stay on top of tasks, people, and processes effortlessly."),
    (("earthquake", "preparation"),
        "A preparation plan to stay safe and organized in emergencies."),
]


def make_desc(title: str, is_canva: bool = False) -> str:
    t = title.lower()
    if is_canva:
        return DESC_RULES[0][1]
    for keys, desc in DESC_RULES:
        for k in keys:
            if k in t:
                return desc
    return "A polished Notion template ready to plug into your workspace."


# ---------------------------------------------------------------------------
# 4.  Text-width tables for Helvetica (for centering / wrapping)
# ---------------------------------------------------------------------------
_HELV = {}
_HELV_BOLD = {}


def _seed_widths():
    # Helvetica (regular)
    regular = {
        " ": 278, "!": 278, '"': 355, "#": 556, "$": 556, "%": 889, "&": 667,
        "'": 191, "(": 333, ")": 333, "*": 389, "+": 584, ",": 278, "-": 333,
        ".": 278, "/": 278,
        ":": 278, ";": 278, "<": 584, "=": 584, ">": 584, "?": 556, "@": 1015,
        "A": 667, "B": 667, "C": 722, "D": 722, "E": 667, "F": 611, "G": 778,
        "H": 722, "I": 278, "J": 500, "K": 667, "L": 556, "M": 833, "N": 722,
        "O": 778, "P": 667, "Q": 778, "R": 722, "S": 667, "T": 611, "U": 722,
        "V": 667, "W": 944, "X": 667, "Y": 667, "Z": 611,
        "[": 278, "\\": 278, "]": 278, "^": 469, "_": 556, "`": 333,
        "a": 556, "b": 556, "c": 500, "d": 556, "e": 556, "f": 278, "g": 556,
        "h": 556, "i": 222, "j": 222, "k": 500, "l": 222, "m": 833, "n": 556,
        "o": 556, "p": 556, "q": 556, "r": 333, "s": 500, "t": 278, "u": 556,
        "v": 500, "w": 722, "x": 500, "y": 500, "z": 500,
        "{": 334, "|": 260, "}": 334, "~": 584,
    }
    for d in (48, 49, 50, 51, 52, 53, 54, 55, 56, 57):
        regular[chr(d)] = 556
    bold = dict(regular)
    # Key overrides for bold
    bold_over = {
        " ": 278, "!": 333, '"': 474, "'": 238, "&": 722,
        "A": 722, "B": 722, "C": 722, "D": 722, "E": 667, "F": 611, "G": 778,
        "H": 722, "I": 278, "J": 556, "K": 722, "L": 611, "M": 833, "N": 722,
        "O": 778, "P": 667, "Q": 778, "R": 722, "S": 667, "T": 611, "U": 722,
        "V": 667, "W": 944, "X": 667, "Y": 667, "Z": 611,
        "a": 556, "b": 611, "c": 556, "d": 611, "e": 556, "f": 333, "g": 611,
        "h": 611, "i": 278, "j": 278, "k": 556, "l": 278, "m": 889, "n": 611,
        "o": 611, "p": 611, "q": 611, "r": 389, "s": 556, "t": 333, "u": 611,
        "v": 556, "w": 778, "x": 556, "y": 556, "z": 500,
        "-": 333, ".": 278, ",": 278,
    }
    bold.update(bold_over)
    _HELV.update(regular)
    _HELV_BOLD.update(bold)


_seed_widths()


def text_width(s: str, size: float, bold: bool = False) -> float:
    tbl = _HELV_BOLD if bold else _HELV
    total = 0
    for ch in s:
        total += tbl.get(ch, 500)
    return total * size / 1000.0


def wrap_text(s: str, max_w: float, size: float, bold: bool = False,
              max_lines: int = 2) -> list:
    words = s.split()
    lines, cur = [], ""
    for w in words:
        cand = (cur + " " + w).strip()
        if text_width(cand, size, bold) <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
            if len(lines) >= max_lines:
                # truncate current with ellipsis
                while cur and text_width(cur + "...", size, bold) > max_w:
                    cur = cur[:-1]
                lines = lines[:max_lines - 1] + [cur + "..."] if cur else lines
                return lines[:max_lines]
    if cur:
        lines.append(cur)
    return lines[:max_lines]


# ---------------------------------------------------------------------------
# 5.  PDF builder (raw PDF 1.4, no external libs)
# ---------------------------------------------------------------------------
def pdf_escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


class PDF:
    def __init__(self, w: int = 612, h: int = 792):
        self.W = w
        self.H = h
        self.objects = [b""] * 2  # reserve 1=Catalog, 2=Pages tree
        self.pages = []
        # fonts
        self.f_reg = self._add(
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica "
            b"/Encoding /WinAnsiEncoding >>")
        self.f_bold = self._add(
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold "
            b"/Encoding /WinAnsiEncoding >>")
        self.f_ital = self._add(
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Oblique "
            b"/Encoding /WinAnsiEncoding >>")

    def _add(self, body) -> int:
        if isinstance(body, str):
            body = body.encode("latin-1")
        self.objects.append(body)
        return len(self.objects)

    def _set(self, num, body):
        if isinstance(body, str):
            body = body.encode("latin-1")
        self.objects[num - 1] = body

    def add_page(self, content_stream: str, links: list):
        """links: list of (x, y, w, h, url)."""
        payload = content_stream.encode("latin-1")
        body = b"<< /Length " + str(len(payload)).encode() + b" >>\n"
        body += b"stream\n" + payload + b"\nendstream"
        content_num = self._add(body)

        annot_refs = []
        for (x, y, w, h, url) in links:
            url_b = url.encode("latin-1")
            ann = (
                b"<< /Type /Annot /Subtype /Link "
                b"/Rect [" + f"{x:.2f} {y:.2f} {x+w:.2f} {y+h:.2f}".encode()
                + b"] /Border [0 0 0] /H /I "
                b"/A << /S /URI /URI (" + url_b + b") >> >>"
            )
            annot_refs.append(self._add(ann))

        annots = " ".join(f"{n} 0 R" for n in annot_refs)
        page = (
            f"<< /Type /Page /Parent 2 0 R "
            f"/MediaBox [0 0 {self.W} {self.H}] "
            f"/Resources << /Font << /F1 {self.f_reg} 0 R "
            f"/F2 {self.f_bold} 0 R /F3 {self.f_ital} 0 R >> >> "
            f"/Contents {content_num} 0 R "
            f"/Annots [{annots}] >>"
        )
        page_num = self._add(page)
        self.pages.append(page_num)
        return page_num

    def build(self) -> bytes:
        kids = " ".join(f"{p} 0 R" for p in self.pages)
        self._set(2, f"<< /Type /Pages /Kids [{kids}] /Count {len(self.pages)} >>")
        self._set(1, "<< /Type /Catalog /Pages 2 0 R /PageLayout /SinglePage >>")

        out = bytearray(b"%PDF-1.4\n%\xE2\xE3\xCF\xD3\n")
        offsets = []
        for i, body in enumerate(self.objects):
            num = i + 1
            offsets.append(len(out))
            out.extend(f"{num} 0 obj\n".encode())
            out.extend(body)
            out.extend(b"\nendobj\n")
        xref = len(out)
        n = len(self.objects) + 1
        out.extend(f"xref\n0 {n}\n".encode())
        out.extend(b"0000000000 65535 f \n")
        for off in offsets:
            out.extend(f"{off:010d} 00000 n \n".encode())
        out.extend(b"trailer\n")
        out.extend(f"<< /Size {n} /Root 1 0 R >>\n".encode())
        out.extend(f"startxref\n{xref}\n%%EOF\n".encode())
        return bytes(out)


# ---------------------------------------------------------------------------
# 6.  Draw helpers (content-stream primitives)
# ---------------------------------------------------------------------------
class Canvas:
    def __init__(self, w, h):
        self.W, self.H = w, h
        self.ops = []

    def rect_fill(self, x, y, w, h, color):
        r, g, b = color
        self.ops.append(f"{r:.3f} {g:.3f} {b:.3f} rg")
        self.ops.append(f"{x:.2f} {y:.2f} {w:.2f} {h:.2f} re f")

    def text(self, s, x, y, size, color=(0, 0, 0), bold=False, italic=False):
        r, g, b = color
        font = "/F2" if bold else ("/F3" if italic else "/F1")
        self.ops.append(f"{r:.3f} {g:.3f} {b:.3f} rg")
        self.ops.append(f"BT {font} {size} Tf {x:.2f} {y:.2f} Td "
                        f"({pdf_escape(s)}) Tj ET")

    def text_center(self, s, cx, y, size, color=(0, 0, 0),
                    bold=False, italic=False):
        w = text_width(s, size, bold)
        self.text(s, cx - w / 2, y, size, color, bold, italic)

    def dump(self) -> str:
        return "\n".join(self.ops)


# ---------------------------------------------------------------------------
# 7.  Page designers
# ---------------------------------------------------------------------------
# Brand palette
NAVY = (0.082, 0.165, 0.314)     # #15284F
GOLD = (0.933, 0.686, 0.176)     # #EEAF2D
IVORY = (0.984, 0.980, 0.969)    # #FBFAF7
SOFT = (0.954, 0.954, 0.975)     # #F4F4F8
DARK = (0.122, 0.153, 0.216)     # #1F2737
MID = (0.380, 0.420, 0.490)      # #616B7C
LIGHT_LINE = (0.88, 0.88, 0.92)
BTN_TEXT = (1, 1, 1)

W, H = 612, 792


def build_cover(total_count: int) -> (str, list):
    c = Canvas(W, H)
    # Ivory page background
    c.rect_fill(0, 0, W, H, IVORY)

    # Top navy header band
    c.rect_fill(0, H - 150, W, 150, NAVY)
    # Gold accent stripe under band
    c.rect_fill(0, H - 157, W, 5, GOLD)
    # Decorative small squares in header
    c.rect_fill(40, H - 90, 16, 16, GOLD)
    c.rect_fill(W - 56, H - 90, 16, 16, GOLD)

    # Brand on header
    c.text_center("BrightPrintsNY", W / 2, H - 75, 30, BTN_TEXT, bold=True)
    c.text_center("PREMIUM NOTION TEMPLATES COLLECTION", W / 2, H - 105,
                  10, (0.85, 0.88, 0.95), bold=True)

    # Main title block
    c.text_center("NOTION TEMPLATES", W / 2, H - 230, 38, DARK, bold=True)
    c.text_center("VAULT", W / 2, H - 278, 52, NAVY, bold=True)

    # Gold underline
    c.rect_fill(W / 2 - 55, H - 300, 110, 3, GOLD)

    # Thank-you headline
    c.text_center("Thank you for your purchase!", W / 2, H - 340, 22,
                  DARK, italic=True)

    # Intro paragraph
    intro = [
        "We're thrilled to have you here. Inside this beautifully crafted",
        "catalog you'll find a handpicked collection of Notion templates",
        "ready to help you plan, track, and grow every corner of your life.",
    ]
    y = H - 380
    for line in intro:
        c.text_center(line, W / 2, y, 12, MID)
        y -= 19

    # Stats row (2 cards)
    card_y = H - 490
    # Card 1
    c.rect_fill(70, card_y, 220, 70, SOFT)
    c.rect_fill(70, card_y, 4, 70, GOLD)
    c.text(f"{total_count}+", 95, card_y + 38, 26, NAVY, bold=True)
    c.text("TEMPLATES INCLUDED", 95, card_y + 18, 9, MID, bold=True)
    # Card 2
    c.rect_fill(322, card_y, 220, 70, SOFT)
    c.rect_fill(322, card_y, 4, 70, GOLD)
    c.text("Ready", 347, card_y + 38, 26, NAVY, bold=True)
    c.text("TO USE - JUST DUPLICATE", 347, card_y + 18, 9, MID, bold=True)

    # Instructions panel
    box_y, box_h = 150, 200
    c.rect_fill(60, box_y, W - 120, box_h, (1, 1, 1))
    c.rect_fill(60, box_y, 5, box_h, GOLD)
    # header stripe inside box
    c.rect_fill(65, box_y + box_h - 40, W - 125, 40, NAVY)
    c.text("HOW TO USE THIS CATALOG", 85, box_y + box_h - 28, 14,
           BTN_TEXT, bold=True)

    steps = [
        ("1",  "Scroll through the templates ranked from best to last."),
        ("2",  "Click the gold DOWNLOAD button beside any template."),
        ("3",  "On the Notion page that opens, hit 'Duplicate' (top-right)."),
        ("4",  "The template is now in your workspace. Enjoy & customise!"),
    ]
    sy = box_y + box_h - 75
    for num, text in steps:
        # numbered bullet
        c.rect_fill(85, sy - 4, 20, 20, NAVY)
        c.text_center(num, 95, sy, 12, BTN_TEXT, bold=True)
        c.text(text, 115, sy, 11, DARK)
        sy -= 30

    # Bottom band (footer)
    c.rect_fill(0, 0, W, 80, NAVY)
    c.rect_fill(0, 80, W, 4, GOLD)
    c.text_center("(c) 2025 BrightPrintsNY - All Rights Reserved",
                  W / 2, 50, 10, BTN_TEXT)
    c.text_center("This catalog and its contents are copyrighted by BrightPrintsNY.",
                  W / 2, 32, 8, (0.80, 0.84, 0.90), italic=True)
    c.text_center("Redistribution or resale is prohibited.",
                  W / 2, 18, 8, (0.80, 0.84, 0.90), italic=True)

    return c.dump(), []


def build_template_page(page_num: int, total_pages: int,
                        items: list) -> (str, list):
    """items: list of up to 3 (rank, title, url, desc)."""
    c = Canvas(W, H)
    # Background
    c.rect_fill(0, 0, W, H, IVORY)

    # Header
    c.rect_fill(0, H - 60, W, 60, NAVY)
    c.rect_fill(0, H - 63, W, 3, GOLD)
    c.text("BrightPrintsNY", 40, H - 38, 14, BTN_TEXT, bold=True)
    c.text("Notion Templates Collection", 40, H - 53, 8,
           (0.82, 0.86, 0.93))
    c.text(f"Page {page_num} / {total_pages}", W - 110, H - 38, 10,
           BTN_TEXT, bold=True)

    # Cards
    card_w, card_h = 520, 190
    ys = [540, 330, 120]  # bottoms
    links = []

    for (y, it) in zip(ys, items):
        rank, title, url, desc, is_canva = it
        # Card background
        c.rect_fill(46, y, card_w, card_h, (1, 1, 1))
        # drop-shadow-ish: subtle bottom line
        c.rect_fill(46, y - 2, card_w, 2, LIGHT_LINE)
        # Accent strip
        c.rect_fill(46, y, 6, card_h, GOLD if is_canva else NAVY)

        # Rank
        rank_str = f"#{rank:03d}"
        c.text(rank_str, 72, y + card_h - 42, 13,
               GOLD if is_canva else NAVY, bold=True)
        c.text("TEMPLATE" if not is_canva else "BONUS", 72, y + card_h - 58,
               9, MID, bold=True)

        # Title (wrap to 2 lines at 18pt bold, max width ~ 260pt)
        title_lines = wrap_text(title, 260, 18, bold=True, max_lines=2)
        ty = y + card_h - 40
        for ln in title_lines:
            c.text(ln, 140, ty, 18, DARK, bold=True)
            ty -= 22

        # Divider
        c.rect_fill(140, y + 75, 40, 2, GOLD)

        # Description (wrap 2 lines at 11pt regular, max width 260pt)
        desc_lines = wrap_text(desc, 260, 11, bold=False, max_lines=2)
        dy = y + 60
        for ln in desc_lines:
            c.text(ln, 140, dy, 11, MID, italic=True)
            dy -= 14

        # Download button
        btn_x, btn_y, btn_w, btn_h = 418, y + 70, 140, 46
        # shadow
        c.rect_fill(btn_x + 2, btn_y - 2, btn_w, btn_h, LIGHT_LINE)
        # main
        c.rect_fill(btn_x, btn_y, btn_w, btn_h, NAVY)
        # accent top
        c.rect_fill(btn_x, btn_y + btn_h - 3, btn_w, 3, GOLD)
        # text
        btxt = "OPEN" if is_canva else "DOWNLOAD"
        tw = text_width(btxt, 14, True)
        c.text(btxt, btn_x + (btn_w - tw) / 2, btn_y + btn_h / 2 - 4,
               14, BTN_TEXT, bold=True)
        # sub-label under button
        sub = "Click to view" if is_canva else "Open in Notion"
        twl = text_width(sub, 8, False)
        c.text(sub, btn_x + (btn_w - twl) / 2, btn_y - 14, 8, MID, italic=True)

        links.append((btn_x, btn_y, btn_w, btn_h, url))

    # Footer
    c.rect_fill(0, 0, W, 40, NAVY)
    c.rect_fill(0, 40, W, 2, GOLD)
    c.text_center("(c) BrightPrintsNY - Premium Notion Templates",
                  W / 2, 22, 9, BTN_TEXT)
    c.text_center("Copyrighted material - do not redistribute",
                  W / 2, 10, 7, (0.80, 0.84, 0.90), italic=True)

    return c.dump(), links


# ---------------------------------------------------------------------------
# 8.  Main
# ---------------------------------------------------------------------------
def main():
    items = build_template_list()
    templates = []
    for i, (title, url, is_canva) in enumerate(items, 1):
        desc = make_desc(title, is_canva)
        templates.append((i, title, url, desc, is_canva))

    total = len(templates)
    pdf = PDF(W, H)

    # Cover
    cov_stream, cov_links = build_cover(total)
    pdf.add_page(cov_stream, cov_links)

    # Template pages (3 per page)
    chunks = [templates[i:i + 3] for i in range(0, len(templates), 3)]
    total_pages = 1 + len(chunks)
    for idx, chunk in enumerate(chunks, 2):
        stream, links = build_template_page(idx, total_pages, chunk)
        pdf.add_page(stream, links)

    data = pdf.build()
    out = Path(__file__).parent / "BrightPrintsNY_Notion_Templates.pdf"
    out.write_bytes(data)
    print(f"Wrote {out}  ({len(data):,} bytes, "
          f"{1 + len(chunks)} pages, {total} templates)")


if __name__ == "__main__":
    main()
