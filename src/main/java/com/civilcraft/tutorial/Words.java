package com.civilcraft.tutorial;

/**
 * The words that differ between a keyboard and a phone or a controller. A line is written once with the marks below in it and filled
 * in for whoever reads it. Nothing here needs a running game.
 */
final class Words {
	/** Each mark, what it says on Java and what it says on Bedrock. */
	private static final String[][] MARKS = {
		{"{Next}", "Tap shift", "Press sneak"},
		{"{next}", "tap shift", "press the sneak button"},
		{"{Click}", "Click", "Tap"},
		{"{click}", "click", "tap"},
		{"{Use}", "Right click", "Tap"},
		{"{use}", "right click", "tap"},
		{"{Close}", "Press Escape to close the page", "Close the page with the cross in its corner"},
		{"{menu}", "right click with the compass in the last slot of your hotbar", "hold the compass in the last slot of your hotbar and tap the ground"}
	};

	private Words() {
	}

	static String fill(String text, boolean bedrock) {
		String out = text;
		for (String[] mark : MARKS) {
			out = out.replace(mark[0], mark[bedrock ? 2 : 1]);
		}
		return out;
	}
}
