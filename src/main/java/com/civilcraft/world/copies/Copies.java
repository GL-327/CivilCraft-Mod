package com.civilcraft.world.copies;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import net.minecraft.server.level.ServerLevel;
import org.jspecify.annotations.Nullable;

/**
 * Every copy people can go to, by letter and then by line. A line runs down from A: each copy on it was made from something
 * caught in the one above. MFLUX wrote everything else off as no use to anyone.
 */
public final class Copies {
	static final List<Copy> ALL = new ArrayList<>();
	private static final Map<String, Copy> BY_PATH = new HashMap<>();
	/** The one copy a tunnel can slip into, still filed under an old number. */
	public static final String SLIP = "103.5";

	private Copies() {
	}

	/** Empties the list, so everything can be registered over again. Only tests do that. */
	static void reset() {
		ALL.clear();
		BY_PATH.clear();
	}

	/** Puts them all on the list in order: by letter, then line, with any off the lines after their letter. */
	static void addAll(List<Copy> copies) {
		for (Copy copy : copies.stream().sorted(Comparator.comparingInt(Copy::order)).toList()) {
			copy.index(ALL.size());
			ALL.add(copy);
			if (BY_PATH.put(copy.path(), copy) != null) {
				throw new IllegalStateException("Two copies are filed as " + copy.label);
			}
		}
	}

	public static List<Copy> all() {
		return List.copyOf(ALL);
	}

	/** A copy by its label, such as {@code B3}, {@code b3} or {@code 103.5}. An old number such as {@code 13} finds the copy it became. */
	public static @Nullable Copy byLabel(String label) {
		String renamed = Renames.label(label.trim());
		String key = renamed != null ? renamed : label.trim();
		return BY_PATH.get("copy_" + key.toLowerCase(Locale.ROOT).replace('.', '_'));
	}

	/** The copy whose files go under this key: an old number, or the label of a copy that never had one. */
	public static @Nullable Copy byFiles(String files) {
		for (Copy copy : ALL) {
			if (copy.files().equals(files)) {
				return copy;
			}
		}
		return null;
	}

	/** The copy a world is, or null for the server world and anything else. */
	public static @Nullable Copy of(ServerLevel level) {
		return level.dimension().identifier().getNamespace().equals(com.civilcraft.CivilCraft.MOD_ID) ? BY_PATH.get(level.dimension().identifier().getPath()) : null;
	}

	/** The next copy down the same line that exists, or null at the end of the line and off the lines. */
	public static @Nullable Copy next(Copy copy) {
		return next(copy, ALL);
	}

	static @Nullable Copy next(Copy copy, List<Copy> all) {
		if (copy.line == 0) {
			return null;
		}
		Copy best = null;
		for (Copy each : all) {
			if (each.line == copy.line && each.letter.ordinal() > copy.letter.ordinal() && (best == null || each.letter.ordinal() < best.letter.ordinal())) {
				best = each;
			}
		}
		return best;
	}

	/** The copy above on the same line, the one whose thin point leads here, or null at the top of the line and off the lines. */
	public static @Nullable Copy above(Copy copy) {
		return above(copy, ALL);
	}

	static @Nullable Copy above(Copy copy, List<Copy> all) {
		if (copy.line == 0) {
			return null;
		}
		Copy best = null;
		for (Copy each : all) {
			if (each.line == copy.line && each.letter.ordinal() < copy.letter.ordinal() && (best == null || each.letter.ordinal() > best.letter.ordinal())) {
				best = each;
			}
		}
		return best;
	}

	/** Every copy of one letter, by line. */
	public static List<Copy> ofLetter(Letter letter) {
		return ALL.stream().filter(copy -> copy.letter == letter && !copy.uncounted()).toList();
	}

	/** The copy at one letter and line, or null when nothing is built there yet. */
	public static @Nullable Copy at(Letter letter, int line) {
		for (Copy copy : ALL) {
			if (copy.letter == letter && copy.line == line) {
				return copy;
			}
		}
		return null;
	}

	private static final String[] LINE_NAMES = {"Home", "Street", "Water", "Paper", "Bearings", "Growth", "Works", "Weather", "Mending", "Signal", "Stone", "The Day"};

	/** What a line is called: {@code Water} for line 3. */
	public static String lineName(int line) {
		return line >= 1 && line <= LINE_NAMES.length ? LINE_NAMES[line - 1] : "";
	}

	/** The first copy on the list. */
	public static Copy first() {
		return ALL.getFirst();
	}

	/** The copy a tunnel can slip into, or null when it is not there. */
	public static @Nullable Copy slip() {
		return byLabel(SLIP);
	}
}
