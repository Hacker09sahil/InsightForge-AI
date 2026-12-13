

import importlib.util
import json
import time
import csv
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]

QUESTIONS_FILE = ROOT / "eval/text_to_sql_questions.json"
OUTPUT_DIR = ROOT / "eval/results"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

SCRIPT = ROOT / "scripts/36_text_to_sql.py"

# Load existing Text-to-SQL implementation
spec = importlib.util.spec_from_file_location(
    "reviewlens_text_to_sql",
    SCRIPT
)

module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

generate_sql = module.generate_sql
validate_sql = module.validate_sql
execute_sql = module.execute_sql

# Load benchmark questions
with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:
    questions = json.load(file)

results = []

print("\nREVIEWLENS TEXT-TO-SQL BENCHMARK")
print("=" * 65)
print(f"Total questions: {len(questions)}")
print("Starting benchmark...\n")

for index, item in enumerate(questions, start=1):

    question_id = item["id"]
    question = item["question"]

    generation_success = False
    validation_success = False
    execution_success = False

    generated_sql = ""
    validated_sql = ""
    error = ""

    generation_time = None
    validation_time = None
    execution_time = None

    print(f"[{index}/{len(questions)}] {question}")

    # Stage 1: SQL generation
    try:
        start = time.perf_counter()

        generated_sql = generate_sql(question)

        generation_time = round(
            time.perf_counter() - start, 3
        )

        generation_success = bool(generated_sql)

    except Exception as exc:
        error = f"Generation: {str(exc)}"

    # Stage 2: SQL validation
    if generation_success:
        try:
            start = time.perf_counter()

            validated_sql = validate_sql(generated_sql)

            validation_time = round(
                time.perf_counter() - start, 3
            )

            validation_success = True

        except Exception as exc:
            error = f"Validation: {str(exc)}"

    # Stage 3: DuckDB execution
    if validation_success:
        try:
            start = time.perf_counter()

            query_result = execute_sql(validated_sql)

            execution_time = round(
                time.perf_counter() - start, 3
            )

            execution_success = True

            result_rows = len(query_result)

        except Exception as exc:
            error = f"Execution: {str(exc)}"
            result_rows = None
    else:
        result_rows = None

    results.append({
        "id": question_id,
        "question": question,
        "generation_success": generation_success,
        "validation_success": validation_success,
        "execution_success": execution_success,
        "generation_time_sec": generation_time,
        "validation_time_sec": validation_time,
        "execution_time_sec": execution_time,
        "result_rows": result_rows,
        "generated_sql": generated_sql,
        "validated_sql": validated_sql,
        "error": error
    })

    status = (
        "PASS" if execution_success else "FAIL"
    )

    print(
        f"  {status} | "
        f"Generation: {generation_success} | "
        f"Validation: {validation_success} | "
        f"Execution: {execution_success}"
    )

    # Respect the Groq request-per-minute limit
    if index < len(questions):
        time.sleep(2.1)


# Calculate benchmark metrics
total = len(results)

generation_pass = sum(
    r["generation_success"] for r in results
)

validation_pass = sum(
    r["validation_success"] for r in results
)

execution_pass = sum(
    r["execution_success"] for r in results
)

summary = {
    "benchmark_name": "ReviewLens Text-to-SQL Benchmark",
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "total_questions": total,
    "generation_success": generation_pass,
    "validation_success": validation_pass,
    "execution_success": execution_pass,
    "generation_success_pct": round(
        generation_pass / total * 100, 2
    ),
    "validation_success_pct": round(
        validation_pass / total * 100, 2
    ),
    "execution_success_pct": round(
        execution_pass / total * 100, 2
    )
}

# Save detailed CSV
csv_path = OUTPUT_DIR / "text_to_sql_benchmark.csv"

with open(csv_path, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=results[0].keys()
    )
    writer.writeheader()
    writer.writerows(results)

# Save summary and detailed results
json_path = OUTPUT_DIR / "text_to_sql_benchmark.json"

with open(json_path, "w", encoding="utf-8") as file:
    json.dump(
        {
            "summary": summary,
            "results": results
        },
        file,
        indent=4,
        ensure_ascii=False
    )

print("\n" + "=" * 65)
print("BENCHMARK SUMMARY")
print("=" * 65)

print(f"Total questions:       {total}")
print(f"Generation success:    {generation_pass}/{total}")
print(f"Validation success:    {validation_pass}/{total}")
print(f"Execution success:     {execution_pass}/{total}")

print(f"\nGeneration rate:       {summary['generation_success_pct']}%")
print(f"Validation rate:       {summary['validation_success_pct']}%")
print(f"Execution rate:        {summary['execution_success_pct']}%")

print("\nSaved benchmark files:")
print(csv_path)
print(json_path)
