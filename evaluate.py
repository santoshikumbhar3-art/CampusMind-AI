
import requests
import time
import csv
import psutil
import statistics

URL = "http://127.0.0.1:8000/ask"

questions = [
    ("easy", "What is the name of the university programme?"),
    ("easy", "Which engineering branch does this syllabus cover?"),
    ("easy", "Which syllabus scheme is mentioned?"),
    ("easy", "What is the purpose of the curriculum?"),
    ("easy", "What are the programme outcomes?"),
    ("easy", "What mathematics courses are mentioned?"),
    ("easy", "What basic science subjects are listed?"),
    ("easy", "What programming subjects are listed?"),
    ("easy", "What laboratory courses are mentioned?"),
    ("easy", "What credit information is provided?"),
    ("hard", "Explain the relationship between programme outcomes and engineering knowledge."),
    ("hard", "Compare basic science and engineering science courses."),
    ("hard", "Explain the credit requirements."),
    ("hard", "What academic structure is described?"),
    ("hard", "Identify course categories with examples."),
    ("hard", "How does the curriculum support practical skills?"),
    ("hard", "Summarise the programme outcomes."),
    ("hard", "What semester allocation information is provided?"),
    ("hard", "Explain the role of mathematics and programming."),
    ("hard", "Summarise the academic requirements."),
    ("unanswerable", "What is my personal university roll number?"),
    ("unanswerable", "What marks did I score in my last examination?"),
    ("unanswerable", "What is my home address?"),
    ("unanswerable", "What will tomorrow's weather be?"),
    ("unanswerable", "What is my bank balance?")
]

results = []
times = []

print("Starting 25-question evaluation...", flush=True)

for i, (category, question) in enumerate(questions, 1):
    print(f"Testing {i}/25: {category}", flush=True)

    try:
        start = time.perf_counter()
        response = requests.post(
            URL,
            json={"question": question},
            timeout=180
        )
        response.raise_for_status()
        data = response.json()
        elapsed = round(time.perf_counter() - start, 2)
        times.append(elapsed)

        results.append({
            "number": i,
            "category": category,
            "question": question,
            "answer": data.get("answer", ""),
            "source_pages": ",".join(
                str(s["page"]) for s in data.get("sources", [])
            ),
            "response_seconds": elapsed,
            "ollama_memory_MB": 0,
            "manual_correctness": "",
            "notes": ""
        })

        print(f"Completed in {elapsed}s", flush=True)

    except Exception as e:
        print("ERROR:", str(e), flush=True)

if results:
    with open("results_before.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    print("\nQuestions completed:", len(results), "/25")
    print("Average response time:", round(statistics.mean(times), 2), "seconds")
    print("Results saved to results_before.csv")
else:
    print("No successful responses. Check the backend.")
