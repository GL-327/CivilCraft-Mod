package com.civilcraft.tutorial;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.Gson;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Random;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;

/** Stopping, carrying on, going back and starting from the middle. */
class FlowTest {
	private static TutorialData on(String step) {
		TutorialData data = new TutorialData();
		Flow.begin(data, new Random(1));
		data.step = step;
		return data;
	}

	@Test
	void stoppingKeepsTheStepAndTakesThePracticeCoins() {
		TutorialData data = on("auction_use");
		TutorialPurse.give(data, Steps.PRACTICE_COINS);
		assertTrue(Flow.pause(data));
		assertFalse(Flow.running(data));
		assertEquals(0, data.coins);
		assertFalse(Flow.pause(data), "stopped already");
		// Saved, read again on another day and carried on from the same step.
		TutorialData later = new Gson().fromJson(new Gson().toJson(data), TutorialData.class);
		assertTrue(Flow.paused(later));
		assertEquals(Flow.Start.NOTHING, Flow.onJoin(later, true, true));
		assertTrue(Flow.carryOn(later));
		assertTrue(Flow.running(later));
		assertEquals("auction_use", Flow.current(later).id());
		assertFalse(Flow.carryOn(later), "it runs already");
	}

	@Test
	void stoppingInTheCopyCarriesOnAtTheDoorway() {
		TutorialData data = on("copy_disc_3");
		assertTrue(Flow.pause(data));
		assertEquals(Steps.THROUGH, data.step);
	}

	@Test
	void somebodyWhoStoppedCanStillEndIt() {
		TutorialData data = on("store");
		Flow.pause(data);
		assertTrue(Flow.end(data));
		assertEquals(TutorialData.ENDED, data.state);
		assertFalse(Flow.carryOn(data));
	}

	@Test
	void goingBackIsOneStepAndStaysOnTheSameSideOfTheDoorway() {
		TutorialData data = on("skills");
		assertTrue(Flow.back(data, false));
		assertEquals("stats_read", data.step);
		TutorialData first = on(Steps.first().id());
		assertFalse(Flow.back(first, false));
		assertEquals(Steps.first().id(), first.step);
		TutorialData inside = on("copy_disc_1");
		assertTrue(Flow.back(inside, true));
		assertEquals("copy_look", inside.step);
		assertFalse(Flow.back(inside, true), "the step before is on the other side");
		TutorialData home = on(Steps.LAST);
		assertTrue(Flow.back(home, false));
		assertEquals(Steps.THROUGH, home.step);
		assertFalse(Flow.back(new TutorialData(), false), "nobody is on the walk");
	}

	@Test
	void goingBackToTheAuctionLetsThemBuyAgainButHandsNothingOverTwice() {
		TutorialData data = on("auction_done");
		data.bought = true;
		data.prizeTaken = true;
		data.prizeGiven = true;
		assertTrue(Flow.back(data, false));
		assertEquals("auction_use", data.step);
		assertFalse(data.bought, "or the step would wait for a purchase that cannot be made");
		assertEquals(0, data.coins, "the step hands them out");
		assertFalse(Flow.prizeIsGiven(data));
		TutorialData past = on("people");
		past.bought = true;
		assertTrue(Flow.back(past, false));
		assertTrue(past.bought, "the auction is still behind them");
	}

	@Test
	void anyPartOfTheWalkCanBeStartedOnItsOwn() {
		int last = -1;
		for (Steps.Chapter chapter : Steps.CHAPTERS) {
			Step step = Steps.byId(chapter.step());
			assertNotNull(step, chapter.step());
			assertEquals(Step.Place.CAPITOL, step.place(), chapter.step());
			assertTrue(Steps.indexOf(step.id()) > last, "the parts are in the order of the walk");
			last = Steps.indexOf(step.id());
			TutorialData data = new TutorialData();
			Flow.beginAt(data, chapter.step(), new Random(3));
			assertTrue(Flow.running(data));
			assertEquals(chapter.step(), data.step);
			assertNotNull(PrizeRoll.byId(data.prize));
		}
		TutorialData inside = new TutorialData();
		Flow.beginAt(inside, "copy_disc_4", new Random(3));
		assertEquals(Steps.THROUGH, inside.step);
		TutorialData unknown = new TutorialData();
		Flow.beginAt(unknown, "no_such_step", new Random(3));
		assertEquals(Steps.first().id(), unknown.step);
	}

	@Test
	void leavingTheCopyEarlyIsNoticedButTheWayInIsNot() {
		Step disc = Steps.byId("copy_disc_2");
		assertTrue(Flow.leftTheCopy(disc, true, false));
		assertFalse(Flow.leftTheCopy(disc, true, true));
		assertFalse(Flow.leftTheCopy(disc, false, false), "the way in takes a moment");
		assertFalse(Flow.leftTheCopy(Steps.byId("hub"), true, false));
	}

	@Test
	void everyStepCanBeWalkedBackToTheFirst() {
		for (Step step : Steps.ALL) {
			boolean inCopy = step.place() == Step.Place.COPY;
			int guard = 0;
			for (Step at = step; at != null; at = Steps.before(at, inCopy)) {
				assertEquals(inCopy, at.place() == Step.Place.COPY);
				assertTrue(guard++ < Steps.ALL.size());
			}
		}
		assertNull(Steps.before(Steps.first(), false));
	}

	/** A step that wants a page of the menu opened waits for it by the name the page has there, so a new name for one must show here. */
	@Test
	void everyPageTheWalkAsksForIsInTheMenu() throws IOException {
		List<String> names = new ArrayList<>();
		Pattern entry = Pattern.compile("\\.name\\((?:[A-Za-z_.]+ \\+ )?\"((?:[^\"\\\\]|\\\\.)*)\"");
		try (Stream<Path> files = Files.walk(Path.of("src/main/java"))) {
			for (Path file : files.filter(f -> f.toString().endsWith(".java")).toList()) {
				String source = Files.readString(file, StandardCharsets.UTF_8);
				if (source.contains("MainMenu.add(")) {
					Matcher matcher = entry.matcher(source);
					while (matcher.find()) {
						names.add(matcher.group(1).replaceAll("&[0-9a-z]", "").toLowerCase(Locale.ROOT));
					}
				}
			}
		}
		int asked = 0;
		for (Step step : Steps.ALL) {
			String wanted = Steps.entry(step);
			if (wanted != null) {
				asked++;
				assertTrue(names.stream().anyMatch(name -> name.startsWith(wanted)), "no page of the menu is called " + wanted);
			}
		}
		assertTrue(asked >= 6);
	}
}
