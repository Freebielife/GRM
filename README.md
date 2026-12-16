# Grm Observatory

## О проекте / токене

The first-ever PoW jetton on TON Blockchain.

Самоописание из метаданных токена; заявления проекта не проверены независимо.

Источники (проверены 2026-11-26):

- <https://tonapi.io/v2/jettons/EQC47093oX5Xhb0xuk2lCr2RhS8rj-vul61u4W2UH5ORmG_O>

Generated from https://github.com/Freebielife/TON-Observatory-Template.

Run python3 -m scripts.refresh_observatory; python3 build.py; python3 verify.py.
Publish index.html in TON Sites only after independent on-chain verification.
The full GRM history is retained in data/snapshot.json. The standalone HTML embeds a bounded preview when necessary and includes burn totals from the verified archive.
Confirmed native TON and canonical USDT swaps are supported. Primary pair is selected at verified discovery. FDV is not circulating market cap. Pool, JVault and TON Raffles checks run daily; unknown sources retain their last verified data. Custom project badges remain independently configured.
The existing `update.yml` accepts Cloudflare dispatches and retains its backup schedule at :17/:47 UTC.

Foundation version: 2.0.0. Holders show 10, expandable to top 20.
`project.json` is the per-project specification. Contract/pool/precision changes require regenerating from the factory; do not reuse another token's snapshot.
Run `python3 build.py` for an atomic bundle and `build/report.json` size report.
No external fonts, scripts or images are needed to render the saved page. Fresh data checks and manual wallet lookups require network access.
Cloudflare dispatch registration and GitHub repository access remain separate deployment steps. No credentials go into HTML.

## Проверенные источники GRM

26 ноября 2026 года адрес токена и точность в девять знаков сверили с сайтом проекта и TonAPI. Канал `@grmcoinorg` указан на сайте. Описание первого PoW-jetton приведено со слов проекта.

Логотип встроен из метаданных токена, анимированный флаг №162 взят из согласованного набора «Флаги». [Сайт GRM](https://grmcoin.org/) · [Канал](https://t.me/grmcoinorg) · [Метаданные](https://tonapi.io/v2/jettons/EQC47093oX5Xhb0xuk2lCr2RhS8rj-vul61u4W2UH5ORmG_O)

Автономная копия отмечает сокращённое покрытие операций, сохраняя суммы сжиганий по полному проверенному архиву. Новые сделки DeDust с TON используют подтверждённое событие пула. Старые архивные записи отдельно не перепроверялись.
