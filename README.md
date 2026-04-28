# Document to Markdown Service

Python-сервис для конвертации текстовых `PDF`, `DOC`, `DOCX`, `DOCS`, `RTF`, `XLSX`, `XLS`, `CSV` в Markdown с ООП-архитектурой и разделением на слои.

## Архитектура

- `src/domain` — контракты (`TextExtractor`, `MarkdownFormatter`) и доменные модели.
- `src/application` — use-case (`ConversionService`) и бизнес-ошибки.
- `src/infrastructure` — реализации extractors для `pdf/doc/docx/docs/rtf/xlsx/xls/csv` и Markdown-форматтера.
- `src/interfaces` — фасады запуска: CLI и HTTP API.
- `src/bootstrap` — композиционный корень (сборка зависимостей).

## Установка

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## CLI запуск

```bash
python -m src.interfaces.cli.main input.pdf -o output.md
python -m src.interfaces.cli.main input.docx -o output.md
python -m src.interfaces.cli.main input.doc -o output.md
python -m src.interfaces.cli.main input.rtf -o output.md
python -m src.interfaces.cli.main input.xlsx -o output.md
python -m src.interfaces.cli.main input.csv -o output.md
```

### Примеры путей для CLI

Если файл лежит в конкретной папке, а результат нужно сохранить в другую:

```bash
python -m src.interfaces.cli.main ".\input\000000000065483.rtf" -o "C:\Users\haranski\projects\MITRA\mitra-agent-2.0\06-law\report.md"
```

Можно использовать и относительные пути от корня проекта:

```bash
python -m src.interfaces.cli.main ".\samples\input\report.doc" -o ".\samples\output\report.md"
```

## API запуск

```bash
uvicorn src.interfaces.api.main:app --reload
```

### Endpoint

- `POST /convert`
- Тело запроса:

```json
{
  "input_file": "C:/path/to/input.xlsx",
  "output_md": "C:/path/to/output.md"
}
```

- `output_md` можно не передавать: тогда API вернет Markdown в ответе и не будет сохранять файл.
- Для обратной совместимости API также принимает legacy-поле `input_pdf`.

### Пример API с конкретными папками

```json
{
  "input_file": "C:/docs/incoming/report.xls",
  "output_md": "C:/docs/converted/report.md"
}
```

Важно: если папка для `output_md` не существует, сервис создаст ее автоматически.

## Тесты

```bash
pytest
```

## Правила формирования Markdown (minimal)

Форматтер следует детерминированным правилам с низким риском ложных преобразований:

- **Абзацы**: строки внутри блока склеиваются в один абзац.
- **Списки**: пункты `1)`, `1.` и `-` нормализуются в markdown-вид `- item`.
- **Заголовки**:
  - строки вида `1.2 Section title` преобразуются в `## Section title`;
  - строки `Sheet: Name` преобразуются в `### Sheet: Name`;
  - обычные предложения не превращаются в заголовки.
- **Таблицы**:
  - блок преобразуется в markdown-таблицу только если в нем минимум 2 строки;
  - во всех строках одинаковое число колонок;
  - иначе блок остается обычным текстом.

Для `xlsx/xls/csv` extractor сначала нормализует строки таблицы (удаляет только хвостовые пустые ячейки), а затем форматтер безопасно решает, можно ли рендерить markdown-таблицу.

## Расширение через стратегии

Чтобы добавить OCR или другой источник:

1. Создать новый класс, реализующий контракт `TextExtractor`.
2. Подключить его в `src/bootstrap/extractor_factory.py`.
3. Не менять `ConversionService` и интерфейсные адаптеры.

Примечание: extractors подключаются через фабрику с lazy-import подходом, поэтому отсутствие зависимостей для одного формата не ломает запуск для других форматов.
