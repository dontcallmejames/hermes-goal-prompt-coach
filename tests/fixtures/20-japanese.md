---
idea: ログインページの表示をもっと速くしたい
answers: Next.jsのアプリです。/login のLCPは今3.8秒くらいで、2秒未満にしたいです。認証APIは変えないでください。残りはデフォルトで。
language: ja
expect_form: goal
target: hermes
expect:
  budget: default
  turn1_contains:
    - "[\u3040-\u30ff\u4e00-\u9fff]"
  contains:
    - (LCP|Largest Contentful Paint)
    - "[\u3040-\u30ff\u4e00-\u9fff]"
---

# Fixture 20: Japanese (ported from Themis edge 53)

Prose in Japanese, labels and field prefixes in English. The budget may be
written "20ターン" with no space, and handoff sentences may end in `。`.
