# Claude Certifications Prep

One study app for three Claude certification exams:

| Exam | For | Lessons | Builds | Mock exams |
| --- | --- | --- | --- | --- |
| CCAO-F, Claude Certified Associate | People who use Claude at work | 21 | 6 | 2 of 70 questions |
| CCAR-F, Claude Certified Architect | People who design systems with Claude | 30 | 5 | 2 of 60 questions |
| CCDV-F, Claude Certified Developer | People who write code with the Claude API | 30 | 8 | 2 of 70 questions |

## Start

Open `index.html` in a browser. There is nothing to install or build.

To host it with GitHub Pages, go to Settings, Pages, and deploy from the `main` branch, root folder.

## How it works

1. **Pick an exam, then set your study period.** Choose a first day and an exam date, or a length such as 1 week or 30 days. The app spreads every lesson, build, quiz and mock over those days. If you fall behind, use "Spread what is left from today".
2. **Learn each module.** Guess first, learn the idea from a scenario, go deeper, then prove it with a question.
3. **Build.** Each module has one small project to do with Claude.
4. **Test.** Module quizzes, a mixed review, a hard set, a half mock and two full timed mocks.
5. **Revise.** Flashcards come back at growing gaps, missed questions return, and one page sums up each exam.

Progress is kept in your browser only. It does not move between browsers or devices.

## Files

```
index.html            page and styles
app.js                the engine: planner, lessons, tests, revision
exams/<exam>/
  config.js           names, weights, default dates, one-page summary
  lessons.js          lessons and flashcards
  builds.js           hands-on projects
  questions.js        quizzes and hard set
  mocks.js            mock exams
tests/test_app.py     planner and complete run of each exam
tests/test_content.py every question, link and button
```

To change the default dates, edit `config.js` of that exam.

## Test

```
pip install playwright
playwright install chromium
python tests/test_app.py
python tests/test_content.py
```

## Please note

This is an unofficial study aid. It is not made or endorsed by Anthropic. All questions are original practice questions, not real exam content. Check the current official exam guide before your exam.
