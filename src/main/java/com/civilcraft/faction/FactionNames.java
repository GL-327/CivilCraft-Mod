package com.civilcraft.faction;

import java.util.regex.Pattern;
import org.jspecify.annotations.Nullable;

/** What a faction may be called. */
public final class FactionNames {
	public static final int MIN = 3;
	/** As long as a player's name, so it fits wherever one does. */
	public static final int MAX = 16;
	private static final Pattern NAME = Pattern.compile("[A-Za-z0-9_]+( [A-Za-z0-9_]+)*");

	private FactionNames() {
	}

	/** A typed name with the spaces at its ends gone and each run of spaces inside it made one. */
	public static String tidy(String typed) {
		return typed.trim().replaceAll("\\s+", " ");
	}

	/** What is wrong with a name as it would be written, or null when it is one a faction can have. */
	public static @Nullable String problem(String name) {
		if (name.length() < MIN || name.length() > MAX) {
			return "A faction's name is " + MIN + " to " + MAX + " characters. That one is " + name.length() + ".";
		}
		return NAME.matcher(name).matches() ? null : "A faction's name is letters, digits, spaces and underscores.";
	}
}
