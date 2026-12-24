package com.civilcraft.tutorial;

import static org.junit.jupiter.api.Assertions.assertFalse;

import java.util.Locale;

/** The rules every line of the walk and the guide keeps, checked on the line as the player gets it. */
final class Reading {
	private Reading() {
	}

	static void check(String text) {
		assertFalse(text.isBlank());
		assertFalse(text.contains("\u2014") || text.contains("\u2013"), text);
		assertFalse(text.contains(", and ") || text.contains(", or "), text);
		String low = text.toLowerCase(Locale.ROOT);
		assertFalse(low.contains("not just") || low.contains("it is not a"), text);
		assertFalse(low.contains("endciviltutorial"), text);
		String filled = text.replace("{name}", "").replace("{prize}", "").replace("{issue}", "");
		assertFalse(filled.contains("{") || filled.contains("}"), "a mark nobody fills in: " + text);
	}
}
