"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { lessons } from "../../lib/lessons";

const glossary = lessons
	.flatMap((l) => Object.entries(l.terms))
	.sort(([a], [b]) => a.localeCompare(b));
const storage = "aq-academy-v1";
export default function Academy() {
	const [active, choose] = useState(0);
	const [completed, set] = useState<string[]>([]);
	const [answers, answer] = useState<Record<string, string>>({});
	const [search, query] = useState("");
	const [light, theme] = useState(false);
	const [persist, stored] = useState(true);
	useEffect(() => {
		try {
			theme(localStorage.theme === "light");
			const list = JSON.parse(localStorage.getItem(storage) ?? "[]");
			if (Array.isArray(list))
				set(lessons.map((l) => l.title).filter((t) => list.includes(t)));
		} catch {
			stored(false);
		}
	}, []);
	const lesson = lessons[active];
	const terms = glossary.filter(([term, description]) =>
		(term + " " + description)
			.toLowerCase()
			.includes(search.trim().toLowerCase()),
	);
	const score = lesson.questions.filter(
		([question, correct]) => answers[question] === correct,
	).length;
	function pick(question: string, value: string) {
		const update = { ...answers, [question]: value };
		answer(update);
		if (
			lesson.questions.every(([q, c]) => update[q] === c) &&
			!completed.includes(lesson.title)
		) {
			const next = [...completed, lesson.title];
			set(next);
			try {
				localStorage.setItem(storage, JSON.stringify(next));
			} catch {
				stored(false);
			}
		}
	}
	return (
		<div className={light ? "shell light" : "shell"}>
			<main className="academy">
				<header>
					<Link href="/">← Dashboard</Link>
					<strong>
						{completed.length * 30} XP · {completed.length}/6 complete
					</strong>
				</header>
				<h1>Market Academy</h1>
				<p>Learn to read historical data. Progress stays on this device.</p>
				{!persist && (
					<p role="status">
						Storage is unavailable. Progress may only last this visit.
					</p>
				)}
				<div className="curriculum">
					<nav aria-label="Lessons">
						{lessons.map((l, i) => (
							<button
								type="button"
								key={l.title}
								aria-pressed={i === active}
								onClick={() => choose(i)}
							>
								{completed.includes(l.title) ? "✓" : i + 1} · {l.title}
							</button>
						))}
					</nav>
					<article>
						<small className="eyebrow">Lesson {active + 1} of 6</small>
						<h2>{lesson.title}</h2>
						<p>{lesson.body}</p>
						{lesson.questions.map(([q, c, w], i) => (
							<fieldset key={q}>
								<legend>{q}</legend>
								<div>
									{((i + active) % 2 ? [w, c] : [c, w]).map((v) => (
										<button
											type="button"
											key={v}
											onClick={() => pick(q, v)}
											aria-pressed={answers[q] === v}
										>
											{v}
										</button>
									))}
								</div>
								<small role="status">
									{answers[q]
										? answers[q] === c
											? "Correct"
											: "Try again. Review the example above."
										: ""}
								</small>
							</fieldset>
						))}
						<div className="row">
							<strong>
								{score === 3 ? "Lesson mastered" : score + " of 3 correct"}
							</strong>
							{active < 5 && (
								<button
									type="button"
									className="primary"
									onClick={() => choose(active + 1)}
								>
									Next lesson
								</button>
							)}
						</div>
					</article>
				</div>
				<section className="dictionary">
					<h2>Glossary</h2>
					<input
						type="search"
						aria-label="Search glossary"
						value={search}
						placeholder="Search 60 terms"
						onChange={(e) => query(e.target.value)}
					/>
					<small role="status">{terms.length} results</small>
					{terms.map(([t, d]) => (
						<details key={t}>
							<summary>{t}</summary>
							<p>{d}</p>
						</details>
					))}
				</section>
				<footer>Educational content · No financial advice</footer>
			</main>
		</div>
	);
}
