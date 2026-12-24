package com.civilcraft.tutorial;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.Locale;
import org.junit.jupiter.api.Test;

/** What a phone or a console is told and how its presses are read. */
class WordsTest {
	@Test
	void aPhoneIsNeverToldToClickOrToPressAKeyItHasNot() {
		for (Step step : Steps.ALL) {
			for (String text : new String[] {step.says(), step.hint()}) {
				String low = Words.fill(text, true).toLowerCase(Locale.ROOT);
				assertFalse(low.contains("click") || low.contains("shift") || low.contains("escape"), step.id() + ": " + low);
			}
		}
		for (GuideBook.Topic topic : GuideBook.TOPICS) {
			for (String line : topic.lines()) {
				String low = Words.fill(line, true).toLowerCase(Locale.ROOT);
				assertFalse(low.contains("right click") || low.contains("shift") || low.contains("escape"), topic.id() + ": " + low);
			}
		}
	}

	@Test
	void theSameLineReadsRightOnBoth() {
		assertEquals("Tap shift to go on. Right click the board and click it.", Words.fill("{Next} to go on. {Use} the board and {click} it.", false));
		assertEquals("Press sneak to go on. Tap the board and tap it.", Words.fill("{Next} to go on. {Use} the board and {click} it.", true));
		assertEquals("Nothing to fill in", Words.fill("Nothing to fill in", true));
	}

	@Test
	void aTapOnAKeyboardCountsOnceAsTheKeyGoesDown() {
		SneakTap tap = new SneakTap();
		assertFalse(tap.update(false, 0));
		assertTrue(tap.update(true, 2));
		assertFalse(tap.update(true, 4));
		assertFalse(tap.update(false, 6), "letting go of the key is the end of the same tap");
		assertTrue(tap.update(true, 10));
	}

	@Test
	void aSneakButtonThatStaysOnCountsEachTimeItIsPressed() {
		SneakTap tap = new SneakTap();
		assertTrue(tap.update(true, 0));
		assertFalse(tap.update(true, 100));
		assertTrue(tap.update(false, SneakTap.LONG + 100), "the press that switches it off is the only one there is");
		assertTrue(tap.update(true, SneakTap.LONG + 200));
	}

	@Test
	void theWayIsSaidInWordsFromWhereThePlayerLooks() {
		// Facing south, which is yaw 0. West is then to the right.
		assertEquals("ahead", Heading.side(0, 10, 0));
		assertEquals("behind you", Heading.side(0, -10, 0));
		assertEquals("to the right", Heading.side(-10, 0, 0));
		assertEquals("to the left", Heading.side(10, 0, 0));
		assertEquals("ahead to the right", Heading.side(-10, 10, 0));
		assertEquals("behind you to the left", Heading.side(10, -10, 0));
		// Facing west, north and east, and a yaw that has gone round more than once.
		assertEquals("ahead", Heading.side(-10, 0, 90));
		assertEquals("ahead", Heading.side(0, -10, 180));
		assertEquals("ahead", Heading.side(0, -10, -180));
		assertEquals("ahead", Heading.side(10, 0, -90));
		assertEquals("ahead", Heading.side(10, 0, 270 + 720));
		assertEquals("to the right", Heading.side(0, 10, -90 - 360));
	}

	@Test
	void theLineSaysHowFarAndOnWhichFloor() {
		assertEquals("20 blocks ahead", Heading.say(0, 20, 0, 0));
		assertEquals("right here", Heading.say(1, 1, 0, 0));
		assertEquals("20 blocks ahead and higher up", Heading.say(0, 20, 12, 0));
		assertEquals("20 blocks ahead and further down", Heading.say(0, 20, -12, 0));
		assertEquals("20 blocks ahead", Heading.say(0, 20, Double.NaN, 0));
		assertEquals("right here and higher up", Heading.say(0, 0, 12, 0));
	}

	@Test
	void theFaultLineNamesTheCommandOnlyForThoseWhoMayUseIt() {
		assertTrue(Lines.issue(true).contains("/issue"));
		assertFalse(Lines.issue(false).contains("/"));
		Reading.check(Lines.issue(true));
		Reading.check(Lines.issue(false));
	}
}
