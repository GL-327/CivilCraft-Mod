package com.civilcraft.issue;

import com.civilcraft.core.data.Json;
import com.google.gson.JsonObject;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.stream.Stream;
import org.jspecify.annotations.Nullable;

/** The files behind the reports: one json per report, a queue line for the fixer to watch and a replies file the fixer writes. */
public final class IssueStore {
	/** The statuses a reply line may carry, and what a player is told about each. */
	public static final Set<String> STATUSES = Set.of("received", "working", "fixed_live", "fixed_restart", "need_answer", "cannot_reproduce", "undone", "closed");

	public record Reply(String status, String text) {
	}

	private final Path directory;

	public IssueStore(Path directory) {
		this.directory = directory;
	}

	public Path directory() {
		return directory;
	}

	private Path file(int id) {
		return directory.resolve(id + ".json");
	}

	private Path replies(int id) {
		return directory.resolve("replies").resolve(id + ".txt");
	}

	/** The next free number. */
	public synchronized int nextId() throws IOException {
		Files.createDirectories(directory);
		int highest = 0;
		try (Stream<Path> files = Files.list(directory)) {
			for (Path each : (Iterable<Path>) files::iterator) {
				String name = each.getFileName().toString();
				if (name.endsWith(".json") && name.substring(0, name.length() - 5).chars().allMatch(Character::isDigit)) {
					highest = Math.max(highest, Integer.parseInt(name.substring(0, name.length() - 5)));
				}
			}
		}
		return highest + 1;
	}

	/** Writes the report and adds its line to the queue. */
	public synchronized void save(Issue issue) throws IOException {
		Files.createDirectories(directory);
		Json.writeAtomically(file(issue.id), Json.GSON.toJson(issue));
		JsonObject line = new JsonObject();
		line.addProperty("id", issue.id);
		line.addProperty("time", issue.time);
		line.addProperty("player", issue.player);
		line.addProperty("log", issue.log);
		line.addProperty("text", issue.text);
		line.addProperty("file", file(issue.id).getFileName().toString());
		Files.writeString(directory.resolve("queue.jsonl"), line + "\n", StandardCharsets.UTF_8, StandardOpenOption.CREATE, StandardOpenOption.APPEND);
	}

	public @Nullable Issue load(int id) {
		try {
			return Files.exists(file(id)) ? Json.GSON.fromJson(Files.readString(file(id)), Issue.class) : null;
		} catch (IOException | RuntimeException e) {
			return null;
		}
	}

	public synchronized void update(Issue issue) throws IOException {
		Json.writeAtomically(file(issue.id), Json.GSON.toJson(issue));
	}

	/** The ids of reports, newest first. */
	public List<Integer> ids() throws IOException {
		List<Integer> ids = new ArrayList<>();
		if (Files.isDirectory(directory)) {
			try (Stream<Path> files = Files.list(directory)) {
				for (Path each : (Iterable<Path>) files::iterator) {
					String name = each.getFileName().toString();
					if (name.endsWith(".json") && name.substring(0, name.length() - 5).chars().allMatch(Character::isDigit)) {
						ids.add(Integer.parseInt(name.substring(0, name.length() - 5)));
					}
				}
			}
		}
		ids.sort((a, b) -> Integer.compare(b, a));
		return ids;
	}

	/** Lines the fixer wrote after the first {@code seen} lines, each as {@code status: text}. A line with an unknown status is shown as plain text. */
	public List<Reply> repliesAfter(int id, int seen) {
		List<Reply> out = new ArrayList<>();
		try {
			if (!Files.exists(replies(id))) {
				return out;
			}
			List<String> lines = Files.readAllLines(replies(id), StandardCharsets.UTF_8).stream().filter(line -> !line.isBlank()).toList();
			for (int i = seen; i < lines.size(); i++) {
				String line = lines.get(i);
				int colon = line.indexOf(':');
				String status = colon > 0 ? line.substring(0, colon).strip() : "";
				if (STATUSES.contains(status)) {
					out.add(new Reply(status, line.substring(colon + 1).strip()));
				} else {
					out.add(new Reply("", line.strip()));
				}
			}
		} catch (IOException e) {
			// Read again at the next check.
		}
		return out;
	}

	public int replyCount(int id) {
		try {
			return Files.exists(replies(id)) ? (int) Files.readAllLines(replies(id), StandardCharsets.UTF_8).stream().filter(line -> !line.isBlank()).count() : 0;
		} catch (IOException e) {
			return 0;
		}
	}

	/** Writes what the cleaned GitHub post would be, instead of posting it. */
	public void writeDryRun(Issue issue) throws IOException {
		Path folder = directory.resolve("github-dryrun");
		Files.createDirectories(folder);
		Files.writeString(folder.resolve(issue.id + ".md"), "Title: " + title(issue) + "\nLabel: from-game\n\n" + IssueRules.githubBody(issue), StandardCharsets.UTF_8);
	}

	public static String title(Issue issue) {
		String text = issue.text.length() <= 70 ? issue.text : issue.text.substring(0, 67) + "...";
		return text;
	}
}
