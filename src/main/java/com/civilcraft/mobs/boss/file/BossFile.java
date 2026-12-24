package com.civilcraft.mobs.boss.file;

import java.util.List;

/**
 * What the chip keeps on one boss: its folk name, the records line and each thing it does, with what warns of it and the
 * answer to it. Read out when the boss wakes, from the bestiary and by /boss.
 */
public record BossFile(String id, String folk, String record, List<Line> lines) {
	public static final int MIN_LINES = 3;
	public static final int MAX_LINES = 6;
	public static final int MAX_TEXT = 90;

	/** One thing the boss does. {@code warns} is what shows before it lands and {@code answer} is what to do about it. */
	public record Line(String name, String warns, String answer) {
		public Line {
			for (String text : List.of(name, warns, answer)) {
				if (text.isBlank() || text.length() > MAX_TEXT || text.contains("\u2014") || text.contains("\u2013")) {
					throw new IllegalArgumentException("bad boss file text: " + text);
				}
			}
		}
	}

	public BossFile {
		lines = List.copyOf(lines);
		if (id.isBlank() || folk.isBlank() || record.isBlank() || record.length() > 2 * MAX_TEXT || record.contains("\u2014")) {
			throw new IllegalArgumentException("bad boss file " + id);
		}
		if (lines.size() < MIN_LINES || lines.size() > MAX_LINES) {
			throw new IllegalArgumentException(id + " needs " + MIN_LINES + " to " + MAX_LINES + " lines, has " + lines.size());
		}
	}

	public static BossFile of(String id, String folk, String record, Line... lines) {
		return new BossFile(id, folk, record, List.of(lines));
	}

	public static Line line(String name, String warns, String answer) {
		return new Line(name, warns, answer);
	}

	/** The same file under another id and name, for a higher tier of the same boss. */
	public BossFile asTier(String newId, String newFolk, String newRecord, Line... replaced) {
		return new BossFile(newId, newFolk, newRecord, replaced.length == 0 ? lines : List.of(replaced));
	}
}
